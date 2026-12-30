"""Automated module for `tests/test_vm_selection.py`."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/select-vm-image.py"


class VmSelectionTests(unittest.TestCase):
    """Test suite `VmSelectionTests`."""
    def test_split_payloads_cannot_be_selected_as_a_disk(self):
        """Run `test_split_payloads_cannot_be_selected_as_a_disk`."""
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            stem = "beonux-v3_0.0.1-dev.17"
            config = {"name": "beonux-v3", "output_format": "disk"}
            (directory / (stem + ".manifest")).write_text(json.dumps({"config": config}))
            (directory / (stem + ".usr.raw.zst")).touch()
            cmd = [sys.executable, SCRIPT, directory, "beonux-v3"]
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            full = directory / (stem + ".raw.zst")
            full.touch()
            self.assertEqual(subprocess.check_output(cmd, text=True).strip(), str(full))

    def test_an_image_of_another_kind_is_left_alone(self):
        """A second profile and a build that is no disk lie in the same folder."""
        with tempfile.TemporaryDirectory() as tmp:
            for name, kind in (("beonux-v3", "disk"), ("beonux-zen", "disk"), ("beonux-v3", "uki")):
                stem = Path(tmp) / f"{name}-{kind}_1"
                stem.with_name(stem.name + ".manifest").write_text(json.dumps({"config": {"name": name, "output_format": kind}}))
                stem.with_name(stem.name + ".raw.zst").touch()
            found = subprocess.check_output([sys.executable, SCRIPT, tmp, "beonux-v3"], text=True)
        self.assertEqual(Path(found.strip()).name, "beonux-v3-disk_1.raw.zst")
