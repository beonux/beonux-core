# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""The list of other people's packages only gets shorter."""
import contextlib
import importlib.util
import io
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("dependency_count", ROOT / "scripts/dependency_count.py")
count = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(count)


class DependencyCountTests(unittest.TestCase):
    """What the gate says about a package that comes or goes."""

    def run_with(self, now, allowed, *arguments):
        """The status, the words and the list afterwards."""
        with tempfile.TemporaryDirectory() as folder:
            baseline = Path(folder) / "baseline.txt"
            baseline.write_text("\n".join(allowed), encoding="utf-8")
            said = io.StringIO()
            with mock.patch.object(count, "BASELINE", baseline), mock.patch.object(count, "held", lambda: set(now)), \
                    contextlib.redirect_stdout(said):
                status = count.main(list(arguments))
            return status, said.getvalue(), baseline.read_text(encoding="utf-8").split()

    def test_only_packages_of_others_are_counted(self):
        """Our own have no source in the lockfile, or one of our repositories."""
        lock = '[[package]]\nname = "ours"\n[[package]]\nname = "libc"\nsource = "registry"\n' \
               '[[package]]\nname = "beonux-decisions"\nsource = "git+https://github.com/beonux/beonux-decisions?rev=1#1"\n'
        self.assertEqual(count.packages("a/Cargo.lock", lock), {"a/Cargo.lock::libc"})

    def test_a_new_package_stops_the_gate(self):
        """Even --update does not let it in."""
        for arguments in ((), ("--update",)):
            status, said, after = self.run_with({"a::b", "a::new"}, ["a::b"], *arguments)
            self.assertEqual((status, after), (1, ["a::b"]))
            self.assertIn("a::new: new", said)

    def test_a_package_that_is_gone_leaves_the_list(self):
        """The gate asks for it, and --update does it."""
        self.assertEqual(self.run_with({"a::b"}, ["a::b", "a::old"])[0], 1)
        self.assertEqual(self.run_with({"a::b"}, ["a::b", "a::old"], "--update")[::2], (0, ["a::b"]))

    def test_the_committed_list_fits_the_lockfiles(self):
        """Read from this repository."""
        self.assertEqual(count.held(), set(count.BASELINE.read_text(encoding="utf-8").split()))

    def test_the_program_ends_with_what_it_found(self):
        """As the gate runs it, on this repository."""
        said = io.StringIO()
        with mock.patch.object(sys, "argv", ["dependency_count.py"]), contextlib.redirect_stdout(said), self.assertRaises(SystemExit) as end:
            runpy.run_path(str(ROOT / "scripts/dependency_count.py"), run_name="__main__")
        self.assertEqual(end.exception.code, 0)
        self.assertIn("none new", said.getvalue())


if __name__ == "__main__":
    unittest.main()
