"""The measuring script finds the bar, the window and the dock in a drawn desktop."""

import importlib.util
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/measure-desktop.py"
SPEC = importlib.util.spec_from_file_location("measure_desktop", SCRIPT)
measure_desktop = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(measure_desktop)

SCREEN = (320, 240)
BAR, WINDOW, DOCK = (5, 5, 310, 21), (13, 39, 190, 125), (110, 185, 100, 55)


def draw(path, boxes):
    """Write a dark picture with plain boxes of the given colours."""
    width, height = SCREEN
    rows = [bytearray(b"\x0d\x0d\x18" * width) for _ in range(height)]
    for (left, top, across, down), colour in boxes:
        for y in range(max(top, 0), min(top + down, height)):
            rows[y][left * 3:(left + across) * 3] = bytes(colour) * across

    def chunk(kind, data):
        """One part of a PNG file."""
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    head = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    packed = zlib.compress(b"".join(b"\0" + bytes(row) for row in rows))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", packed) + chunk(b"IEND", b""))


class MeasureDesktop(unittest.TestCase):
    """The script on a small desktop whose places are known."""

    def setUp(self):
        """Draw the desktop without and with its window."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        x, y, width, height = WINDOW
        desktop = [(BAR, (60, 60, 90)), (DOCK, (60, 60, 90))]
        outline = ((x - 1, y - 1, width + 2, height + 2), (200, 200, 255))
        draw(self.folder / "desktop.png", desktop)
        draw(self.folder / "window.png", [*desktop, outline, (WINDOW, (22, 23, 42))])

    def measure(self, width, height):
        """Run the script for a window of this size."""
        pictures = [str(self.folder / name) for name in ("desktop.png", "window.png")]
        return subprocess.run([sys.executable, SCRIPT, *pictures, str(width), str(height)],
                              capture_output=True, text=True, check=False)

    def test_every_place_is_found(self):
        """The bar, the window and the dock are where they were drawn."""
        found = self.measure(WINDOW[2], WINDOW[3])
        boxes = ", ".join(f"⟨{', '.join(map(str, box))}⟩" for box in (BAR, WINDOW, DOCK))
        self.assertEqual(found.stdout.strip(), f"some ⟨(320, 240), {boxes}⟩", found.stderr)

    def test_a_bar_that_is_not_centred_is_measured_as_drawn(self):
        """Its right side was once taken from its left side, so it always looked centred."""
        for name in ("desktop.png", "window.png"):
            x, y, width, height = WINDOW
            more = [((x - 1, y - 1, width + 2, height + 2), (200, 200, 255)), (WINDOW, (22, 23, 42))]
            draw(self.folder / name, [((5, 5, 305, 21), (60, 60, 90)), (DOCK, (60, 60, 90)), *(more if name[0] == "w" else [])])
        self.assertIn("⟨5, 5, 305, 21⟩", self.measure(WINDOW[2], WINDOW[3]).stdout)

    def test_the_bar_ends_outside_its_outline(self):
        """On a wallpaper almost as light as the outline, the inner side of the outline is the stronger edge."""
        x, y, width, height = BAR
        light, line = ((SCREEN[0] - 40, 0, 40, 60), (56, 53, 88)), (67, 65, 86)
        inner = ((x + 1, y + 1, width - 2, height - 2), (33, 31, 53))
        draw(self.folder / "desktop.png", [light, (BAR, line), inner, (DOCK, (60, 60, 90))])
        self.assertEqual(measure_desktop.bar(measure_desktop.Picture(self.folder / "desktop.png")), BAR)

    def test_a_wrong_window_size_is_refused(self):
        """niri and the picture must agree."""
        self.assertNotEqual(self.measure(WINDOW[2] - 9, WINDOW[3]).returncode, 0)

    def test_every_png_filter_is_undone(self):
        """A row comes back whole from each of the five filters."""
        above, row = bytes([9, 200, 31, 4, 90, 255]), bytes([12, 7, 250, 100, 3, 77])
        for kind in range(5):
            line = bytearray(row)
            for i in range(6):
                left, corner = (row[i - 3], above[i - 3]) if i >= 3 else (0, 0)
                guess = (0, left, above[i], (left + above[i]) // 2, measure_desktop.paeth(left, above[i], corner))[kind]
                line[i] = (row[i] - guess) & 255
            self.assertEqual(bytes(measure_desktop.unfilter(kind, line, above, 3)), row, kind)

    def refused(self, desktop, words):
        """The script stops on this desktop, says why and prints no measurement."""
        draw(self.folder / "desktop.png", desktop)
        found = self.measure(WINDOW[2], WINDOW[3])
        self.assertEqual((found.returncode, found.stdout), (1, ""))
        self.assertIn(words, found.stderr)

    def test_a_desktop_without_its_parts_is_refused(self):
        """No measurement is better than a guess."""
        self.refused([(DOCK, (60, 60, 90))], "The bar was not found.")
        # A bar whose left end slants has no side that three rows agree on.
        slanted = [((5 + row, 5 + row, 310 - row, 1), (60, 60, 90)) for row in range(21)]
        self.refused([*slanted, (DOCK, (60, 60, 90))], "The sides of the bar were not found.")
        self.refused([(BAR, (60, 60, 90))], "The dock was not found.")

    def test_a_picture_of_another_kind_is_refused(self):
        """One with 16 bits for each colour would be read wrongly."""
        path = self.folder / "desktop.png"
        data = bytearray(path.read_bytes())
        data[24] = 16
        path.write_bytes(data)
        with self.assertRaises(SystemExit) as end:
            measure_desktop.Picture(path)
        self.assertEqual(end.exception.code, f"{path} is not a plain colour PNG file.")


if __name__ == "__main__":
    unittest.main()
