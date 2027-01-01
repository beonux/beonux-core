"""Open the repair shell on an installed, encrypted Beonux from a USB stick, as a person does when their computer no longer starts."""
import base64

from vm_install import PASS
from vm_machine import silent_on

# Unlocks the disk, reads a file and leaves one. The numbers are added up, so that the echo of the terminal is no answer.
REPAIR = r"""
import os, pty, re, select, sys, time
# The question for the secret is in the language of the system. Here it is always the same one.
os.environ["LC_ALL"] = "C.UTF-8"
pid, fd = pty.fork()
if not pid:
    os.execvp(sys.argv[2], sys.argv[2:])
seen, sent = "", 0
def wait(what):
    global seen, sent
    while not (found := re.search(what, seen[sent:])):
        if not select.select([fd], [], [], 60)[0]:
            sys.exit(seen + "\nThe repair shell said nothing for 60 seconds. It should say: " + what)
        try:
            part = os.read(fd, 4096).decode()
        except OSError:
            part = ""
        if not part:
            sys.exit(seen + "\nThe repair shell ended before: " + what)
        seen += part
    sent += found.end()
def tell(text):
    time.sleep(0.3)
    os.write(fd, (text + "\n").encode())
wait("your recovery key")
wait("[Pp]assphrase[^:]*:")
tell(sys.argv[1])
wait("to leave it")
tell('test ! -e /etc/only-on-the-key && echo "disk-$((40 + 2)) $(cat /home/beonux/file)"')
wait("disk-42 keep")
tell('echo mended >> /home/beonux/mended; echo no > /usr/changed || echo "whole-$((40 + 2))"')
wait("whole-42")
tell("exit")
status = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
if sys.argv[1] in seen:
    sys.exit("The secret was shown.")
sys.exit(status)
"""


def repair(machine, key):
    """Start from the USB stick beside the installed disk. The shell opens with each secret, and locks the disk again."""
    installed = machine.disk
    machine.power_off()
    machine.disk, machine.disks, machine.usb = machine.work / "disk.raw", [installed], True
    machine.start()
    machine.run("test -e /etc/only-on-the-key")
    # Both hold the same version, so their partitions have the same numbers. The system once came from the disk (F238).
    machine.run("lsblk -sno NAME /dev/mapper/usr | grep -q sda")
    machine.run(silent_on("lsblk -sno NAME /dev/mapper/usr", "vda"))
    machine.run(f"echo {base64.b64encode(REPAIR.encode()).decode()} | base64 -d > /run/repair.py")
    for secret in (key, PASS):
        machine.run(f"python3 /run/repair.py '{secret}' beonux-recovery chroot --device $(blkid -t TYPE=crypto_LUKS -o device)", 120)
        machine.run("test ! -e /dev/mapper/beonux-recovery-root && ! findmnt -S /dev/mapper/beonux-recovery-root")
    machine.power_off()
    machine.disk, machine.disks, machine.usb = installed, [], False
