"""Open the repair shell on an installed, encrypted Beonux from a USB stick, as a person does when their computer no longer starts."""
import base64
import shlex

from vm_install import EXTRA, PASS
from vm_machine import Failure, silent_on

# Compare the two EFI boot menus the recovery stick supplies.
CHECK_MENUS = r"""
for file in "$menu" EFI/systemd/systemd-bootx64.efi; do
    wanted=$(cd "$stick" && sha256sum "$file")
    printf '%s\n' "$wanted"
    (cd "$start" && printf '%s\n' "$wanted" | sha256sum -c -)
done
"""

# The VM attaches its disposable installed disk as /dev/vda, and the running stick as USB.
# Select partitions by type on that disk. Their numbers differ between image profiles.
DISCOVER_INSTALLED = r"""
for attempt in {1..30}; do
    esp=$(lsblk -lnpo PATH,PARTTYPE "$3" | awk 'tolower($2) == "c12a7328-f81f-11d2-ba4b-00a0c93ec93b" {print $1}') || esp=
    root=$(lsblk -lnpo PATH,FSTYPE "$3" | awk '$2 == "crypto_LUKS" {print $1}') || root=
    if test -b "$esp" && test -b "$root"; then break; fi
    sleep 1
done
if ! test -b "$esp" || ! test -b "$root"; then
    echo "Expected one EFI partition and one encrypted root on $3." >&2
    lsblk -o PATH,SIZE,LOG-SEC,PARTTYPE,FSTYPE,MOUNTPOINTS "$3" >&2
    exit 1
fi
printf 'Installed EFI partition %s and encrypted root %s on %s\n' "$esp" "$root" "$3"
"""

MOUNT_INSTALLED_ESP = "set -euo pipefail\nexport LC_ALL=C.UTF-8\n" + DISCOVER_INSTALLED + r"""
if ! stick=$(bootctl --print-esp-path); then
    echo "Could not locate the recovery stick's EFI partition." >&2
    findmnt -t vfat,autofs >&2
    exit 1
fi
start=$(mktemp -d /run/beonux-test-efi.XXXXXX)
mount -t vfat "$esp" "$start"
trap 'umount "$start" && rmdir "$start"' EXIT
if [[ "$start" -ef "$stick" ]]; then echo "The EFI partition belongs to the running stick." >&2; exit 1; fi
findmnt -no SOURCE,FSTYPE --mountpoint "$start"
"""

CHECK_INSTALLED = MOUNT_INSTALLED_ESP + r"""
beonux-recovery --efi "$start" status
if answer=$(beonux-recovery --efi "$start" rollback 2>&1); then
    echo "A fresh installation offered an older version" >&2
    exit 1
fi
printf '%s\n' "$answer"
[[ "$answer" == *"one version only"* ]]
chosen=$(beonux-recovery --efi "$start" slots | awk '$2 == "kept" {print $1}')
test -f "$start/EFI/Linux/$chosen"
beonux-recovery --efi "$start" rollback --slot "$chosen"
grep -Fx "default $chosen" "$start/loader/loader.conf"
printf '%s\n' "$1" | beonux-recovery --efi "$start" check-fs --device "$root"
test ! -e /dev/mapper/beonux-recovery-root
for secret in "$2" "$1"; do
    python3 "$(dirname "$0")/repair.py" "$secret" beonux-recovery --efi "$start" chroot --device "$root"
    test ! -e /dev/mapper/beonux-recovery-root
    if findmnt -S /dev/mapper/beonux-recovery-root; then exit 1; fi
done
echo "Both repair shells have closed"

# Restore a missing fallback menu. Compare both signed menu files against the stick
# and leave the installed disk ready for the disk-only boot that follows this test.
menu=EFI/BOOT/BOOTX64.EFI
mv "$start/$menu" "$start/$menu.saved"
beonux-recovery --efi "$start" repair-boot
""" + CHECK_MENUS + r"""
for file in "${@:4}"; do test ! -e "$start/$file"; done
rm "$start/$menu.saved"
"""


def check_installed_recovery(machine, key):
    """Check the installed root and repair its EFI files from the running stick. Keep the guest's evidence."""
    machine.run(f"echo {base64.b64encode(REPAIR.encode()).decode()} | base64 -d > /run/repair.py")
    script = base64.b64encode(CHECK_INSTALLED.encode()).decode()
    machine.run(f"echo {script} | base64 -d > /run/check-installed-recovery")
    args = shlex.join([PASS, key, "/dev/vda", *EXTRA])
    try:
        report = machine.run(f"bash /run/check-installed-recovery {args}", 420)
    except Failure as why:
        raise Failure(str(why).replace(key, "[recovery key]").replace(PASS, "[passphrase]")) from None
    if key in report or PASS in report:
        raise Failure("Recovery showed a secret in its output")
    (machine.results / "installed-recovery.log").write_text(report + "\n", encoding="utf-8")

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


def leave_file(machine):
    """Put a file in the first account's home, to look for later."""
    machine.wait_for("the first account", "test -d /home/beonux && systemctl is-active -q beonux-create-account")
    machine.run("echo keep > /home/beonux/file && sync")


def use_recovery_stick(machine, action, verify_boot=None):
    """Start the stick with the installed disk attached, run the check, then leave only the installed disk."""
    installed = machine.disk
    machine.power_off()
    machine.disk, machine.disks, machine.usb = machine.work / "disk.raw", [installed], True
    machine.start()
    if verify_boot:
        verify_boot(machine)
    machine.run("test -e /etc/only-on-the-key")
    # Both hold the same version, so their partitions have the same numbers. The system once came from the disk (F238).
    machine.run("lsblk -sno NAME /dev/mapper/usr | grep -q sda")
    machine.run(silent_on("lsblk -sno NAME /dev/mapper/usr", "vda"))
    result = action()
    machine.power_off()
    machine.disk, machine.disks, machine.usb = installed, [], False
    return result


def repair(machine, key, verify_boot=None):
    """Open the shell with each secret and lock the disk after both sessions."""
    use_recovery_stick(machine, lambda: check_installed_recovery(machine, key), verify_boot)
