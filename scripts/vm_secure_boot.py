"""Secure Boot with keys made for this one test: what they signed starts, and one changed byte in it does not.

The image itself carries no key. The release script signs with the owner's, which no test ever sees.
"""
import json
import re
import subprocess
import time
import uuid
from pathlib import Path

from vm_machine import PATIENCE, Failure

ESP = "c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
FIRMWARE = ("/usr/share/OVMF/OVMF_CODE_4M.secboot.fd", "/usr/share/edk2/x64/OVMF_CODE.secboot.4m.fd")
# The firmware keeps its keys where only itself can write.
GUARD = ("-global", "driver=cfi.pflash01,property=secure,value=on", "-global", "ICH9-LPC.disable_s3=1")
VARIABLE = "NON_VOLATILE,BOOTSERVICE_ACCESS,RUNTIME_ACCESS,TIME_BASED_AUTHENTICATED_WRITE_ACCESS"
REFUSED = re.compile(r"access denied|security violation", re.IGNORECASE)


def tool(*command):
    """Run one program of this computer, and return what it says."""
    return subprocess.run([str(word) for word in command], check=True, capture_output=True, text=True).stdout


class StartPartition:
    """The partition with the programs that start the system, in the file of a disk."""

    def __init__(self, disk):
        table = json.loads(tool("sfdisk", "--json", disk))["partitiontable"]
        start = next(part["start"] for part in table["partitions"] if part["type"].lower() == ESP)
        self.place = f"{disk}@@{start * table.get('sectorsize', 512)}"

    def programs(self):
        """Every EFI program: the start menu, twice, and the system."""
        said = tool("mdir", "-/", "-b", "-i", self.place, "::/EFI")
        return [line.strip() for line in said.splitlines() if line.strip().lower().endswith(".efi")]

    def make_folder(self, above, name):
        """Make a folder, unless the image has it: mmd counts one that is there as a failure, whatever it was told."""
        if f"{above}/{name}/" not in tool("mdir", "-b", "-i", self.place, f"{above}/").split("\n"):
            tool("mmd", "-i", self.place, f"{above}/{name}")

    def take(self, name, to):
        """Copy a file out of it."""
        tool("mcopy", "-o", "-n", "-i", self.place, name, to)

    def put(self, file, name):
        """Copy a file into it, over the one that is there."""
        tool("mcopy", "-o", "-D", "o", "-i", self.place, file, name)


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


def sign_all(partition, folder, key, cert):
    """Sign every program that the firmware or the start menu loads, and return the name of the system's own."""
    names = partition.programs()
    systems = [name for name in names if "/EFI/Linux/" in name]
    if len(systems) != 1 or len(names) < 2:
        raise Failure(f"One system and its start menu should be there: {names}")
    for name in names:
        partition.take(name, folder / "plain.efi")
        tool("sbsign", "--key", key, "--cert", cert, "--output", folder / "signed.efi", folder / "plain.efi")
        partition.put(folder / "signed.efi", name)
    return systems[0]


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
    system = sign_all(partition, folder, key, cert)
    offer_keys(partition, folder)

    # The start menu gives the firmware the keys and restarts, which ends this start.
    machine.power_on()
    machine.process.wait(120 * PATIENCE)
    machine.close()
    machine.start()
    said = machine.run("bootctl status --no-pager 2>/dev/null | grep -m 1 'Secure Boot:'")
    if "enabled (user)" not in said:
        raise Failure(f"Secure Boot should be on: {said}")
    machine.wait_for("the login screen", "systemctl is-active -q greetd")
    machine.power_off()

    change_one_byte(partition, folder, system)
    expect_refusal(machine)
