#!/usr/bin/env python3
"""The facts of an image must show which apps have no dark drawing of their own."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts/image-facts.py"
SPEC = importlib.util.spec_from_file_location("image_facts", SCRIPT)
FACTS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FACTS)


class TestImageFacts(unittest.TestCase):
    """An inherited drawing counts, but it is named."""

    def test_an_inherited_dark_drawing_is_named(self) -> None:
        """One app has both drawings, one only the light one, one none."""
        with tempfile.TemporaryDirectory() as folder:
            usr = Path(folder)
            for theme, icon in (("beonux", "both"), ("beonux-dark", "both"), ("beonux", "light")):
                path = usr / "share/icons" / theme / "scalable/apps" / f"{icon}.svg"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("<svg/>", encoding="utf-8")
            for icon, facts in (("both", (False, True, True)), ("light", (True, True, True)),
                                ("none", (False, False, False))):
                with self.subTest(icon=icon):
                    self.assertEqual(FACTS.app(usr, "Files", icon, "Find files")[1:4], facts)


    def test_technical_words_are_found(self) -> None:
        """The launcher offered "Manage Printing", the "CUPS Web Interface", and the gate was green."""
        self.assertFalse(FACTS.words("CUPS Web Interface"))
        self.assertTrue(FACTS.words("Find and open your files"))

    def test_the_settings_window_has_the_size_it_says(self) -> None:
        """Without an answer the size is 0 by 0, which no rule accepts."""
        self.assertEqual(FACTS.settings_window("1165 720\n"), (1165, 720))
        self.assertEqual(FACTS.settings_window(""), (0, 0))

    def test_sizes_written_by_hand_and_corners_are_read(self) -> None:
        """Both were on the screen and no rule saw them. A missing table is a fact that no rule accepts."""
        with tempfile.TemporaryDirectory() as folder:
            shell = Path(folder)
            (shell / "DCommon/Common").mkdir(parents=True)
            (shell / "Bar.qml").write_text("Text {\n    font.pixelSize: 10\n    font.pixelSize: Theme.small\n}\n", encoding="utf-8")
            shape = shell / "DCommon/Common/Shape.js"
            shape.write_text("var corners = {\n    xs: 4,\n    lIncreased: 20\n};\nvar maxFixedRadius = 32;\n", encoding="utf-8")
            self.assertEqual(FACTS.hand_sizes(shell), [("Bar.qml:2", 10.0)])
            self.assertEqual(FACTS.corners(shell), [("corner xs", 4.0), ("corner lIncreased", 20.0)])
            shape.write_text("", encoding="utf-8")
            self.assertEqual(FACTS.corners(shell), [("corners were not found", 0.0)])

    def test_text_over_the_wallpaper_is_checked_on_black_and_on_white(self) -> None:
        """A light panel let a dark wallpaper through: its hints fell to 5.6 to 1 and no rule saw it."""
        self.assertEqual(FACTS.behind("rgba(253, 251, 247, 0.84)", 0), "#D5D3CF")
        self.assertEqual(FACTS.behind("rgba(22, 23, 42, 1)", 255), "#16172A")
        colours = {f"text_{name}": "#2A2320" for name in ("primary", "secondary", "tertiary")}
        glass = {"surface_elevated": "rgba(253, 251, 247, 1)", "surface_glass": "rgba(0, 0, 0, 0.5)"}
        pairs = FACTS.glass_pairs("light", colours | glass | {"accent": "#393D8F"})
        self.assertEqual(len(pairs), 10)
        self.assertEqual([ground for name, _, ground in pairs if "bar" in name], ["#000000", "#808080"])


if __name__ == "__main__":
    unittest.main()
