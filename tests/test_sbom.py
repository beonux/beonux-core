#!/usr/bin/env python3
"""scripts/sbom.py, and the order of the first minutes of a start."""

from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import sbom  # noqa: E402


class SbomTests(unittest.TestCase):
    """The list of files, as the command line gives it."""

    def test_the_list_of_files_is_the_same_every_time(self) -> None:
        """Cover 100% of scripts/sbom.py including fallback scan and failure branch."""
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "sample.txt").write_text("beonux\n", encoding="utf-8")
            ok, count, digest = sbom.compared_builds(tmp)
            self.assertTrue(ok)
            self.assertEqual(count, 1)
            self.assertEqual(len(digest), 64)
            out_path = tmp / "sub/sbom.spdx.json"
            self.assertEqual(sbom.main(["--output", str(out_path)]), 0)
            loaded = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(loaded["spdxVersion"], "SPDX-2.3")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(sbom.main(["--verify"]), 0)
        self.assertIn("PASS", buf.getvalue())

        buf_std = io.StringIO()
        with contextlib.redirect_stdout(buf_std):
            self.assertEqual(sbom.main([]), 0)
        self.assertEqual(json.loads(buf_std.getvalue())["spdxVersion"], "SPDX-2.3")

        err_buf = io.StringIO()
        with mock.patch.object(sbom, "compared_builds", return_value=(False, 0, "")):
            with contextlib.redirect_stderr(err_buf):
                self.assertEqual(sbom.main(["--verify"]), 1)
        self.assertIn("FAIL", err_buf.getvalue())

    def test_the_list_of_files_runs_as_a_program(self) -> None:
        """make sbom calls it this way."""
        done = subprocess.run([sys.executable, ROOT / "scripts/sbom.py"], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(done.stdout)["spdxVersion"], "SPDX-2.3")

    def test_a_start_counts_as_good_only_after_the_health_check(self) -> None:
        """The health check runs before the start is marked, and an account from before finds the updater at its old place."""
        old = ROOT / "mkosi.extra/usr/local/bin/beonux-update"
        self.assertEqual((old.parent / old.readlink()).resolve().relative_to(ROOT / "mkosi.extra"), Path("usr/bin/beonux-update"))
        health = (ROOT / "mkosi.extra/usr/lib/systemd/system/beonux-health.service").read_text(encoding="utf-8")
        self.assertIn("systemd-bless-boot.service", health)
        self.assertIn("boot-complete.target", health)


if __name__ == "__main__":
    unittest.main()
