#!/usr/bin/env python3
"""The first account (P0.13): made once, whole, and with a password that has already expired.

The script runs against stubs placed first on PATH, so it never touches this computer's accounts.
"""

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "mkosi.extra/usr/libexec/beonux-create-account"
SYSTEM = "root:x:0:0::/root:/bin/bash\nnobody:x:65534:65534::/:/usr/bin/nologin\n"
STUBS = {
    "getent": 'if [ -n "${2:-}" ]; then grep "^$2:" "$STUBS/passwd"; else cat "$STUBS/passwd"; fi',
    "useradd": 'echo "useradd $*" >> "$STUBS/log"; echo "${@: -1}:x:1000:1000::/home/x:/usr/bin/zsh" >> "$STUBS/passwd"',
    "chpasswd": '[ -z "${POWER_CUT:-}" ] || exit 1; echo "chpasswd $(cat)" >> "$STUBS/log"',
    "bin/passwd": '[ "$1" = -S ] && [ -e "$STUBS/day" ] && echo "$2 P $(cat "$STUBS/day") 0 99999 7 -1"',
    "chage": 'echo "chage $*" >> "$STUBS/log"',
    # What a power cut would find on the disk: whether the mark is still there.
    "sync": '[ ! -e "$BEONUX_STATE_DIR/beonux/account-pending" ]; echo $? > "$STUBS/on-disk"',
}
MADE = [
    "useradd --create-home --comment Beonux --groups wheel,video --shell /usr/bin/zsh beonux",
    "chpasswd beonux:beonux",
    "chage --lastday 0 beonux",
]


class TestCreateAccount(unittest.TestCase):
    """Run `beonux-create-account` on pretend computers."""

    def setUp(self):
        """Make a computer without a person's account."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        # The list of accounts is called passwd as well, so the program has a folder of its own.
        (self.dir / "bin").mkdir()
        for name, body in STUBS.items():
            (self.dir / name).write_text(f"#!/usr/bin/env bash\n{body}\n", encoding="utf-8")
            (self.dir / name).chmod(0o755)
        (self.dir / "passwd").write_text(SYSTEM, encoding="utf-8")

    def start(self, **extra):
        """Run the script as a start of the computer would, without a keyboard."""
        env = {**os.environ, "PATH": f"{self.dir}{os.pathsep}{os.environ['PATH']}", "STUBS": str(self.dir),
               "BEONUX_STATE_DIR": str(self.dir / "state"), **extra}
        return subprocess.run(["bash", str(SCRIPT)], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              env=env, timeout=30, check=False)

    def log(self):
        """Return what was done to the accounts."""
        path = self.dir / "log"
        return path.read_text(encoding="utf-8").splitlines() if path.exists() else []

    def test_makes_the_account_without_asking(self):
        """The first start makes beonux an administrator, and its password expires last of all."""
        result = self.start()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))
        self.assertEqual(self.log(), MADE)

    def test_the_account_has_no_picture(self):
        """The screens then draw our bare symbol. A picture would be cut into a circle."""
        self.start()
        self.assertFalse((self.dir / "state/AccountsService").exists())

    def test_leaves_a_computer_with_an_account_alone(self):
        """A second start, or a person's own account, changes nothing."""
        self.start()
        self.start()
        self.assertEqual(self.log(), MADE)

    def test_never_resets_another_account(self):
        """A person who removed beonux and uses their own account does not get it back."""
        (self.dir / "passwd").write_text(SYSTEM + "ana:x:1000:1000::/home/ana:/usr/bin/zsh\n", encoding="utf-8")
        self.assertEqual(self.start().returncode, 0)
        self.assertEqual(self.log(), [])

    def test_a_power_cut_after_the_account_is_made_never_resets_it(self):
        """The mark is gone from the disk too. Otherwise the next start gives the public password back."""
        self.start()
        self.assertEqual((self.dir / "on-disk").read_text(encoding="utf-8"), "0\n")

    def test_a_power_cut_is_repaired_at_the_next_start(self):
        """Half an account would lock everyone out, so the next start finishes it."""
        self.assertNotEqual(self.start(POWER_CUT="1").returncode, 0)
        self.assertEqual(self.log(), MADE[:1])
        self.assertEqual(self.start().returncode, 0)
        self.assertEqual(self.log(), MADE)

    def first_password_is_named(self, day):
        """Say whether the login screen still names the password when it was last changed on this day."""
        self.start()
        if day:
            (self.dir / "day").write_text(day, encoding="utf-8")
        script = SCRIPT.with_name("beonux-first-password")
        env = {**os.environ, "PATH": f"{self.dir / 'bin'}{os.pathsep}{os.environ['PATH']}", "STUBS": str(self.dir),
               "BEONUX_STATE_DIR": str(self.dir / "state")}
        subprocess.run(["bash", str(script)], env=env, timeout=30, check=True)
        return (self.dir / "state/beonux/first-password").exists()

    def test_the_first_password_is_named_while_it_counts(self):
        """A stranger reads it under the field. Nobody has changed it yet."""
        self.assertTrue(self.first_password_is_named("1970-01-01"))

    def test_the_first_password_is_not_named_after_the_change(self):
        """The screen of an installed computer then tells nothing about the account."""
        self.assertFalse(self.first_password_is_named("2027-01-01"))

    def test_the_first_password_is_not_named_without_its_account(self):
        """A person who removed beonux sees no hint for it."""
        self.assertFalse(self.first_password_is_named(""))

    def test_a_later_start_never_names_the_first_password_again(self):
        """The mark is made with the account only, so an account that is made to expire later brings no hint back."""
        self.first_password_is_named("2027-01-01")
        self.start()
        self.assertFalse((self.dir / "state/beonux/first-password").exists())

    def test_the_login_screen_looks_for_the_mark_that_the_image_makes(self):
        """Both sides name one path, and a change of the list of passwords sets off the look at it."""
        mark = "/var/lib/beonux/first-password"
        patch = (ROOT / "packages/dux-greeter/first-password.patch").read_text(encoding="utf-8")
        self.assertIn(f'path: "{mark}"', patch)
        units = ROOT / "mkosi.extra/usr/lib/systemd/system"
        watch = (units / "beonux-first-password.path").read_text(encoding="utf-8")
        self.assertIn("PathChanged=/etc/shadow\n", watch)
        for unit in watch, (units / "beonux-first-password.service").read_text(encoding="utf-8"):
            self.assertIn(f"ConditionPathExists={mark}\n", unit)

    def test_no_watch_waits_for_a_service(self):
        """A watch comes before every service unless it says otherwise. The account waited for it, and was left out of some starts."""
        for kind in ("path", "timer", "socket"):
            for file in (ROOT / "mkosi.extra/usr/lib/systemd/system").glob(f"*.{kind}"):
                text = file.read_text(encoding="utf-8")
                if re.search(r"^After=.*\.service", text, re.MULTILINE):
                    self.assertIn("\nDefaultDependencies=no\n", text, file.name)


if __name__ == "__main__":
    unittest.main()
