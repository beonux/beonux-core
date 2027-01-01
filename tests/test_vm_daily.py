"""The image test of Calculator, Calendar and Clock: a sum, an event, a timer, and nothing left behind."""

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
    """A system with the three apps."""

    def model(self):
        """An app opens its window, and the calendar has what was written."""
        return ((r"@.host beonux-calculator$", lambda _: self.open_once("org.beonux.Calculator")),
                (r"@.host beonux-calendar$", lambda _: self.open_once("org.beonux.Calendar")),
                (r"clock-window --page|beonux-clock plan$", lambda _: self.open_once("org.beonux.Clock")),
                (r"beonux-calendar plan 2>&1$", lambda _: ""),
                (r"calendar list [^|]*$", lambda _: json.dumps([{"title": "lunch"}])), *super().model())


class DailyTests(unittest.TestCase):
    """One sum and one event."""

    def computer(self, broken=None):
        """A computer on which these commands answer something else."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for module in (vm_daily, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=Clock(), PATIENCE=1))
        guest = Computer(None, folder, folder)
        guest.broken = broken or {}
        return guest

    def test_a_sum_and_an_event_are_typed_and_kept_as_pictures(self):
        """All three apps are used by keyboard alone."""
        guest = self.computer()
        vm_daily.expect_daily_apps(guest)
        self.assertLessEqual({"ai-opens", "calculator", "calendar-new", "calendar", "clock-panel", "clock-app", "clock-rings"}, set(guest.shots))

    def test_each_answer_of_the_daily_apps_must_be_right(self):
        """A wrong sum, a lost event, a file that others can read, and an app that stays or never rings are refused."""
        for command in ("wl-paste", "| grep -q lunch", "stat --format", "pgrep", "grep -q org.beonux.Calendar", "dash open",
                        "pw-play", "is-enabled beonux-clock", "clock plan", "grep -q org.beonux.Clock",
                        "list-timers", "is-enabled beonux-calendar", "calendar plan", "test ! -e /home/beonux/.local/share/beonux-calendar"):
            with self.subTest(command), self.assertRaises(vm_machine.Failure):
                vm_daily.expect_daily_apps(self.computer({command: (1, "broken")}))

    def test_an_app_that_opens_before_a_person_says_so_is_refused(self):
        """So is one that does not open with Return."""
        guest = self.computer()
        vm_daily.expect_opening(guest)
        early = next(command for command in guest.asked if command.startswith("!") or "&& !" in command or "! " in command)
        for command in (early, "windows | grep -q org.beonux.Calculator"):
            with self.subTest(command), self.assertRaises(vm_machine.Failure):
                vm_daily.expect_opening(self.computer({command: (1, "broken")}))

    def test_a_second_event_that_nobody_wrote_is_refused(self):
        """The list has what was typed, and no more."""
        two = json.dumps([{"title": "lunch"}, {"title": "lunch"}])
        guest = self.computer()
        guest.answers.insert(0, (re.compile(r"calendar list [^|]*$"), two))
        with self.assertRaisesRegex(vm_machine.Failure, "One lunch"):
            vm_daily.expect_calendar(guest)

    def test_a_card_without_a_task_is_refused(self):
        """After the sign-in of a new account Calendar says nothing."""
        guest = self.computer()
        guest.answers.insert(0, (re.compile(r"beonux-calendar plan"), "a card at 10:00"))
        with self.assertRaisesRegex(vm_machine.Failure, "no card is to be planned: a card at 10:00"):
            vm_daily.expect_calendar(guest)

    def test_a_card_that_the_desktop_refused_stops_the_test(self):
        """The card for a sum was missing on every image, and only a line of the journal said so."""
        guest = self.computer()
        guest.answers.insert(0, (re.compile(r"WARN scene"), "WARN scene: @Modules/DDash/Overview/CalculatorCard.qml[100:21]: ID"))
        with self.assertRaisesRegex(vm_machine.Failure, "left out a part"):
            vm_daily.expect_calendar(guest)

    def test_the_panel_under_the_clock_has_no_card_upon_another(self):
        """Calendar and Calculator are both in it, in six columns and five rows."""
        cards = json.loads((ROOT / "mkosi.extra/usr/share/beonux/dms/settings.json").read_text(encoding="utf-8"))["dashCards"]
        places = [(card["col"] + x, card["row"] + y) for card in cards for x in range(card["w"]) for y in range(card["h"])]
        self.assertEqual(sorted(places), [(x, y) for x in range(6) for y in range(5)])
        self.assertLessEqual({"agenda", "calendar", "calculator", "clock"}, {card["id"] for card in cards})

    def test_the_image_brings_the_daily_apps_from_a_known_commit(self):
        """The list of packages and the recipes agree."""
        packages = (ROOT / "mkosi.conf").read_text(encoding="utf-8")
        for name in ("calculator", "calendar", "clock"):
            self.assertIn(f"\n    beonux-{name}\n", packages)
            self.assertRegex((ROOT / f"packages/beonux-{name}/PKGBUILD").read_text(encoding="utf-8"), rf"(?m)^_{name}=[0-9a-f]{{40}}$")


if __name__ == "__main__":
    unittest.main()
