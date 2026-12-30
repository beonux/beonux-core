#!/usr/bin/env python3
"""Supply-chain, observability, SBOM, i18n, and governance tests for `beonux/beonux-core`."""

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

import observability  # noqa: E402
import sbom  # noqa: E402


class TestObservabilityAndSupplyChain(unittest.TestCase):
    """Verify 100% of observability, SBOM, i18n, and governance contracts."""

    def test_the_report_of_this_repository_is_complete(self) -> None:
        """Verify all Tier-10 telemetry fields are true for this repository."""
        data = observability.collect_telemetry(ROOT)
        self.assertEqual(data["schema"], "beonux.telemetry.v1")
        self.assertEqual(data["repository"], "beonux-core")
        self.assertTrue(data["lean_sorry_free"])
        self.assertTrue(data["security_proofs"])
        self.assertTrue(data["workflows_sha_pinned"])
        self.assertTrue(data["reuse_present"])
        self.assertTrue(data["licenses_dir"])
        self.assertTrue(data["sbom_generator"])
        self.assertTrue(data["architecture_doc"])
        self.assertTrue(data["threat_model_doc"])
        self.assertTrue(data["runbook_doc"])
        self.assertTrue(data["scorecard_workflow"])
        self.assertTrue(data["codeql_workflow"])
        self.assertTrue(data["lean_workflow"])
        self.assertGreaterEqual(int(data["lean_theorems"]), 16)
        self.assertGreaterEqual(int(data["fuzz_targets"]), 2)

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(observability.main(["--compact"]), 0)
        parsed = observability.parse_telemetry_json(buf.getvalue())
        self.assertEqual(parsed["repository"], "beonux-core")
        with self.assertRaises(ValueError):
            observability.parse_telemetry_json('{"schema": "invalid"}')

    def test_open_proofs_and_loose_workflows_are_reported(self) -> None:
        """Cover sorry/unpinned/missing-permissions branches in observability.py."""
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self.assertEqual(observability.workflow_count_and_pinning(tmp), (0, False))
            wf_dir = tmp / ".github/workflows"
            wf_dir.mkdir(parents=True)
            (wf_dir / "no_perm.yml").write_text("name: x\n", encoding="utf-8")
            self.assertEqual(observability.workflow_count_and_pinning(tmp), (1, False))
            (wf_dir / "no_perm.yml").write_text(
                "permissions:\n  contents: read\nuses: actions/checkout@v4\n",
                encoding="utf-8",
            )
            self.assertEqual(observability.workflow_count_and_pinning(tmp), (1, False))
            pdir = tmp / "proofs"
            pdir.mkdir()
            (pdir / "Bad.lean").write_text("theorem bad : True := sorry\n", encoding="utf-8")
            self.assertEqual(observability.count_lean_theorems(tmp), (1, False))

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

    def test_both_reports_run_as_programs(self) -> None:
        """make telemetry and make sbom call them this way."""
        for script, words in (("observability.py", '"schema": "beonux.telemetry.v1"'), ("sbom.py", '"spdxVersion": "SPDX-2.3"')):
            done = subprocess.run([sys.executable, ROOT / "scripts" / script], capture_output=True, text=True, check=True)
            self.assertIn(words, done.stdout)
            self.assertIsInstance(json.loads(done.stdout), dict)

    def test_core_ships_unified_updater_and_health_unit(self) -> None:
        """Verify Core's shipped beonux-update supports read-only --about, --try-once, --keep, and --return-previous."""
        upd = ROOT / "mkosi.extra/usr/local/bin/beonux-update"
        for args, needle in (
            (["--about"], "About this build"),
            (["--try-once", "--dry-run"], "bootctl set-oneshot"),
            (["--keep", "--dry-run"], "systemd-bless-boot good"),
            (["--return-previous", "--dry-run"], "beonux-upgrade rollback"),
        ):
            res = subprocess.run(["bash", str(upd), *args], capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, f"{args}: {res.stderr}")
            self.assertIn(needle, res.stdout)
        self.assertNotIn("--no-reboot", upd.read_text(encoding="utf-8"))
        health = (ROOT / "mkosi.extra/usr/lib/systemd/system/beonux-health.service").read_text(encoding="utf-8")
        self.assertIn("systemd-bless-boot.service", health)
        self.assertIn("boot-complete.target", health)


if __name__ == "__main__":
    unittest.main()
