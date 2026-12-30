"""scripts/check-settings-pages.py: the pages of Settings are compared with the approved order before a build."""
import contextlib
import importlib.util
import io
import re
import runpy
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("settings_pages", ROOT / "scripts/check-settings-pages.py")
settings_pages = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(settings_pages)


def source(ids):
    """The file of beonux-settings with these pages."""
    return "".join(f'    page(\n        "{name}",\n        "A title",\n    ),\n' for name in ids)


class TestSettingsPages(unittest.TestCase):
    """What Settings has, and what the owner approved."""

    def test_the_approved_order_passes(self):
        """It asks for the commit that the image is built from."""
        asked, said = [], io.StringIO()
        with contextlib.redirect_stdout(said):
            settings_pages.main(lambda address: asked.append(address) or source(settings_pages.approved()))
        self.assertRegex(asked[0], r"^https://raw\.githubusercontent\.com/beonux/beonux-settings/\w{40}/src/")
        self.assertIn("in the approved order", said.getvalue())
        self.assertGreater(len(settings_pages.approved()), 20)

    def test_a_page_that_nobody_approved_stops_the_build(self):
        """The page for passkeys was new, and only the finished image said so."""
        ids = [name for name in settings_pages.approved() if name != "passkeys"]
        with self.assertRaisesRegex(SystemExit, "differ") as gone:
            settings_pages.main(lambda _: source(ids))
        self.assertEqual(len(re.findall("'passkeys'", str(gone.exception))), 1)

    def test_a_page_of_the_network_is_read(self):
        """As text."""
        with mock.patch("urllib.request.urlopen", return_value=io.BytesIO("é".encode())):
            self.assertEqual(settings_pages.fetch("https://example.com"), "é")

    def test_as_a_program_it_ends_without_a_fault(self):
        """The way in which the workflow starts it, without the network."""
        page = io.BytesIO(source(settings_pages.approved()).encode())
        with mock.patch("urllib.request.urlopen", return_value=page), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as gone:
                runpy.run_path(str(ROOT / "scripts/check-settings-pages.py"), run_name="__main__")
        self.assertIsNone(gone.exception.code)


if __name__ == "__main__":
    unittest.main()
