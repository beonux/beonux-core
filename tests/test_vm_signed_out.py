"""What the image test says when a program of the person outlives the sign-out."""
import contextlib
import io
import subprocess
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

    def test_rules_that_never_reach_their_file_are_seen(self):
        """The switch in the settings said On while the file was not there."""
        vm_desktop.expect_window_rules(self.guest())
        for name in ("private", "colors"):
            with self.subTest(name=name), self.assertRaises(vm_machine.Failure):
                vm_desktop.expect_window_rules(self.guest(**{f"dms/{name}.kdl": (1, "")}))

    def test_a_second_store_of_the_clipboard_is_seen(self):
        """What a person deleted in the desktop would live on in it."""
        vm_desktop.expect_one_clipboard(self.guest())
        with self.assertRaises(vm_machine.Failure):
            vm_desktop.expect_one_clipboard(self.guest(**{"! pgrep -u beonux -af": (1, "wl-paste --watch cliphist store")}))

    def test_the_deaf_helper_is_one_that_systemd_can_read(self):
        """The words arrive in the file as three lines, whatever quotes they passed on the way."""
        guest = self.guest()
        vm_desktop.leave_a_deaf_helper(guest)
        written = next(command for command in guest.asked if "printf" in command).partition(" | ")[0]
        lines = subprocess.run(["bash", "-c", written], capture_output=True, text=True, check=True).stdout.splitlines()
        self.assertEqual(lines[:2], ["[Service]", "ExecStart="])
        self.assertRegex(lines[2], r'^ExecStart=/bin/sh -c "trap : TERM; .*done"$')

    def test_a_deaf_helper_holds_nobody_up(self):
        """Without the limit a person who signs out waits up to 90 seconds before they can sign in again."""
        folder = Path(__file__).parents[1] / "mkosi.extra/usr/lib/systemd/user"
        limit = (folder / "mpris-proxy.service.d/10-beonux.conf").read_text(encoding="utf-8")
        self.assertIn("[Service]\nTimeoutStopSec=2s\n", limit)
