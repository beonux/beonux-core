"""A start without the disk of the system, on a computer whose journal is made up."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_start_partition import Tools
from stand_in_vm import Clock, load

refusals = load("vm_refusals")
Failure = vm_machine.Failure


class WithoutDiskTests(unittest.TestCase):
    """The start file is started by itself."""

    def setUp(self):
        """The stand-ins, and a computer that notes how it was switched on."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(mock.patch.object(sys.modules["sign_image"], "tool", Tools().run))
        self.enterContext(mock.patch.multiple(refusals, time=Clock(), PATIENCE=1))
        self.guest = Guest(None, self.folder, self.folder)
        self.guest.write_disk()
        self.guest.power_on = self.power_on
        self.line = "Reached target Emergency Mode."

    def power_on(self):
        """It has the start file and no serial line, and says one thing."""
        self.guest.starts += 1
        self.assertEqual(self.guest.more, ("-kernel", str(self.folder / "alone.efi")))
        self.assertEqual((self.folder / "alone.efi").read_bytes(), b"system")
        if self.line:
            self.guest.write_journal(self.line)

    def expect(self):
        """Run it, and return what it printed."""
        with contextlib.redirect_stdout(io.StringIO()) as said:
            refusals.expect_stop_without_disk(self.guest)
        return said.getvalue()

    def test_a_system_that_stops_without_its_disk_passes(self):
        """The next start has its start menu and its serial line again."""
        self.assertEqual(self.expect(), "Without its disk the system stops\n")
        self.assertEqual((self.guest.more, self.guest.serial), ((), True))

    def test_a_system_that_goes_on_in_memory_fails(self):
        """That was the fault."""
        for self.line in ("systemd[1]: Switching root.", "Reached target Multi-User System."):
            with self.subTest(line=self.line), self.assertRaisesRegex(Failure, "went on without its disk"):
                self.guest.serial = True
                self.expect()

    def test_a_system_that_says_nothing_of_it_fails(self):
        """A computer that hangs, or never says a word, proves nothing."""
        for self.line in ("Expecting device /dev/gpt-auto-root", None):
            with self.subTest(line=self.line), self.assertRaisesRegex(Failure, f"neither stopped nor went on.*{'gpt-auto-root' if self.line else 'last: $'}"):
                self.guest.serial = True
                self.expect()

    def test_a_read_that_fails_for_another_reason_is_no_refusal(self):
        """The command itself can be missing. The kernel has to name the block."""
        self.guest.serial = False
        with self.assertRaisesRegex(Failure, "refused no changed block, .*dd: command not found"):
            refusals.expect_named_block(self.guest, 20000, "dd: command not found")
        self.guest.write_journal("device-mapper: verity: 254:2: data block 20000 is corrupted")
        self.assertIsNone(refusals.expect_named_block(self.guest, 20000, ""))


if __name__ == "__main__":
    unittest.main()
