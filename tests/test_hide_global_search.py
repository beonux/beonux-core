"""Files does not offer a search that finds nothing."""

import re
import runpy
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/hide-global-search.py"
PARTS = runpy.run_path(str(SCRIPT), run_name="parts")


def program(*without: bytes) -> bytes:
    """What the program holds, with the search inside a folder beside it."""
    whole = b"\x7fELF" + b"<a>" + PARTS["BUTTON"] + b"</a>" + PARTS["BUTTON"] + PARTS["LINE"] + b"<control>f" + PARTS["KEY"] + b"end"
    for part in without:
        whole = whole.replace(part, b"", 1)
    return whole


class HideGlobalSearchTests(unittest.TestCase):
    """The button, the line and the key go, and nothing moves."""

    def run_on(self, data: bytes) -> tuple[str, bytes]:
        """What the script says when it stops, and what the file holds after it."""
        said = ""
        with tempfile.NamedTemporaryFile() as file, unittest.mock.patch.object(sys, "argv", [str(SCRIPT), file.name]):
            Path(file.name).write_bytes(data)
            try:
                runpy.run_path(str(SCRIPT), run_name="__main__")
            except SystemExit as stop:
                said = str(stop)
            return said, Path(file.name).read_bytes()

    def test_the_search_goes_and_nothing_moves(self):
        """The file keeps its length, and the search in a folder keeps its key."""
        said, after = self.run_on(program())
        self.assertEqual((said, len(after)), ("", len(program())))
        self.assertNotIn(b"Search Everywhere", after)
        self.assertNotIn(b"<control><shift>f", after)
        self.assertIn(b"\0never\0", after)
        self.assertIn(b"<control>f", after)
        self.assertTrue(after.startswith(b"\x7fELF<a> ") and after.endswith(b"\0end"))

    def test_a_new_version_of_files_stops_the_build(self):
        """Nothing is written when one of the three is not as often there as it was."""
        for part in ("BUTTON", "LINE", "KEY"):
            data = program(PARTS[part])
            said, after = self.run_on(data)
            self.assertIn("Files has changed", said, part)
            self.assertEqual(after, data)

    def test_the_build_runs_it(self):
        """The image is made with it."""
        build = (ROOT / "mkosi.postinst").read_text(encoding="utf-8")
        self.assertRegex(build, re.escape("scripts/hide-global-search.py\" \"${ROOT}/usr/bin/nautilus\""))
