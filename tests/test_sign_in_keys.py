"""Signing in with a security key or a finger: the parts are there, and nothing asks for them yet."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SignInKeyTests(unittest.TestCase):
    """What P1.54 needs from the image before its first screen is written."""

    def test_every_reader_that_linux_knows_finds_its_driver(self):
        """libfprint holds the drivers; the others carry its question to the person."""
        packages = (ROOT / "mkosi.conf").read_text(encoding="utf-8")
        for name in "fprintd", "libfprint", "libgusb", "pam-u2f", "libfido2", "libcbor":
            self.assertIn(f"\n    {name}\n", packages)

    def test_a_password_alone_still_signs_a_person_in(self):
        """A key or a finger is off until a person sets it up, so no rule of ours may ask for one."""
        rules = [file for folder in ("etc/pam.d", "usr/lib/pam.d") for file in (ROOT / "mkosi.extra" / folder).glob("*")]
        self.assertTrue(rules)
        for file in rules:
            with self.subTest(file.name):
                self.assertNotRegex(file.read_text(encoding="utf-8"), re.compile(r"^[^#]*pam_(u2f|fprintd)", re.MULTILINE))


if __name__ == "__main__":
    unittest.main()
