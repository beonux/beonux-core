"""Install the image on an empty disk with our own installer, and start from that encrypted disk as a person would.

There is no serial line at those starts: with one, Plymouth asks in plain text there, and a start screen that shows
no question would go unnoticed.
"""
import base64
import hashlib
import os
import re
import shutil
import subprocess
import time

from vm_machine import PATIENCE, Failure

PASS, WRONG = "lazy blue river", "another word"
# The person has a German keyboard, and QEMU presses the keys of a US one: y and z change places, and so on.
GERMAN = str.maketrans("yz-", "zy/")
DISK = 40 * 1024**3
PART = 8 << 20
# Types the answers of a person at a terminal, and prints the recovery key at the end.
PERSON = r"""
import os, pty, re, sys, time
pid, fd = pty.fork()
if not pid:
    os.execvp(sys.argv[2], sys.argv[2:])
seen, sent = "", 0
def wait(what):
    global seen, sent
    while not (found := re.search(what, seen[sent:])):
        try:
            part = os.read(fd, 4096).decode()
        except OSError:
            part = ""
        if not part:
            sys.exit(seen + "\nThe installer ended before: " + what)
        seen += part
    sent += found.end()
    return found
def tell(text):
    time.sleep(0.3)
    os.write(fd, (text + "\n").encode())
for question in ("Passphrase:", "Again:"):
    wait(question)
    tell(sys.argv[1])
wait("to go on:")
tell("ERASE")
key = wait(r"\n  ([a-z-]{40,})\r")[1]
wait("have it:")
tell(key)
wait("start the computer again")
status = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
if sys.argv[1] in seen:
    sys.exit("The passphrase was shown.")
print(key)
sys.exit(status)
"""


def medium(packed, work):
    """A disk with the packed image, its list of checksums, the signature of a throwaway key, and that key."""
    home, files, disk = work / "gpg", work / "medium", work / "medium.raw"
    home.mkdir(mode=0o700)
    files.mkdir()
    shutil.copy(packed, files)
    with packed.open("rb") as image:
        (files / "SHA256SUMS").write_text(f"{hashlib.file_digest(image, 'sha256').hexdigest()}  {packed.name}\n")
    # Dated yesterday, as the guest's clock can be a second behind, and it refuses a key from the future.
    gpg = ["gpg", "--homedir", str(home), "--batch", "--quiet", "--armor",
           "--faked-system-time", f"{int(time.time()) - 86400}!"]
    subprocess.run([*gpg, "--passphrase", "", "--quick-gen-key", "test", "ed25519", "sign"], check=True)
    subprocess.run([*gpg, "--output", str(files / "SHA256SUMS.asc"), "--detach-sign", str(files / "SHA256SUMS")],
                   check=True)
    (files / "key").write_bytes(subprocess.check_output([*gpg, "--export"]))
    room = packed.stat().st_size // 1024 * 11 // 10 + 65536
    subprocess.run(["mkfs.ext4", "-q", "-d", str(files), str(disk), f"{room}k"], check=True)
    return disk


def install(machine, packed):
    """Run the installer on an empty disk, and leave the computer with only that disk. Returns the recovery key."""
    target = machine.work / "target.raw"
    target.touch()
    os.truncate(target, DISK)
    machine.disks = [medium(packed, machine.work), target]
    machine.start()
    machine.run("mkdir -p /run/medium && mount -o ro /dev/vdb /run/medium")
    person = base64.b64encode(PERSON.encode()).decode()
    key = machine.run(f"echo {person} | base64 -d > /run/person.py && python3 /run/person.py '{PASS}' "
                      "beonux-install --keyboard de --disk /dev/vdc --image-dir /run/medium --pubkey /run/medium/key", 600)
    if not re.fullmatch(r"[a-z-]{40,}", key):
        raise Failure(f"The installer gave no recovery key:\n{key}")
    machine.run("test ! -e /run/beonux-install")
    machine.run(f"! journalctl -b -q --no-pager -o cat | grep -F -e '{PASS}' -e '{key}'")
    machine.power_off()
    machine.disk, machine.disks, machine.serial = target, [], False
    return key


def wait_for_question(machine, name, seconds=90):
    """Wait until the start screen takes letters: one more dot after a key, and the same picture once it is deleted."""
    path = machine.results / f"{name}.png"

    def look():
        """What the screen shows a second later."""
        time.sleep(1)
        machine.screenshot(name)
        return path.read_bytes()

    end = time.monotonic() + seconds * PATIENCE
    while time.monotonic() < end:
        before = look()
        machine.press("x")
        typed = look()
        machine.press("backspace")
        if look() == before != typed:
            return
    raise Failure("The start screen never showed that it wants the passphrase")


def holds(path, text):
    """Whether these bytes stand anywhere on a disk. Parts that were never written are passed over."""
    with path.open("rb") as disk:
        at = 0
        while True:
            try:
                at = os.lseek(disk.fileno(), at, os.SEEK_DATA)
            except OSError:
                return False
            disk.seek(at)
            if text in disk.read(PART + len(text)):
                return True
            at += PART


def expect_encrypted(machine):
    """The files are on an encrypted partition that fills the disk, and nobody can read them without a key."""
    machine.run("findmnt -no SOURCE / | grep -q ^/dev/mapper/ && lsblk -rno FSTYPE /dev/vda | grep -qx crypto_LUKS")
    machine.run("test $(df --output=size -B1G / | tail -1) -ge 25")
    closed, plain = (os.urandom(12).hex() for _ in range(2))
    machine.run(f"echo {closed} > /home/beonux/secret; for esp in /efi /boot; do "
                f"if test -d $esp/EFI; then echo {plain} > $esp/plain; break; fi; done; sync")
    machine.power_off()
    if not holds(machine.disk, plain.encode()):
        raise Failure("This test cannot find a word that is on the disk")
    if holds(machine.disk, closed.encode()):
        raise Failure("A person's file can be read without the passphrase")
