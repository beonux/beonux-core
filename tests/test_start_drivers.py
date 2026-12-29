#!/usr/bin/env python3
"""The check that the start system can hear a keyboard."""
import re
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
CHECK = str(ROOT / "scripts/check-start-drivers.py")
NAMES = [name for names in runpy.run_path(CHECK)["NEEDED"].values() for name in names]


def packed(name, content=b""):
    """A file as a cpio archive holds it."""
    name = name.encode() + b"\0"
    numbers = [0] * 13
    numbers[6], numbers[11] = len(content), len(name)
    head = b"070701" + b"".join(b"%08X" % number for number in numbers) + name
    return b"".join(part + bytes(-len(part) % 4) for part in (head, content))


def start_with(names):
    """A start file with these drivers in it. Its list names all of them, as the kernel's own does."""
    folder = "usr/lib/modules/7/"
    everything = b"".join(f"kernel/drivers/x/{name}.ko.zst:\n".encode() for name in NAMES)
    drivers = [packed(f"{folder}kernel/drivers/x/{name}.ko.zst", b"driver") for name in names]
    return b"MZ" + packed(folder + "modules.dep", everything) + b"".join(drivers)


class TestStartDrivers(unittest.TestCase):
    """A person must be able to type the passphrase."""

    def run_on(self, content):
        """Run the check on a file with this content."""
        with tempfile.NamedTemporaryFile(suffix=".efi") as file:
            file.write(content)
            file.flush()
            with mock.patch("sys.argv", ["check", file.name]):
                runpy.run_path(CHECK, run_name="__main__")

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
