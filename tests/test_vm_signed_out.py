"""What the image test says when a program of the person outlives the sign-out."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import Clock, load

vm_desktop = load("vm_desktop")


class SignedOutTests(unittest.TestCase):
    """A desktop that ends, and one that leaves something behind."""

    def guest(self, **broken):
        """A system on which some commands answer something else."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(mock.patch.multiple(vm_machine, time=Clock(), PATIENCE=1))
        guest = Guest(None, folder, folder)
        guest.broken = broken
        return guest

    def test_a_desktop_that_ends_passes(self):
        """Nobody is asked what stayed when nothing did."""
        guest = self.guest()
        vm_desktop.expect_signed_out(guest)
        self.assertFalse([command for command in guest.asked if "loginctl" in command])

    def test_a_program_that_stays_is_named(self):
        """The failure alone says which program it was, because the journal is cut."""
        guest = self.guest(**{"! pgrep -u beonux": (1, ""), "loginctl list-sessions": (0, "42 1 late-program")})
        with self.assertRaisesRegex(vm_machine.Failure, "in vain for the end of the session\n(.|\n)*late-program"):
            vm_desktop.expect_signed_out(guest)
