"""The service that keeps passkeys, and what stays out of shared screens and pictures."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = (ROOT / "mkosi.extra/usr/share/beonux/niri/config.kdl").read_text(encoding="utf-8")


class PasskeyTests(unittest.TestCase):
    """What the image needs for passkeys."""

    def test_the_service_is_in_the_image_and_starts(self):
        """The package, its line in the list of packages, and the preset that turns it on."""
        recipe = (ROOT / "packages/beonux-passkey/PKGBUILD").read_text(encoding="utf-8")
        for file in "beonux-passkey.service", "sysusers.d/beonux-passkey.conf", "udev/rules.d", "polkit-1/actions":
            self.assertIn(file, recipe)
        self.assertIn("    beonux-passkey\n", (ROOT / "mkosi.conf").read_text(encoding="utf-8"))
        preset = ROOT / "mkosi.extra/usr/lib/systemd/system-preset/10-beonux.preset"
        self.assertIn("enable beonux-passkey.service\n", preset.read_text(encoding="utf-8"))


class PrivateTests(unittest.TestCase):
    """The rules for windows and panels that others do not see."""

    def test_the_keyring_window_floats_and_is_on_no_picture(self):
        """It asks for a password, and its form is small."""
        rules = re.findall(r"^window-rule \{\n(.*?)^\}", RULES, re.MULTILINE | re.DOTALL)
        mine = "".join(rule for rule in rules if "^gcr-prompter$" in rule)
        self.assertIn('block-out-from "screen-capture"', mine)
        self.assertIn("open-floating true", mine)

    def test_both_players_choose_their_own_size(self):
        """In a column the small Audio Player was a wall of dots without its buttons."""
        rules = re.findall(r"^window-rule \{\n(.*?)^\}", RULES, re.MULTILINE | re.DOTALL)
        floating = "".join(rule for rule in rules if "open-floating true" in rule)
        for app in ("Video", "Music"):
            self.assertIn(rf'match app-id="^org\\.beonux\\.{app}$"', floating)

    def test_a_player_stands_in_the_row_until_something_plays(self):
        """The last rule that names a window wins, so the titles of an empty player come after the rule for the app."""
        row = [(at, rule) for at, rule in enumerate(re.findall(r"^window-rule \{\n(.*?)^\}", RULES, re.MULTILINE | re.DOTALL))
               if "open-floating" in rule]
        (floats, _), (stays, titles) = [pair for pair in row if ".Video$" in pair[1]]
        self.assertLess(floats, stays)
        self.assertIn("open-floating false", titles)
        for name in ("Video Player", "Lecteur vidéo", "Audio Player", "Lecteur audio"):
            self.assertIn(f'title="^{name}$"', titles)

    def test_the_sign_in_and_the_desktop_begin_in_one_colour(self):
        """A moment of black between both looked like a fault."""
        colour = re.search(r'^    background-color "(#\w{6})"$', RULES, re.MULTILINE)[1]
        recipe = (ROOT / "packages/dux-greeter/PKGBUILD").read_text(encoding="utf-8")
        self.assertIn(f'/    background-color "{colour}"/', recipe)

    def test_the_sign_of_a_shortcut_is_on_no_picture(self):
        """Super+Shift+3 shows a sign and takes a picture."""
        rules = re.findall(r"^layer-rule \{\n(.*?)^\}", RULES, re.MULTILINE | re.DOTALL)
        self.assertTrue([rule for rule in rules if "^dms:osd$" in rule and '"screen-capture"' in rule])


if __name__ == "__main__":
    unittest.main()
