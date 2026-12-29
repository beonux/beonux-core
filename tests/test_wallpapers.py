"""The wallpaper generator: its colour arithmetic, the pictures it writes, and the names and sizes it asks for."""

import contextlib
import importlib.util
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/generate-wallpapers.py"
HAS_IMAGING = all(importlib.util.find_spec(name) for name in ("numpy", "PIL"))


@unittest.skipUnless(HAS_IMAGING, "NumPy and Pillow are listed in .github/requirements-checks.txt")
class TestWallpapers(unittest.TestCase):
    """The generator as a module, on small pictures."""

    @classmethod
    def setUpClass(cls):
        """Load the generator."""
        spec = importlib.util.spec_from_file_location("generate_wallpapers", SCRIPT)
        cls.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.tool)

    def asked(self, *args):
        """The pictures that the program asks for with these arguments."""
        with mock.patch.object(self.tool, "render_wallpaper") as render, mock.patch.object(sys, "argv", ["x", *args]):
            self.tool.main()
        return [call.args for call in render.call_args_list]

    def test_the_colours_follow_the_standards(self):
        """sRGB of a linear half, and the contrast of black on white, are known numbers."""
        np = self.tool.np
        encoded = self.tool.srgb_encode(np.array([-1.0, 0.0, 0.001, 0.5, 2.0]))
        for found, known in zip(encoded, (0, 0, 0.01292, 0.735357, 1), strict=True):
            self.assertAlmostEqual(float(found), known, places=5)
        white, black = (float(self.tool.relative_luminance(np.full((1, 1, 3), value))[0, 0]) for value in (1.0, 0.0))
        self.assertAlmostEqual(self.tool.contrast_ratio(black, white), 21.0)

    def test_a_picture_is_written_the_same_each_time(self):
        """It has the size asked for, the dark one is darker, and what is printed is what was drawn."""
        from PIL import Image

        with tempfile.TemporaryDirectory() as folder:
            means = {}
            for mode in ("dark", "light"):
                said = io.StringIO()
                paths = [Path(folder) / name / f"{mode}.png" for name in ("one", "two")]
                with contextlib.redirect_stdout(said):
                    for path in paths:
                        self.tool.render_wallpaper(64, 36, mode, str(path))
                self.assertEqual(paths[0].read_bytes(), paths[1].read_bytes())
                with Image.open(paths[0]) as picture:
                    self.assertEqual((picture.size, picture.mode), ((64, 36), "RGB"))
                self.assertIn(f"[{mode.upper()}] {mode}.png (64x36)", said.getvalue())
                means[mode] = float(re.search(r"mean_L=([\d.]+)", said.getvalue())[1])
        self.assertLess(means["dark"], 0.1)
        self.assertGreater(means["light"], 0.4)

    def test_without_a_size_the_pair_is_4k(self):
        """In the folder of the image, or the one that is given."""
        ours = "mkosi.extra/usr/share/beonux/wallpapers"
        self.assertEqual(self.asked(), [(3840, 2160, mode, f"{ours}/beonux-{mode}.png") for mode in ("dark", "light")])
        self.assertEqual(self.asked("out", "640", "360"),
                         [(640, 360, mode, f"out/beonux-{mode}.png") for mode in ("dark", "light")])

    def test_all_displays_get_a_pair_each(self):
        """The name says for which shape of screen it is, and the size has that shape."""
        found = self.asked("out", "--all-displays")
        self.assertEqual(len(found), 8)
        for width, height, mode, path in found:
            across, down = map(int, re.fullmatch(rf"out/beonux-{mode}-\w+-(\d+)x(\d+)\.png", path).groups())
            self.assertAlmostEqual(width / height, across / down, delta=0.06, msg=path)


class TestPhotos(unittest.TestCase):
    """The four pictures from beonux-wallpapers."""

    def test_the_package_is_in_the_image_and_pinned(self):
        """One full commit names the pictures, and the package checks every file."""
        self.assertIn("\n    beonux-wallpapers\n", (ROOT / "mkosi.conf").read_text(encoding="utf-8"))
        recipe = (ROOT / "packages/beonux-wallpapers/PKGBUILD").read_text(encoding="utf-8")
        self.assertRegex(recipe, r"(?m)^_wallpapers=[0-9a-f]{40}$")
        self.assertNotIn("0" * 40, recipe)
        self.assertIn("sha256sum --quiet -c SHA256SUMS", recipe)


if __name__ == "__main__":
    unittest.main()
