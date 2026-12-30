"""The image test of Calculator and Calendar: a sum, an event, and nothing left behind."""

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import SCRIPTS, Clock, load

vm_daily = load("vm_daily")
ROOT = Path(SCRIPTS).parent


class Computer(Guest):
    """A system with both apps."""

    def model(self):
        """An app opens its window, and the calendar has what was written."""
        return ((r"@.host beonux-calculator$", lambda _: self.open_once("org.beonux.Calculator")),
                (r"@.host beonux-calendar$", lambda _: self.open_once("org.beonux.Calendar")),
                (r"calendar list [^|]*$", lambda _: json.dumps([{"title": "lunch"}])), *super().model())


class DailyTests(unittest.TestCase):
    """One sum and one event."""

    def computer(self, broken=None):
        """A computer on which these commands answer something else."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(mock.patch.multiple(vm_machine, time=Clock(), PATIENCE=1))
        guest = Computer(None, folder, folder)
        guest.broken = broken or {}
        return guest

    def test_a_sum_and_an_event_are_typed_and_kept_as_pictures(self):
        """Both apps are used by keyboard alone."""
        guest = self.computer()
        vm_daily.expect_daily_apps(guest)
        self.assertLessEqual({"calculator", "calendar-new", "calendar"}, set(guest.shots))

    def test_each_answer_of_both_apps_must_be_right(self):
        """A wrong sum, a lost event, a file that others can read, and an app that stays are refused."""
        for command in ("wl-paste", "| grep -q lunch", "stat --format", "pgrep", "grep -q org.beonux.Calendar"):
            with self.subTest(command), self.assertRaises(vm_machine.Failure):
                vm_daily.expect_daily_apps(self.computer({command: (1, "broken")}))

    def test_a_second_event_that_nobody_wrote_is_refused(self):
        """The list has what was typed, and no more."""
        two = json.dumps([{"title": "lunch"}, {"title": "lunch"}])
        guest = self.computer()
        guest.answers.insert(0, (re.compile(r"calendar list [^|]*$"), two))
        with self.assertRaisesRegex(vm_machine.Failure, "One lunch"):
            vm_daily.expect_calendar(guest)

    def test_the_image_brings_both_apps_from_a_known_commit(self):
        """The list of packages and the recipes agree."""
        packages = (ROOT / "mkosi.conf").read_text(encoding="utf-8")
        for name in ("calculator", "calendar"):
            self.assertIn(f"\n    beonux-{name}\n", packages)
            self.assertRegex((ROOT / f"packages/beonux-{name}/PKGBUILD").read_text(encoding="utf-8"), rf"(?m)^_{name}=[0-9a-f]{{40}}$")


if __name__ == "__main__":
    unittest.main()
