"""The first start asks for the time zone, and must be able to set it without a password."""

import unittest

from test_printing import settings


class ClockRuleTests(unittest.TestCase):
    """What the rule allows, and to whom."""

    def test_the_right_covers_the_time_zone_only(self):
        """The rule names one action and the person at the computer. The time itself still needs a password."""
        rule = "\n".join(settings("usr/share/polkit-1/rules.d/50-beonux-clock.rules"))
        for part in ('action.id === "org.freedesktop.timedate1.set-timezone"', "subject.local", "subject.active",
                     'isInGroup("wheel")'):
            self.assertIn(part, rule)
        self.assertEqual(rule.count("org.freedesktop."), 1)


if __name__ == "__main__":
    unittest.main()
