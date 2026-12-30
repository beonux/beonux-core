"""The image test of what a person hears of a fault, and what it does not let pass."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import Clock, load

vm_failed = load("vm_failed")
Failure = vm_machine.Failure


class FailedTests(unittest.TestCase):
    """A small system that says what happened, and then keeps one thing to itself."""

    def setUp(self):
        """No waiting, and an empty folder for the pictures."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        clock = Clock()
        for module in (vm_failed, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=clock, PATIENCE=1))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def guest(self, **broken):
        """A system on which 0.0.2 has failed."""
        guest = Guest(None, self.folder, self.folder)
        guest.failed, guest.broken = "0.0.2", broken
        return guest

    def test_a_failed_version_is_named_and_stays_out(self):
        """The files of the version are gone first, or systemd would not offer it and the test would prove nothing."""
        guest = self.guest()
        vm_failed.expect_failed_version(guest, "0.0.2")
        self.assertTrue(guest.gone)

    def test_each_missing_word_about_the_version_is_seen(self):
        """The note, the window and the offer."""
        for words, broken in (
                ("the note says: 0.0.3", {"cat /var/lib/beonux": "0.0.3\nwhy"}),
                ("the note says: 0.0.2", {"cat /var/lib/beonux": "0.0.2"}),
                ("window does not name", {"beonux-update": "This computer runs Beonux 0.0.1."}),
                ("systemd to offer that version again", {"check-new": (1, "")}),
                ("is offered again: 0.0.2", {"beonux-upgrade check": "0.0.2"})):
            with self.subTest(words=words), self.assertRaisesRegex(Failure, words):
                vm_failed.expect_failed_version(self.guest(**broken), "0.0.2")

    def test_a_stopped_desktop_says_so_and_comes_back(self):
        """Five times it is started again. Return presses the button."""
        guest = self.guest()
        vm_failed.expect_stopped_desktop(guest)
        self.assertEqual((guest.stops, set(guest.shots), guest.keys), (5, {"desktop-stopped"}, [["ret"]]))
        self.assertEqual([window["app_id"] for window in guest.windows], ["welcome"])

    def test_a_desktop_that_flickers_or_stays_silent_is_seen(self):
        """No end of starts, no window, no desktop after the button, a window that stays, or one after a single stop."""
        silent, deaf = {"gives_up": 0}, {"press": lambda *_: None}
        for words, traits, broken in (
                ("without end", silent, {"show -p ActiveState": "active"}),
                ("the window that says so", silent, {}),
                ("vain for the desktop", {}, {"is-active -q dms": (3, "")}),
                ("the end of the window", deaf, {}),
                ("status 1 from: said=", {"gives_up": 1}, {})):
            guest = self.guest(**broken)
            vars(guest).update(traits)
            with self.subTest(words=words), self.assertRaisesRegex(Failure, words):
                vm_failed.expect_stopped_desktop(guest)

    def test_a_program_that_crashed_is_named(self):
        """The list has its name in it."""
        vm_failed.expect_no_crash(self.guest())
        with self.assertRaisesRegex(Failure, "SIGSEGV present /usr/bin/beonux-terminal"):
            vm_failed.expect_no_crash(self.guest(coredumpctl=(1, "SIGSEGV present /usr/bin/beonux-terminal")))

    def test_a_list_that_misses_a_crash_proves_nothing(self):
        """The list was empty, and nobody knew whether a crash would be in it."""
        with self.assertRaisesRegex(Failure, "vain for a crash in the list"):
            vm_failed.expect_no_crash(self.guest(**{"kill -s SEGV": "4242"}))


if __name__ == "__main__":
    unittest.main()
