# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""The colours of Disks and any other GTK 3 app: the same as in the rest of Beonux, and easy to read."""

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARE = ROOT / "mkosi.extra/usr/share"
THEME = SHARE / "themes/Beonux"
SHEETS = {"light": "gtk.css", "dark": "gtk-dark.css"}
# Our name in the GTK 3 sheet, and the name in the GTK 4 sheet.
SHARED = {"window": "window-bg-color", "fg": "window-fg-color", "side": "sidebar-bg-color", "raised": "popover-bg-color",
          "accent": "accent-color", "redtext": "error-color", "ok": "success-color", "warn": "warning-color"}
# Our name in the GTK 3 sheet, and the name in tokens.json.
TOKENS = {"window": "surface_page", "side": "surface_card", "raised": "surface_raised", "fg": "text_primary",
          "quiet": "text_secondary", "accent": "accent", "button": "accent_fill", "edge": "edge"}


def colours(mode):
    """The colours that a sheet defines under our names."""
    sheet = (THEME / "gtk-3.0" / SHEETS[mode]).read_text(encoding="utf-8")
    return dict(re.findall(r"@define-color bx_(\w+) (#[0-9A-F]{6});", sheet))


def gtk4_colours(mode):
    """The colours of the GTK 4 sheet, which starts with the dark ones."""
    sheet = (SHARE / "beonux/theme/gtk-4.0/gtk.css").read_text(encoding="utf-8")
    dark, light = sheet.split("@media (prefers-color-scheme: light)")[:2]
    return dict(re.findall(r"--([\w-]+): (#[0-9A-F]{6});", dark if mode == "dark" else light))


def light_of(colour):
    """The relative luminance of WCAG."""
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    parts = [p / 12.92 if p <= .04045 else ((p + .055) / 1.055) ** 2.4 for p in parts]
    return .2126 * parts[0] + .7152 * parts[1] + .0722 * parts[2]


def contrast(one, two):
    """How far two colours stand apart, from 1 to 21."""
    low, high = sorted((light_of(one), light_of(two)))
    return (high + .05) / (low + .05)


def text_pairs():
    """Every colour of text with every ground that it stands on: a name and both colours."""
    pairs = [(text, ground) for text in ("fg", "quiet") for ground in ("window", "side", "raised")]
    pairs += [("accent", "window"), ("accent", "side"), ("fg", "top"), ("on", "accent"), ("white", "chosen"),
              ("white", "button"), ("white", "red"), ("redtext", "window")]
    return [(f"{mode} {text} on {ground}", found[text], found[ground])
            for mode in SHEETS for found in [colours(mode)] for text, ground in pairs]


class Gtk3ThemeTests(unittest.TestCase):
    """What a person sees in Disks."""

    def test_every_colour_is_that_of_the_tokens(self):
        """The shell, the websites and GTK draw with one set of colours."""
        tokens = json.loads((SHARE / "beonux/theme/tokens.json").read_text(encoding="utf-8"))
        for mode in SHEETS:
            found = colours(mode)
            for ours, token in TOKENS.items():
                self.assertEqual(found[ours], tokens[mode][token], f"{mode} {ours}")

    def test_the_files_are_the_generated_ones(self):
        """Nobody changed a sheet by hand."""
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, str(ROOT / "scripts/generate-gtk3-theme.py"), folder], check=True)
            new = {p.relative_to(folder): p.read_bytes() for p in Path(folder).rglob("*") if p.is_file()}
        kept = {p.relative_to(SHARE / "themes"): p.read_bytes() for p in (SHARE / "themes").rglob("*") if p.is_file()}
        self.assertEqual(new, kept)

    def test_a_window_in_the_background_has_the_same_rules(self):
        """Adwaita has stronger rules for those, so each of ours is repeated for them. Notes stay as they are."""
        spec = importlib.util.spec_from_file_location("gtk3_theme", ROOT / "scripts/generate-gtk3-theme.py")
        theme = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(theme)
        sheet = theme.also_in_background("/* a, b { */\nlist row, menu:backdrop { color: red; }")
        self.assertEqual(sheet, "/* a, b { */\nlist row,\nmenu:backdrop,\nlist row:backdrop { color: red; }")
        self.assertEqual(theme.background_name("theme_bg_color"), "theme_unfocused_bg_color")
        self.assertEqual(theme.background_name("borders"), "unfocused_borders")

    def test_the_colours_are_those_of_the_other_apps(self):
        """GTK 3 and GTK 4 apps stand side by side."""
        for mode in SHEETS:
            ours, theirs = colours(mode), gtk4_colours(mode)
            for name, other in SHARED.items():
                self.assertEqual(ours[name], theirs[other], (mode, name))

    def test_text_is_seven_to_one(self):
        """AAA in both modes, on every ground that text stands on."""
        for name, text, ground in text_pairs():
            self.assertGreaterEqual(contrast(text, ground), 7, name)

    def test_lean_checks_the_same_colours(self):
        """The proof is about the colours in the sheets, not about older ones."""
        proof = (ROOT / "proofs/BeonuxProofs/Gtk3Colours.lean").read_text(encoding="utf-8")
        wanted = [f'("{name}", 0x{text[1:]}, 0x{ground[1:]})' for name, text, ground in text_pairs()]
        self.assertEqual(re.findall(r'\(".+?", 0x\w{6}, 0x\w{6}\)', proof), wanted)

    def test_every_colour_that_a_rule_uses_exists(self):
        """GTK drops a rule with an unknown colour without a word."""
        for sheet in SHEETS.values():
            text = (THEME / "gtk-3.0" / sheet).read_text(encoding="utf-8")
            self.assertEqual(set(re.findall(r"@(bx_\w+)", text)) - set(re.findall(r"@define-color (\w+)", text)), set())

    def test_the_chosen_tab_has_our_line_at_every_edge(self):
        """Adwaita names the edge in its rules, which are stronger than one without it: the print window had a blue line."""
        for sheet in SHEETS.values():
            text = (THEME / "gtk-3.0" / sheet).read_text(encoding="utf-8")
            for edge, line in (("top", "0 -3px"), ("bottom", "0 3px"), ("left", "-3px 0"), ("right", "3px 0")):
                self.assertRegex(text, rf"notebook > header\.{edge} > tabs > tab:checked:backdrop {{ box-shadow: inset {line} @bx_accent; }}")

    def test_the_desktop_asks_for_the_theme(self):
        """GTK takes the name from here. GTK 4 apps ask for the same one, so it needs a sheet for them too."""
        settings = (SHARE / "glib-2.0/schemas/90_beonux.gschema.override").read_text(encoding="utf-8")
        self.assertIn("\ngtk-theme='Beonux-dark'\n", settings)
        for sheet in SHEETS.values():
            self.assertTrue((THEME / "gtk-4.0" / sheet).is_file())


    def test_gtk3_controls_are_large_on_a_touch_screen(self):
        """The lines of the window that asks for a file were 23 high."""
        here = "/run/beonux/touch-gtk3.css"
        for sheet in SHEETS.values():
            text = (THEME / "gtk-3.0" / sheet).read_text(encoding="utf-8")
            self.assertLess(text.index(f'@import url("file://{here}");'), text.index("@define"), "only read at the start")
        rule = (ROOT / "mkosi.extra/usr/lib/udev/rules.d/64-beonux-touch.rules").read_text(encoding="utf-8")
        self.assertIn(f"/usr/share/themes/Beonux/gtk-3.0/touch.css {here}", rule)
        always = (ROOT / "mkosi.extra/usr/lib/tmpfiles.d/beonux-touch.conf").read_text(encoding="utf-8")
        self.assertIn(f"f {here} ", always)
        large = (THEME / "gtk-3.0/touch.css").read_text(encoding="utf-8")
        for control in ("treeview.view", "placessidebar list row", "button:backdrop", "entry", "popover modelbutton"):
            self.assertIn(control, large)

    def test_a_file_is_looked_for_at_home(self):
        """The window for files opened at "Recent", which is empty on a new computer."""
        settings = (SHARE / "glib-2.0/schemas/90_beonux.gschema.override").read_text(encoding="utf-8")
        for schema in ("org.gtk.Settings.FileChooser", "org.gtk.gtk4.Settings.FileChooser"):
            self.assertIn(f"\n[{schema}]\nstartup-mode='cwd'\n", settings)

    def test_the_dark_name_leads_to_the_dark_sheet(self):
        """The shell changes between two names, for windows that know nothing else."""
        for version in ("gtk-3.0", "gtk-4.0"):
            sheet = SHARE / "themes/Beonux-dark" / version / "gtk.css"
            goal = re.fullmatch(r'@import url\("(.+)"\);\n', sheet.read_text(encoding="utf-8"))[1]
            self.assertEqual((sheet.parent / goal).resolve(), (THEME / version / "gtk-dark.css").resolve())

    def test_no_file_of_a_person_forces_dark(self):
        """One line in their settings made the window for files dark in light mode."""
        login = (ROOT / "mkosi.extra/usr/libexec/beonux-first-login").read_text(encoding="utf-8")
        command = re.search(r"^(grep -vE '.gtk-.+?)$", login, re.M)[1].rstrip(" \\")
        command = command.replace("/usr/share/beonux", str(SHARE / "beonux"))
        kept = subprocess.run(["sh", "-c", command], capture_output=True, text=True, check=True).stdout
        self.assertNotIn("dark-theme", kept)
        self.assertIn("gtk-icon-theme-name=beonux-dark", kept)


class TerminalTests(unittest.TestCase):
    """What programs write in the terminal, in both looks."""

    def test_the_prompt_takes_the_colours_of_the_terminal(self):
        """Fixed ones of the dark look could not be read on the light ground."""
        prompt = (ROOT / "mkosi.extra/usr/share/beonux/theme/starship.toml").read_text(encoding="utf-8")
        self.assertNotRegex(prompt, "#[0-9a-fA-F]{6}")


if __name__ == "__main__":
    unittest.main()
