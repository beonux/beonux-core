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
        self.assertIn("Failed on a disc: nothing", self.run_it())
        self.assertEqual((self.guest.starts, self.guest.disc, self.guest.disks, self.guest.disk.name), (2, False, [], "target.raw"))
        self.assertEqual(self.guest.secrets, {vm_install.PASS, RECOVERY})

    def test_a_disc_without_the_layer_in_memory_fails(self):
        """The root would be one that nobody can write to."""
        self.guest.broken = {"findmnt -no FSTYPE /": (0, "btrfs")}
        with self.assertRaisesRegex(vm_machine.Failure, "the root is btrfs"):
            self.run_it()


if __name__ == "__main__":
    unittest.main()
