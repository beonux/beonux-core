"""The image started as a disc, as a virtual machine starts an .iso: nobody can write to it, and it installs all the same."""
import os

from vm_install import DISK, GERMAN, PASS, answer_installer, expect_encrypted, wait_for_question
from vm_machine import Failure


def disc(machine, _release):
    """Start from a disc drive, keep what changes in memory, install on an empty disk, and start from that disk alone."""
    target = machine.work / "target.raw"
    target.touch()
    os.truncate(target, DISK)
    machine.disks, machine.disc = [target], True
    machine.start()
    if (kind := machine.run("findmnt -no FSTYPE /").strip()) != "overlay":
        raise Failure(f"A disc needs a layer in memory over it, and the root is {kind}")
    machine.wait_for("the first account", "systemctl is-active beonux-create-account && systemctl is-active greetd", 90)
    machine.run("touch /etc/written && findmnt -no SOURCE /usr | grep -q ^/dev/mapper/")
    if failed := machine.run("systemctl --failed --no-legend --plain || true").strip():
        raise Failure(f"Failed on a disc: {failed}")
    # The launcher and the welcome window offer to install. No session is opened for this.
    machine.run("install -d -o beonux /run/first && setpriv --reuid=beonux --regid=beonux --init-groups "
                "env HOME=/run/first USER=beonux /usr/libexec/beonux-first-login")
    machine.run("test -e /run/first/.local/share/applications/org.beonux.Install.desktop")
    answer_installer(machine, "stays")
    machine.power_off()
    machine.disk, machine.disks, machine.disc, machine.serial = target, [], False, False

    def open_disk():
        """Type the passphrase when the start screen asks."""
        wait_for_question(machine, "installed")
        machine.type(PASS.translate(GERMAN))

    machine.start(answer=open_disk)
    machine.wait_for("the first account", "systemctl is-active beonux-create-account && test -d /home/beonux", 60)
    expect_encrypted(machine)
