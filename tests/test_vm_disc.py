"""The case "disc" of test-vm.py: the image as an .iso, which nobody can write to."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import RECOVERY, Guest, vm_machine
from stand_in_vm import Clock, load

test_vm = load("test-vm")
vm_install = sys.modules["vm_install"]
ROOT = Path(__file__).parents[1]


class DiscTests(unittest.TestCase):
    """The case with a made-up system."""

    def setUp(self):
        """One folder, and a clock that does not wait."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for module in (vm_install, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=Clock(), PATIENCE=1))
        self.guest = Guest(None, folder, folder)

    def run_it(self):
        """The case, and what it says."""
        with contextlib.redirect_stdout(io.StringIO()) as said:
            test_vm.CASES["disc"](self.guest, None)
        return said.getvalue()

    def test_a_disc_starts_installs_and_is_not_needed_afterwards(self):
        """The installed system asks for its passphrase, with no disc in the computer."""
        self.run_it()
        self.assertEqual((self.guest.starts, self.guest.disc, self.guest.disks, self.guest.disk.name), (2, False, [], "target.raw"))
        self.assertEqual(self.guest.secrets, {vm_install.PASS, RECOVERY})

    def test_a_disc_without_the_layer_in_memory_fails(self):
        """The root would be one that nobody can write to."""
        self.guest.broken = {"findmnt -no FSTYPE /": (0, "btrfs")}
        with self.assertRaisesRegex(vm_machine.Failure, "the root is btrfs"):
            self.run_it()

    def test_a_part_that_fails_on_a_disc_is_told(self):
        """What has no use on a disc is left out, so nothing may fail."""
        self.guest.broken = {"systemctl --failed": (0, "a.service loaded failed failed")}
        with self.assertRaisesRegex(vm_machine.Failure, "Failed on a disc: a.service"):
            self.run_it()


class LayerTests(unittest.TestCase):
    """The layer in memory belongs to a disc, and to nothing else."""

    def test_a_disk_keeps_what_a_person_saves(self):
        """An ordinary disk is mounted read-only at first as well, and once got the layer: all was gone after a restart."""
        unit = (ROOT / "initrd/usr/lib/systemd/system/beonux-disc.service").read_text(encoding="utf-8")
        rule = (ROOT / "initrd/usr/lib/udev/rules.d/99-beonux-disc.rules").read_text(encoding="utf-8")
        self.assertIn("\nConditionPathExists=/dev/beonux-read-only\n", unit)
        self.assertNotIn("ConditionPathIsReadWrite", unit)
        self.assertRegex(rule, r'ENV\{ID_PART_GPT_AUTO_ROOT\}=="1", ATTR\{ro\}=="1", SYMLINK\+="beonux-read-only"')

    def test_a_disc_is_known_by_its_drive(self):
        """systemd reads the partitions of a disc through a loop device, and that one says it can be written."""
        rules = (ROOT / "initrd/usr/lib/udev/rules.d/99-beonux-disc.rules").read_text(encoding="utf-8").splitlines()
        drive = [rule for rule in rules if 'ENV{ID_CDROM}=="1"' in rule and not rule.startswith("#")]
        self.assertEqual(len(drive), 1)
        self.assertIn('ENV{ID_PART_GPT_AUTO_ROOT_DISK_NEEDS_LOOP}=="1"', drive[0])
        self.assertIn('SYMLINK+="beonux-read-only"', drive[0])

    def test_what_has_no_use_on_a_disc_is_left_out_there(self):
        """The layer leaves a mark, and each of them looks for it."""
        unit = (ROOT / "initrd/usr/lib/systemd/system/beonux-disc.service").read_text(encoding="utf-8")
        self.assertIn("ExecStart=/usr/bin/touch /run/beonux-disc\n", unit)
        found = sorted((ROOT / "mkosi.extra/usr/lib/systemd/system").glob("*.service.d/beonux-disc.conf"))
        self.assertEqual(len(found), 3)
        for part in found:
            self.assertIn("ConditionPathExists=!/run/beonux-disc\n", part.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
