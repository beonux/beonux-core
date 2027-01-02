"""Boot an updated encrypted installation, choose its previous version from the USB stick, and start the disk alone."""
import shlex

from vm_desktop import version
from vm_machine import Failure
from vm_repair import MOUNT_INSTALLED_ESP, use_recovery_stick
from vm_second import offer_signed

CHOOSE_PREVIOUS = r"""
shopt -s nullglob
older=("$start"/EFI/Linux/*_"$1".efi)
newer=("$start"/EFI/Linux/*_"$2".efi)
if [[ "$1" == "$2" || ${#older[@]} != 1 || ${#newer[@]} != 1 ]]; then
    echo "Expected a kept boot entry for both $1 and $2 on the installed disk" >&2
    exit 1
fi
beonux-recovery --efi "$start" slots
beonux-recovery --efi "$start" rollback
grep -Fx "default $(basename "${older[0]}")" "$start/loader/loader.conf"
"""


def check_installed_rollback(machine, release, unlock):
    """Record both running versions and the start entry chosen from the recovery stick."""
    old = version(machine)
    offer_signed(machine, release)
    trial = machine.run("beonux-update --try-once", 600)
    (machine.results / "installed-update-trial.log").write_text(trial + "\n", encoding="utf-8")
    machine.power_off()

    def boot(name, expected):
        """Unlock the target alone and check its running version and saved home file."""
        machine.start(answer=lambda: unlock(name))
        actual = version(machine)
        if actual != expected:
            raise Failure(f"Expected {expected} on the installed disk after {name}, found {actual}")
        machine.run("test ! -e /etc/only-on-the-key && grep -Fx keep /home/beonux/file")
        return actual

    new = boot("updated", release.version)
    machine.run("systemctl start beonux-health.service", 180)
    machine.wait_for("approval of the installed update", "systemctl is-active -q systemd-bless-boot.service")
    kept = machine.run("beonux-update --keep", 60)
    (machine.results / "installed-update-kept.log").write_text(kept + "\n", encoding="utf-8")
    machine.power_off()
    boot("kept", new)
    command = shlex.join(["bash", "-c", MOUNT_INSTALLED_ESP + CHOOSE_PREVIOUS, "recovery", old, new, "/dev/vda"])
    transcript = use_recovery_stick(machine, lambda: machine.run(command, 60))
    back = boot("rolled-back", old)
    (machine.results / "installed-rollback.log").write_text(
        f"Installed: {old}\nUpdated: {new}\n{transcript}\nAfter recovery, disk alone: {back}\n", encoding="utf-8")
