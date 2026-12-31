"""Signing in with a security key or a finger: it is off until a person adds one."""
import re
import subprocess
import tempfile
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
        modules = [re.search(r"\]? +(pam_\w+\.so|system-local-login)", line)[1] for line in lines if line.startswith("auth")]
        self.assertEqual(modules, ["pam_securetty.so", "pam_nologin.so", "pam_exec.so", "pam_u2f.so", "system-local-login", "pam_gnome_keyring.so"])

    def test_a_key_that_stays_plugged_in_never_holds_the_password_back(self):
        """While pam_u2f waits, greetd reads nothing: it is left out unless the person pressed the button for the key."""
        lines = (ROOT / "mkosi.extra/etc/pam.d/greetd").read_text(encoding="utf-8").splitlines()
        rules = [line for line in lines if line.startswith("auth")]
        at = next(number for number, line in enumerate(rules) if "pam_u2f" in line)
        words = rules[at - 1].split()
        wish = words[-1]
        self.assertEqual(words[1:-1], ["[success=ignore", "default=1]", "pam_exec.so", "quiet", "/usr/bin/test", "-f"])
        patch = (ROOT / "packages/dux-greeter/security-key.patch").read_text(encoding="utf-8")
        self.assertIn(f'readonly property string path: "{wish}"', patch)
        self.assertIn('command = written ? ["touch", path] : ["rm", "-f", path];', patch)

    def test_a_password_can_be_typed_once_the_key_is_pulled_out(self):
        """The button of the key never takes the focus from the field, and half a password is not sent by itself."""
        patch = (ROOT / "packages/dux-greeter/security-key.patch").read_text(encoding="utf-8")
        button = patch.partition("id: externalAuthButton")[2].partition("onClicked")[0]
        self.assertIn("+                    focusPolicy: Qt.NoFocus\n", button)
        self.assertIn("!(root.host?.externalAuthInProgress ?? false)\n", button)
        self.assertIn("-                    GreeterState.passwordSubmitRequested = true;\n", patch)

    def test_the_keyboard_on_the_screen_leaves_the_letters_in_the_field(self):
        """Its button kept the focus, and what a person typed next was lost. The step of the recipe runs on such a button."""
        recipe = (ROOT / "packages/dux-greeter/PKGBUILD").read_text(encoding="utf-8")
        step = recipe.partition("    # The button of that keyboard gives")[2].partition("    # The keyboard for a finger")[0].partition("\n")[2]
        button = "                        else\n                            keyboardController.show();\n                    }\n"
        with tempfile.NamedTemporaryFile("w+", suffix=".qml", encoding="utf-8") as file:
            file.write(button)
            file.flush()
            subprocess.run(["bash", "-euc", f"field={file.name}\n{step}"], check=True)
            done = Path(file.name).read_text(encoding="utf-8")
        self.assertEqual(done, button.replace("show();\n", "show();\n                        inputField.forceActiveFocus();\n"))

    def test_a_new_computer_knows_no_key(self):
        """The file is there, so that the lock screen sees the first key, and it holds nobody."""
        lines = (ROOT / "mkosi.extra/etc/beonux/security-keys").read_text(encoding="utf-8").splitlines()
        self.assertTrue(lines)
        self.assertEqual([line for line in lines if not line.startswith("#")], [])


if __name__ == "__main__":
    unittest.main()
