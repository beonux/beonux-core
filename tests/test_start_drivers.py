#!/usr/bin/env python3
"""The check that the start system can hear a keyboard."""
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("start_drivers", ROOT / "scripts/check-start-drivers.py")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
NAMES = [name for names in CHECK.NEEDED.values() for name in names]


def start_with(names):
    """A start file with these drivers in it."""
    return b"MZ" + b"".join(f"usr/lib/modules/7/kernel/drivers/x/{name}.ko.zst\0".encode() for name in names)


class TestStartDrivers(unittest.TestCase):
    """A person must be able to type the passphrase."""

    def run_on(self, content):
        """Run the check on a file with this content."""
        with tempfile.NamedTemporaryFile(suffix=".efi") as file:
            file.write(content)
            file.flush()
            with mock.patch("sys.argv", ["check", file.name]):
                CHECK.main()

    def test_a_whole_start_system_passes(self):
        """Every driver is there."""
        self.run_on(start_with(NAMES))

    def test_each_gap_is_named(self):
        """A driver whose name only looks alike does not count."""
        with self.assertRaises(SystemExit) as gone:
            self.run_on(start_with([name for name in NAMES if name != "hid-apple"] + ["hid-appleir"]))
        self.assertEqual(str(gone.exception).splitlines()[1:], ["keyboards that Apple makes: hid-apple"])

    def test_the_image_asks_for_each_of_them(self):
        """mkosi reads each line as an expression and searches the paths of the modules with it."""
        block = re.search(r"(?m)^KernelModulesInitrdInclude=\n((?: +\S+\n)+)", (ROOT / "mkosi.conf").read_text())
        wanted = re.compile("|".join(line for line in block[1].split() if line != "default"))
        folder = {"hid-": "drivers/hid/", "i2c-hid": "drivers/hid/i2c-hid/"}
        for name in NAMES:
            path = next((where for start, where in folder.items() if name.startswith(start)), "drivers/x/") + name
            with self.subTest(driver=name):
                self.assertRegex(path, wanted)

    def test_the_workflow_runs_it(self):
        """On every image that it builds."""
        self.assertIn("check-start-drivers.py", (ROOT / ".github/workflows/build-release.yml").read_text())


if __name__ == "__main__":
    unittest.main()
