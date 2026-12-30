"""Tests for the check that light and dark follow the sun."""
import sys
import unittest

from test_vm_cases import Failure, WithGuest

sun = sys.modules["vm_sun"]


class SunTests(WithGuest):
    """A desktop that changes with the sun, and two that do not."""

    def test_the_sun_stands_highest_over_greenwich_at_twelve(self):
        """And in the morning of Greenwich further east."""
        self.assertEqual([sun.noon_is_at(hour * 3600) for hour in (0, 6, 12, 18, 30)], [180, 90, 0, -90, 90])

    def test_the_desktop_changes_at_noon_and_at_midnight(self):
        """Both places are asked for, and a person's own choice comes last."""
        guest = self.guest("sun")
        sun.expect_sun(guest)
        self.assertEqual(list(dict.fromkeys(guest.shots)), ["sun-noon", "sun-midnight"])
        places = [command.split("'")[1].split(",") for command in guest.asked if "set weatherPlace" in command]
        self.assertEqual([place[2] for place in places], ["Noon", "Midnight", "London"])
        self.assertEqual(abs(int(places[0][1]) - int(places[1][1])), 180)

    def test_a_desktop_that_ignores_the_sun_is_seen(self):
        """One stays dark at noon, the other stays light at midnight."""
        for look, words in (("light", "light look where it is noon"), ("dark", "dark look where it is midnight")):
            with self.subTest(look=look), self.assertRaisesRegex(Failure, words):
                sun.expect_sun(self.guest(look, **{f"grep -qx {look}": (1, "")}))


if __name__ == "__main__":
    unittest.main()
