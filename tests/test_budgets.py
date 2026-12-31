"""An image that grows past its limits stops the build, and so does a measurement that is missing."""
import importlib.util
import io
import json
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_budgets", ROOT / "scripts/check-budgets.py")
budgets = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(budgets)

MEMORY = """Memory with an idle desktop: Mem:            3894         746        2196          72        1256        3147
   264.2 MB  dms ×2: 236.8, 27.4
   106.6 MB  kernel:Slab
    42.6 MB  makiniri
     1.6 MB  (sd-pam)
"""
STARTS = """seconds\tstart 1\tmedian
systemd: kernel\t1.29\t1.35
systemd: initrd\t1.28\t1.27
systemd: userspace\t5.21\t3.50
from the password to the desktop\t3.59\t2.58
Launcher, first: from Return to the window\t0.33\t0.30
"""


class BudgetTests(unittest.TestCase):
    """The limits of budgets.toml."""

    def setUp(self):
        """A folder like the one of a build or a test."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def check(self, kind, *extra):
        """Run the command. What it printed, and why it stopped."""
        said, end = io.StringIO(), None
        with patch("sys.argv", ["check-budgets.py", kind, str(self.folder), *extra]), redirect_stdout(said):
            try:
                budgets.main()
            except SystemExit as stop:
                end = stop.code
        return said.getvalue(), end

    def build(self, download=1_000_000, packages=2):
        """What mkosi leaves in its folder, with sizes that take no room."""
        for name, size in (("beonux-v3_1.raw.zst", download), ("beonux-v3_1.usr.ab.raw.zst", 5), ("beonux-v3_1.efi", 2**20)):
            with (self.folder / name).open("wb") as file:
                file.truncate(size)
        rows = [{"name": f"package-{number}"} for number in range(packages)]
        (self.folder / "beonux-v3_1.manifest").write_text(json.dumps({"packages": rows}), encoding="utf-8")

    def test_an_image_within_its_limits_passes(self):
        """The parts for updates are not a second download."""
        self.build()
        said, end = self.check("image")
        self.assertIsNone(end)
        self.assertRegex(said, r"1\.00 of 1750 +download_mb\n +1\.00 of \d+ +start_file_mib\n +2\.00 of \d+ +packages")

    def test_a_download_above_its_limit_stops_the_build(self):
        """The message names what grew."""
        self.build(download=1_750_000_001)
        self.assertEqual(self.check("image")[1], "FAIL: above the limit in budgets.toml: download_mb")

    def test_a_test_build_may_be_packed_less_tightly(self):
        """It is packed quickly, so it has a limit of its own. The one for people stays."""
        self.build(download=1_780_000_000)
        self.assertIsNone(self.check("quick")[1])
        self.assertIsNotNone(self.check("image")[1])

    def test_what_people_download_is_packed_as_tightly_as_it_can(self):
        """Only a build without a version, or the one to update to, is packed quickly."""
        text = (ROOT / ".github/workflows/build-release.yml").read_text(encoding="utf-8")
        self.assertIn("PACKED: ${{ inputs.version && matrix.build != 'next' && 'image' || 'quick' }}", text)
        self.assertIn('[[ $PACKED == image ]] || compression=(--compress-level=3)', text)
        self.assertIn("CompressLevel=19", (ROOT / "mkosi.conf").read_text(encoding="utf-8"))

    def test_two_images_in_one_folder_are_refused(self):
        """Nobody would know which one was measured."""
        self.build()
        (self.folder / "beonux-v4_1.efi").touch()
        with self.assertRaisesRegex(ValueError, "found 2"):
            self.check("image")

    def test_a_desktop_that_takes_more_memory_stops_the_build(self):
        """The kernel's own rows are no programs."""
        (self.folder / "memory").write_text(MEMORY, encoding="utf-8")
        said, end = self.check("desktop")
        self.assertIsNone(end)
        self.assertRegex(said, r"4\.00 of \d+ +programs")
        (self.folder / "memory").write_text(MEMORY.replace("42.6", "50.1"), encoding="utf-8")
        self.assertEqual(self.check("desktop")[1], "FAIL: above the limit in budgets.toml: window_manager_mb")

    def test_a_slower_middle_start_stops_the_build(self):
        """One slow start among five does not."""
        (self.folder / "starts.tsv").write_text(STARTS, encoding="utf-8")
        self.assertIsNone(self.check("starts")[1])
        (self.folder / "starts.tsv").write_text(STARTS.replace("0.30", "0.51"), encoding="utf-8")
        self.assertEqual(self.check("starts")[1], "FAIL: above the limit in budgets.toml: launcher")

    def test_a_limit_without_a_measurement_is_a_fault(self):
        """It would look held, and hold nothing."""
        (self.folder / "memory").write_text(MEMORY, encoding="utf-8")
        with redirect_stdout(io.StringIO()), self.assertRaisesRegex(ValueError, "different things.*sockets"):
            budgets.over("desktop", self.folder, {"memory_mb": 1, "shell_mb": 1, "window_manager_mb": 1, "programs": 1, "sockets": 0})

    def test_the_budget_check_explains_itself_when_called_wrongly(self):
        """No folder, or a word that it does not know."""
        self.assertEqual(self.check("desk")[1], budgets.__doc__)

    def test_the_budget_check_runs_as_a_program(self):
        """This is how the build starts it."""
        with patch("sys.argv", ["check-budgets.py"]), self.assertRaisesRegex(SystemExit, "usage"):
            runpy.run_path(str(ROOT / "scripts/check-budgets.py"), run_name="__main__")

    def test_the_build_runs_all_three_budget_checks(self):
        """A check that no workflow calls stops nothing."""
        workflow = (ROOT / ".github/workflows/build-release.yml").read_text(encoding="utf-8")
        for kind in budgets.READ:
            with self.subTest(kind):
                # The build chooses between its two by whether people download the result.
                name = '"$PACKED"' if kind in ("image", "quick") else kind
                self.assertEqual(workflow.count(f"check-budgets.py {name} "), 1)


if __name__ == "__main__":
    unittest.main()
