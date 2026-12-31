"""The manual pages that are written by hand say what the program itself says, in both directions."""
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL, SEARCH = ROOT / "man/beonux-install.8", ROOT / "mkosi.extra/usr/share/man/man1/beonux-search.1"
OPTION = re.compile(r"(?<![\w-])--?[a-z][\w-]*")


def shown(page):
    """The options that a person sees in a page: written dashes are dashes, and notes are not shown."""
    lines = page.read_text(encoding="utf-8").replace("\\-", "-").splitlines()
    return set(OPTION.findall("\n".join(line for line in lines if not line.startswith('.\\"'))))


class ManualPageTests(unittest.TestCase):
    """beonux-ctl has a page made from its help, and needs none of this."""

    def test_the_page_of_the_installer_has_the_options_of_its_help(self):
        """The help is a text in the source."""
        source = (ROOT / "cli/beonux-install/src/options.rs").read_text(encoding="utf-8")
        said = re.search(r'pub const USAGE: &str = "\\\n(.*?)";', source, re.S)[1]
        self.assertEqual(shown(INSTALL), set(OPTION.findall(said)))

    def test_the_page_of_the_search_has_the_options_of_its_help(self):
        """The program is asked itself."""
        call = [sys.executable, ROOT / "mkosi.extra/usr/bin/beonux-search", "--help"]
        said = subprocess.run(call, capture_output=True, text=True, check=True).stdout
        self.assertEqual(shown(SEARCH), set(OPTION.findall(said)))

    @unittest.skipUnless(shutil.which("groff"), "groff lays a page out")
    def test_groff_lays_out_each_manual_page_without_a_complaint(self):
        """A wrong macro would swallow a line."""
        for page in (INSTALL, SEARCH):
            with self.subTest(page.name):
                done = subprocess.run(["groff", "-man", "-Tutf8", "-ww", "-z", page], capture_output=True, text=True, check=True)
                self.assertEqual(done.stderr, "")


if __name__ == "__main__":
    unittest.main()
