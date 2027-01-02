"""Secure Boot with keys made for this one test: what they signed starts, also from the disk that it was installed on,
and one changed byte in it does not.

The image itself carries no key. sign_image.py signs it with the owner's, which no test ever sees.
"""
import os
import re
import time
import uuid
from pathlib import Path

from sign_image import Refused, StartPartition, sign_all, tool
from vm_install import DISK, GERMAN, PASS, answer_installer, wait_for_question
from vm_machine import PATIENCE, Failure
from vm_repair import leave_file, repair
from vm_sign import expect_release_signing

FIRMWARE = ("/usr/share/OVMF/OVMF_CODE_4M.secboot.fd", "/usr/share/edk2/x64/OVMF_CODE.secboot.4m.fd")
# The firmware keeps its keys where only itself can write.
GUARD = ("-global", "driver=cfi.pflash01,property=secure,value=on", "-global", "ICH9-LPC.disable_s3=1")
VARIABLE = "NON_VOLATILE,BOOTSERVICE_ACCESS,RUNTIME_ACCESS,TIME_BASED_AUTHENTICATED_WRITE_ACCESS"
REFUSED = re.compile(r"access denied|security violation", re.IGNORECASE)


def make_keys(folder):
    """One key and its certificate, and the three variables that make a firmware trust them and nothing else."""
    key, cert, der, listed = (folder / name for name in ("test.key", "test.crt", "test.der", "test.esl"))
    tool("openssl", "req", "-new", "-x509", "-newkey", "rsa:2048", "-nodes", "-sha256", "-days", "2",
         "-subj", "/CN=Beonux test, not a release key/", "-keyout", key, "-out", cert)
    tool("openssl", "x509", "-in", cert, "-outform", "DER", "-out", der)
    tool("sbsiglist", "--owner", uuid.uuid4(), "--type", "x509", "--output", listed, der)
    for name in ("PK", "KEK", "db"):
        tool("sbvarsign", "--attr", VARIABLE, "--key", key, "--cert", cert, "--output", folder / f"{name}.auth", name, listed)
    return key, cert


def offer_keys(partition, folder):
    """Lay the keys where the start menu finds them, and let it hand them to the firmware."""
    partition.make_folder("::/loader", "keys")
    partition.make_folder("::/loader/keys", "auto")
    for name in ("PK", "KEK", "db"):
        partition.put(folder / f"{name}.auth", f"::/loader/keys/auto/{name}.auth")
    settings = folder / "loader.conf"
    settings.write_text("timeout 0\nsecure-boot-enroll force\n", encoding="utf-8")
    partition.put(settings, "::/loader/loader.conf")


def change_one_byte(partition, folder, name):
    """Turn one bit in the middle of the signed system."""
    file = folder / "changed.efi"
    partition.take(name, file)
    with file.open("r+b") as program:
        program.seek(file.stat().st_size // 2)
        byte = program.read(1)[0]
        program.seek(-1, 1)
        program.write(bytes([byte ^ 1]))
    partition.put(file, name)


def expect_refusal(machine):
    """The start menu says that the firmware does not let the changed system start."""
    machine.power_on()
    log = machine.results / f"serial-{machine.starts}.log"
    end = time.monotonic() + 90 * PATIENCE
    while not REFUSED.search(log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""):
        if time.monotonic() > end:
            machine.screenshot("changed-system")
            raise Failure("Nothing says that the changed system was refused. See changed-system.png.")
        time.sleep(1)
    machine.screenshot("changed-system")


def expect_protection(machine):
    """The firmware checked what started."""
    said = machine.run("bootctl status --no-pager 2>/dev/null | grep -m 1 'Secure Boot:'")
    if "enabled (user)" not in said:
        raise Failure(f"Secure Boot should be on: {said}")
    # Nothing replaces the signed start menu with one that nobody signed.
    machine.run("test \"$(systemctl is-enabled systemd-boot-update.service)\" != enabled")


def install_and_start(machine):
    """Install from this image on an empty disk, and start from that disk alone. Then the image is back in its place."""
    image, target = machine.disk, machine.work / "target.raw"
    target.touch()
    os.truncate(target, DISK)
    machine.disks, machine.usb = [target], True
    machine.start()
    machine.run("touch /etc/only-on-the-key")
    key = answer_installer(machine, "stays")
    machine.power_off()
    machine.disk, machine.disks, machine.usb, machine.serial = target, [], False, False

    def open_disk():
        """Type the passphrase when the start screen asks."""
        wait_for_question(machine, "installed")
        machine.type(PASS.translate(GERMAN))

    machine.start(answer=open_disk)
    expect_protection(machine)
    leave_file(machine)
    machine.run("systemctl start beonux-health.service", 180)
    repair(machine, key, verify_boot=expect_protection)
    machine.start(answer=open_disk)
    expect_protection(machine)
    machine.run("test $(grep -cx mended /home/beonux/mended) = 2")
    machine.power_off()
    machine.disk, machine.serial = image, True


def secure_boot(machine, _release):
    """Signed with keys that the firmware trusts, the image starts with Secure Boot on. One changed byte ends that."""
    folder = machine.work / "keys"
    folder.mkdir()
    code = next((path for path in map(Path, FIRMWARE) if path.is_file()), None)
    if code is None:
        raise Failure("Install OVMF with Secure Boot")
    machine.code, machine.guard = code, GUARD
    partition = StartPartition(machine.disk)
    key, cert = make_keys(folder)
    expect_release_signing(partition, folder, key, cert)
    try:
        system = sign_all(partition, folder, key, cert)
    except Refused as why:
        raise Failure(str(why)) from None
    offer_keys(partition, folder)

    # The start menu gives the firmware the keys and restarts, which ends this start.
    machine.power_on()
    machine.process.wait(120 * PATIENCE)
    machine.close()
    machine.start()
    expect_protection(machine)
    machine.wait_for("the login screen", "systemctl is-active -q greetd")
    machine.power_off()
    install_and_start(machine)

    change_one_byte(partition, folder, system)
    expect_refusal(machine)
