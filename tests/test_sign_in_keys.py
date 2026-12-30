"""Signing in with a security key or a finger: it is off until a person adds one."""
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
        """A key opens the screen for its person, and is never needed. One option would open it for everybody else."""
        rules = [file for folder in ("etc/pam.d", "usr/lib/pam.d") for file in (ROOT / "mkosi.extra" / folder).glob("*")]
        self.assertTrue(rules)
        found = {}
        for file in rules:
            for line in file.read_text(encoding="utf-8").splitlines():
                if not line.startswith("#") and re.search(r"pam_(u2f|fprintd)", line):
                    found[file.name] = line.split()
        self.assertEqual(set(found), {"greetd"})
        words = found["greetd"]
        self.assertEqual(words[:3], ["auth", "sufficient", "pam_u2f.so"])
        self.assertEqual(set(words[3:]), {"authfile=/etc/beonux/security-keys", "origin=pam://beonux", "appid=pam://beonux", "cue"})

    def test_a_key_is_asked_for_after_the_sign_that_nobody_may_enter(self):
        """While the computer ends, pam_nologin refuses everyone, with a key too."""
        lines = (ROOT / "mkosi.extra/etc/pam.d/greetd").read_text(encoding="utf-8").splitlines()
        modules = [line.split()[2] for line in lines if line.startswith("auth")]
        self.assertEqual(modules, ["pam_securetty.so", "pam_nologin.so", "pam_u2f.so", "system-local-login", "pam_gnome_keyring.so"])

    def test_a_new_computer_knows_no_key(self):
        """The file is there, so that the lock screen sees the first key, and it holds nobody."""
        lines = (ROOT / "mkosi.extra/etc/beonux/security-keys").read_text(encoding="utf-8").splitlines()
        self.assertTrue(lines)
        self.assertEqual([line for line in lines if not line.startswith("#")], [])


if __name__ == "__main__":
    unittest.main()
