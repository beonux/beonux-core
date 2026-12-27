"""An app without a Beonux icon ships its own logo, unchanged, on the Beonux tile."""

import base64
import importlib.util
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/plate-icons.py"
SPEC = importlib.util.spec_from_file_location("plate_icons", SCRIPT)
plate_icons = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(plate_icons)

TILE = (
    '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">'
    '<defs><path id="tile" d="M0 0"/><linearGradient id="bg"/></defs></svg>\n'
)
LOGO = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="10 20 200 100"><defs><linearGradient id="bg"/></defs>'
    '<path fill="url(#bg)" d="M1 2L3 4"/></svg>'
)
PIXEL = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


class PlateIcons(unittest.TestCase):
    """The plating script on a small made-up image."""

    def setUp(self):
        """Make an image that holds only the bare tile."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.share = self.root / "usr/share"
        for theme in plate_icons.THEMES:
            self.write(f"icons/{theme}/scalable/apps/beonux-plate.svg", TILE.encode())

    def write(self, path, data):
        """Write one file below usr/share."""
        file = self.share / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)
        return file

    def app(self, name, extra=""):
        """Add an app that the launcher shows."""
        self.write(f"applications/{name}.desktop", f"[Desktop Entry]\nName={name}\nIcon={name}\n{extra}".encode())

    def plated(self, name, theme="beonux"):
        """Where the plated icon belongs."""
        return self.share / f"icons/{theme}/scalable/apps/{name}.svg"

    def test_an_svg_logo_is_centred_in_the_golden_box(self):
        """Its longer side is 0.618 of the tile and its middle is the tile's."""
        self.app("shop")
        self.write("icons/hicolor/scalable/apps/shop.svg", LOGO.encode())
        plate_icons.main(self.root)
        for theme in plate_icons.THEMES:
            text = self.plated("shop", theme).read_text()
            ET.fromstring(text)
            x, y, scale = map(float, re.search(r"translate\((\S+) (\S+)\) scale\((\S+)\)", text).groups())
            self.assertAlmostEqual(200 * scale / plate_icons.TILE, 0.618034, places=4)
            self.assertAlmostEqual(x + 110 * scale, 64, places=2)
            self.assertAlmostEqual(y + 70 * scale, 64, places=2)

    def test_the_logo_keeps_its_drawing_and_its_own_ids(self):
        """The logo is unchanged and cannot take the tile's colours."""
        self.app("shop")
        self.write("icons/hicolor/scalable/apps/shop.svg", LOGO.encode())
        plate_icons.main(self.root)
        text = self.plated("shop").read_text()
        self.assertIn('d="M1 2L3 4"', text)
        self.assertIn('fill="url(#logo-bg)"', text)
        self.assertEqual(text.count('id="bg"'), 1)
        self.assertEqual(text.count('id="logo-bg"'), 1)

    def test_a_png_logo_is_copied_whole(self):
        """The picture goes in byte for byte."""
        self.app("editor")
        self.write("icons/hicolor/128x128/apps/editor.png", PIXEL)
        plate_icons.main(self.root)
        self.assertIn(base64.b64encode(PIXEL).decode(), self.plated("editor").read_text())

    def test_our_own_drawings_are_left_alone(self):
        """An app with a Beonux icon keeps it."""
        self.app("kitty")
        ours = self.write("icons/beonux/scalable/apps/kitty.svg", b"ours")
        plate_icons.main(self.root)
        self.assertEqual(ours.read_bytes(), b"ours")

    def test_hidden_apps_need_no_icon(self):
        """The launcher does not show them."""
        self.app("tool", "NoDisplay=true\n")
        plate_icons.main(self.root)
        self.assertFalse(self.plated("tool").exists())

    def test_a_missing_logo_stops_the_build(self):
        """No app ships without an icon."""
        self.app("ghost")
        with self.assertRaisesRegex(SystemExit, "ghost"):
            plate_icons.main(self.root)


if __name__ == "__main__":
    unittest.main()
