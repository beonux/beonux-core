"""The whole file of facts, written from a small made-up image."""

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/image-facts.py"
SPEC = importlib.util.spec_from_file_location("image_facts_file", SCRIPT)
FACTS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FACTS)

OUTLINE = '<path id="tile" d="M0 0"'
SEARCH = '''Item {
    readonly property var parts: [{
        name: I18n.tr("Notepad"),
        icon: _builtInIcon("notepad"),
        cornerIcon: "",
        comment: I18n.tr("Write a note")
    }, {
        name: I18n.tr("GPU Monitor"),
        icon: _builtInIcon("monitor"),
        cornerIcon: "",
        comment: "See what runs"
    }]
}
'''
STYLE = "    readonly property real fontSizeSmall: theme?.fontSizeSmall ?? 13\n    readonly property real spacingS: theme?.spacingS ?? 8\n"
THEME = "    property real fontSizeLarge: Math.round(fontScale * 18)\n    property real spacingM: 13\n"
PALETTE = {f"surface_{name}": "#101010" for name in ("page", "card", "raised")} | {
    "surface_glass": "rgba(16, 16, 16, 0.5)", "surface_elevated": "rgba(16, 16, 16, 1)", "text_primary": "#F0F0F0",
    "text_secondary": "#E0E0E0", "text_tertiary": "#D0D0D0", "accent": "#C0C0FF", "accent_fill": "#4040C0"}
TOKENS = {
    "typography": {"ui_size_pt": 9.75, "mono_size_pt": 9.75},
    "geometry": {"window_radius_px": 13, "dock_blur_px": 40, "dock_saturate_pct": 180},
    "sizes": {"text_px": {"label": 11}, "space_px": {"m": 13}},
    "color_policy": {"fixed_semantics": {"danger": {"dark": "#FF8D80", "light": "#961F17"}}},
    "dark": PALETTE,
    "light": PALETTE | {"surface_page": "#F2ECE3"},
}


class TestFactsFile(unittest.TestCase):
    """What a rule in Lean will read about the image."""

    def setUp(self) -> None:
        """Make the /usr of an image with three menu entries and two parts of the shell."""
        self.usr = Path(self.enterContext(tempfile.TemporaryDirectory())) / "usr"
        self.write("share/beonux/theme/tokens.json", json.dumps(TOKENS))
        self.write("share/beonux/theme/gtk-4.0/gtk.css", ".sidebar { min-width: 233px; margin: -8px; border: solid 1px; }\n")
        for name, more in (("files", "Comment=Find files\nIcon=files\n"), ("bare", ""), ("hidden", "NoDisplay=true\n")):
            self.write(f"share/applications/{name}.desktop", f"[Desktop Entry]\nName={name.title()}\n{more}")
        self.write("share/icons/beonux/scalable/apps/files.svg", f'<svg>{OUTLINE}/></svg>')
        shell = "lib/beonux-shell"
        self.write(f"{shell}/Services/AppSearchService.qml", SEARCH)
        self.write(f"{shell}/DCommon/Common/Style.qml", STYLE)
        self.write(f"{shell}/Common/Theme.qml", THEME)
        self.write(f"{shell}/DCommon/Common/Shape.js", "var corners = {\n    s: 8\n};\n")
        self.write(f"{shell}/Bar.qml", "Text {\n    font.pixelSize: 10.5\n}\n")

    def write(self, name: str, text: str) -> Path:
        """Write one file of the image."""
        path = self.usr / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def facts(self, *args: str) -> str:
        """Run the program as the image workflow does, and return the file it writes."""
        out = self.usr.parent / "facts.lean"
        subprocess.run([sys.executable, SCRIPT, self.usr, out, "run 1", *args], check=True)
        return out.read_text(encoding="utf-8")

    def listed(self, text: str, name: str) -> list[str]:
        """The entries of one Lean list."""
        body = text.partition(f"def {name} : ")[2].partition(":= [\n")[2].partition("]\n")[0]
        return [line.strip().removesuffix(",") for line in body.splitlines()]

    def test_the_approved_outline_is_known(self) -> None:
        """One changed point makes it another tile. No drawing has no tile."""
        ours = self.usr / "share/icons/beonux/scalable/apps/files.svg"
        self.assertFalse(FACTS.on_tile(ours))
        self.assertFalse(FACTS.on_tile(None))
        with mock.patch.object(FACTS, "TILE", hashlib.sha256(f"{OUTLINE}\n".encode()).hexdigest()[:10]):
            self.assertTrue(FACTS.on_tile(ours))
            self.assertEqual(FACTS.app(self.usr, "Files", "files", "Find files"), ("Files", True, True, True, True, True, True))

    def test_the_apps_are_those_a_person_sees(self) -> None:
        """Those with a menu entry and the parts of the shell, each with its drawings and its words."""
        text = self.facts()
        self.assertEqual(self.listed(text, "apps"), [
            '⟨"Bare", false, false, false, false, false⟩',
            '⟨"Files", true, true, false, false, true⟩',
            '⟨"Notepad", false, false, false, false, true⟩',
            '⟨"GPU Monitor", false, false, false, false, false⟩',
        ])
        self.assertEqual(self.listed(text, "lightOnly"), ['"Files"'])

    def test_every_size_is_there_in_tenths(self) -> None:
        """From the tokens, the shell, its files and the style of GTK apps. Blur and a line of 1 are no sizes."""
        text = self.facts()
        self.assertEqual(self.listed(text, "text"), [
            '⟨"text label", 110⟩', '⟨"ui_size_pt", 130⟩', '⟨"mono_size_pt", 130⟩', '⟨"fontSizeSmall", 130⟩',
            '⟨"Theme.fontSizeLarge", 180⟩', '⟨"Bar.qml:2", 105⟩'])
        self.assertEqual(self.listed(text, "spaces"), [
            '⟨"space m", 130⟩', '⟨"window_radius_px", 130⟩', '⟨"spacingS", 80⟩', '⟨"Theme.spacingM", 130⟩',
            '⟨"corner s", 80⟩', '⟨"apps min-width", 2330⟩', '⟨"apps margin", 80⟩'])
        self.write("share/beonux/theme/gtk-4.0/gtk.css", "")
        self.assertIn('⟨"app sizes were not found", 0⟩', self.listed(self.facts(), "spaces"))

    def test_every_colour_of_text_meets_every_ground(self) -> None:
        """Three grounds with four texts, the accent, ten pairs over the wallpaper and the filled button, twice."""
        pairs = self.listed(self.facts(), "pairs")
        self.assertEqual(len(pairs), 2 * (3 * 4 + 2 + 10 + 1))
        for expected in ('⟨"dark: danger text on page", 0xFF8D80, 0x101010, 70⟩',
                         '⟨"light: danger text on page", 0x961F17, 0xF2ECE3, 70⟩',
                         '⟨"dark: accent text on card", 0xC0C0FF, 0x101010, 70⟩',
                         '⟨"light: text_primary on the bar over white", 0xF0F0F0, 0x888888, 70⟩',
                         '⟨"light: white on the accent fill", 0xFFFFFF, 0x4040C0, 70⟩'):
            self.assertIn(expected, pairs)

    def test_what_was_not_measured_is_written_as_missing(self) -> None:
        """No rule accepts none, an empty list or a window of 0 by 0."""
        missing = str(self.usr / "nowhere")
        for args in ((), ("--screen", missing, "--pages", missing, "--window", missing)):
            text = self.facts(*args)
            self.assertIn("def screen : Option Screen := none\n", text)
            self.assertIn('def windows : List Window := [⟨"System Settings", 0, 0⟩]\n', text)
            self.assertEqual(self.listed(text, "order"), [""])

    def test_what_was_measured_is_taken_over(self) -> None:
        """The three files come from the test of the running image."""
        screen = self.write("../screen", "some ⟨(1, 2)⟩\n")
        pages, window = self.write("../pages", "wifi\nsound\n"), self.write("../window", "1165 720\n")
        text = self.facts("--screen", str(screen), "--pages", str(pages), "--window", str(window))
        self.assertTrue(text.startswith("/- Written by scripts/image-facts.py from run 1. Do not edit. -/\nimport BeonuxGate.Rules\n"))
        self.assertIn("def screen : Option Screen := some ⟨(1, 2)⟩\nend BeonuxGate.Facts\n", text)
        self.assertIn("1165, 720⟩]\n", text)
        self.assertEqual(self.listed(text, "order"), ['"wifi"', '"sound"'])


if __name__ == "__main__":
    unittest.main()
