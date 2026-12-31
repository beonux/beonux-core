"""What the image test asks of a stick that other computers read."""
import unittest
from pathlib import Path

from stand_in_vm import load

vm_sticks = load("vm_sticks")
ROOT = Path(__file__).resolve().parent.parent


class Machine:
    """A computer that only writes down what it is told."""

    def __init__(self):
        """Nothing was asked yet."""
        self.asked = []

    def run(self, command, _seconds):
        """Keep the command."""
        self.asked.append(command)


class StickTests(unittest.TestCase):
    """Sticks for Windows, Macs and cameras."""

    def test_the_image_brings_what_formats_a_stick_for_others(self):
        """Without these two, udisks answers that mkfs is missing, and Disks shows the choice in grey."""
        packages = (ROOT / "mkosi.conf").read_text(encoding="utf-8").split()
        for name in "dosfstools", "exfatprogs":
            self.assertIn(name, packages)

    def test_each_kind_of_stick_is_formatted_as_disks_does_it(self):
        """FAT and exFAT, by udisks, and never on a real disk."""
        machine = Machine()
        vm_sticks.expect_sticks(machine)
        self.assertEqual(len(machine.asked), 2)
        for kind, command in zip(("vfat", "exfat"), machine.asked, strict=True):
            self.assertIn(f"Block Format 'sa{{sv}}' {kind} 1 label s STICK", command)
            self.assertIn("losetup -f --show /var/tmp/beonux-stick.img", command)
            self.assertNotIn("/dev/sd", command)
            self.assertNotIn("\n", command)
