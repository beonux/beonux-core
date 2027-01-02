"""Install the image on an empty disk with our own installer, and start from that encrypted disk as a person would.

There is no serial line at those starts: with one, Plymouth asks in plain text there, and a start screen that shows
no question would go unnoticed.
"""
import base64
import errno
import json
import os
import re
import time
from pathlib import Path

from vm_machine import PATIENCE, Failure, silent_on

PASS, WRONG = "lazy blue river", "another word"
# The person has a German keyboard, and QEMU presses the keys of a US one: y and z change places, and so on.
GERMAN = str.maketrans("yz-", "zy/")
# From these the start files make what only this computer knows, so a disk may not keep those of the key.
OWN = 'cd "$(bootctl --print-esp-path)/loader" && sha256sum random-seed boot-secret-mixin'
# What somebody could put beside the system of the key. The disk would give it to its own system at every start.
EXTRA = ("loader/credentials/other.cred", "loader/entries/other.conf", "loader/addons/other.addon.efi",
         "EFI/systemd/drivers/otherx64.efi", "EFI/BOOT/other.efi", "EFI/Linux/other.efi", "EFI/other/other.efi",
         "EFI/Linux/other.efi.extra.d/other.addon.efi", "other.txt")
# The smallest disk that the installer takes, so what the website promises is what is tried.
DISK = 7_324_219 * 4096  # 30 GB, and whole blocks for every size of them: half a block at the end cannot be read
PART = 8 << 20
# Types the answers of a person at a terminal, and prints the recovery key at the end.
PERSON = r"""
import os, pty, re, sys, time
pid, fd = pty.fork()
if not pid:
    os.execvp(sys.argv[3], sys.argv[3:])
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
os.write(fd, b"typed too early\n")  # before the first question, so it answers none
for question in ("Passphrase:", "Again:"):
    wait(question)
    tell(sys.argv[1])
wait("to go on:")
tell("ERASE")
if sys.argv[2] == "closes":
    wait("recovery key at the end")
    time.sleep(1)
    os.close(fd)  # the window is gone, and with it the terminal
    sys.exit()
key = wait(r"\n  ([a-z-]{40,})\r")[1]
wait("have it:")
tell(key)
wait("start the computer again")
try:
    while os.read(fd, 4096):  # its last words, so that it can end
        pass
except OSError:
    pass
status = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
if sys.argv[1] in seen:
    sys.exit("The passphrase was shown.")
print(key)
sys.exit(status)
"""


def answer_installer(machine, how):
    """Run the installer as a person does, who "stays" to the end or "closes" the window. Returns the recovery key."""
    person = base64.b64encode(PERSON.encode()).decode()
    machine.run(f"echo {person} | base64 -d > /run/person.py")
    return machine.run(f"python3 /run/person.py '{PASS}' {how} beonux-install --keyboard de --disk /dev/vda", 900)


def check_install_inhibitor(machine, writing):
    """Read logind's actual block on sleep and lid handling while the installer's window is closed."""
    command = ("busctl --json=short call org.freedesktop.login1 /org/freedesktop/login1 "
               "org.freedesktop.login1.Manager ListInhibitors")
    rows = json.loads(machine.run(command))["data"][0]
    matches = [row for row in rows if row[1:3] == ["Beonux", "Installing"]]
    with (machine.results / "install-inhibitors.jsonl").open("a", encoding="utf-8") as report:
        print(json.dumps({"writing": writing, "inhibitors": matches}), file=report)
    if writing:
        required = {"sleep", "handle-lid-switch"}
        holders = [pid for what, _, _, mode, uid, pid in matches if (mode, uid) == ("block", 0) and required <= set(what.split(":"))]
        if len(holders) != 1:
            raise Failure(f"The running installer has no block on both sleep and the lid switch: {matches}")
        machine.run(f"grep -Fq '/beonux-writing.service' /proc/{int(holders[0])}/cgroup")
    elif matches:
        raise Failure(f"The finished installer still blocks sleep: {matches}")


def install(machine, sector):
    """Start from a USB stick, run the installer on an empty disk, and leave the computer with only that disk.

    Returns the recovery key, and what the start secrets of the USB stick look like.
    """
    target = machine.work / "target.raw"
    target.touch()
    os.truncate(target, DISK)
    # The USB stick and target can have different logical sector sizes.
    machine.disks, machine.usb, machine.sector = [target], True, sector
    machine.start()
    # What a person did on the key must not reach the disk.
    machine.run("touch /etc/only-on-the-key")
    # The start partition comes with the first question for it, and its other name a little later than the first shell.
    machine.wait_for("the start partition", "ls \"$(bootctl --print-esp-path)/EFI\"")
    machine.run(f"cd \"$(bootctl --print-esp-path)\" && mount -o remount,rw . && "
                f"for file in {' '.join(EXTRA)}; do mkdir -p $(dirname $file) && touch $file || exit 1; done")
    report = machine.run(Path(__file__).with_name("vm-copied-disk.sh").read_text(encoding="utf-8"), 180)
    (machine.results / "copied-disk-id.log").write_text(report + "\n", encoding="utf-8")
    # Only the language does. This shell keeps the one it started with.
    machine.run("echo LANG=fr_FR.UTF-8 > /etc/locale.conf")
    # Nothing that happens to the window may leave half a system on the disk.
    answer_installer(machine, "closes")
    machine.run("systemctl is-active beonux-writing")
    check_install_inhibitor(machine, writing=True)
    machine.run("! beonux-install --dry-run --disk /dev/vda")
    machine.run("while systemctl is-active --quiet beonux-writing; do sleep 1; done; test -e /run/beonux-installed", 900)
    check_install_inhibitor(machine, writing=False)
    key = answer_installer(machine, "stays")
    if not re.fullmatch(r"[a-z-]{40,}", key):
        raise Failure(f"The installer gave no recovery key:\n{key}")
    machine.run("test ! -e /run/beonux-install")
    machine.run(silent_on("journalctl -b -q --no-pager -o cat", f"{PASS}|{key}"))
    of_key = machine.run(OWN)
    machine.power_off()
    machine.disk, machine.disks, machine.usb, machine.serial = target, [], False, False
    return key, of_key


def expect_own_secrets(machine, of_key):
    """The disk made its own at its first start."""
    if set(machine.run(OWN).splitlines()) & set(of_key.splitlines()):
        raise Failure("The disk starts with a secret of the USB stick")
    left = machine.run("cd $(bootctl --print-esp-path) && find . -iname '*other*' ! -type d")
    if left.strip():
        raise Failure(f"The disk took what somebody had put on the USB stick:\n{left}")


def wait_for_question(machine, name, seconds=90):
    """Wait until the start screen takes letters: one more dot after a key, and the same picture once it is deleted.

    No key before the logo holds still: one that comes while the start program loads opens its menu, which waits for
    ever. The firmware shows a logo too. When the menu came all the same and stays, its first line is chosen.
    """
    path = machine.results / f"{name}.png"

    def look():
        """What the screen shows a second later."""
        time.sleep(1)
        machine.screenshot(name)
        return path.read_bytes()

    end = time.monotonic() + seconds * PATIENCE
    before, still = b"", 0
    while time.monotonic() < end:
        last, before = before, look()
        still = still + 1 if before == last else 0
        if still == 10:
            machine.press("ret")
        # A black screen, or one with only text, is under five kilobytes. The start screen has nine or more.
        if len(before) < 7_000 or not still:
            continue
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
            except OSError as error:
                if error.errno == errno.ENXIO:
                    return False
                raise
            disk.seek(at)
            if text in disk.read(PART + len(text)):
                return True
            at += PART


def expect_encrypted(machine):
    """The files are on an encrypted partition that fills the disk, and nobody can read them without a key."""
    machine.run(f'test "$(blockdev --getss /dev/vda)" = {machine.sector}')
    machine.run("findmnt -no SOURCE / | grep -q ^/dev/mapper/ && lsblk -rno FSTYPE /dev/vda | grep -qx crypto_LUKS")
    # AES-256: XTS takes two keys, so 512 bits. A quantum computer halves the strength of a key, and 128 bits stay enough.
    machine.run("cryptsetup luksDump $(blkid -t TYPE=crypto_LUKS -o device) | grep -qE '^[[:space:]]*Key: +512 bits'")
    machine.run("test $(df --output=size -B1G / | tail -1) -ge 18")
    closed, plain = (os.urandom(12).hex() for _ in range(2))
    machine.run(f"echo {closed} > /home/beonux/secret; for esp in /efi /boot; do "
                f"if test -d $esp/EFI; then echo {plain} > $esp/plain; break; fi; done; sync")
    machine.power_off()
    if not holds(machine.disk, plain.encode()):
        raise Failure("This test cannot find a word that is on the disk")
    if holds(machine.disk, closed.encode()):
        raise Failure("A person's file can be read without the passphrase")
