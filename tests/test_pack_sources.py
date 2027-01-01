"""The source of a release is packed into files that GitHub takes."""

import contextlib
import importlib.util
import io
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SPEC = importlib.util.spec_from_file_location("pack_sources", Path(__file__).resolve().parents[1] / "scripts/pack-sources.py")
pack = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pack)


class PackTests(unittest.TestCase):
    """Three packages, a recipe with a repository beside it, and a small limit."""

    def setUp(self):
        """What the collector leaves."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name, size in (("README.txt", 10), ("sources.tsv", 10), ("recipes/a-1/PKGBUILD", 10), ("recipes/a-1/.git/config", 10),
                           ("files/a-1/a.tar.gz", 9000), ("files/b-1/b.tar.gz", 12000), ("files/c-1/c.tar.gz", 20000)):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_bytes(b"x" * size)

    def packed(self, limit):
        """The names in each file that was written."""
        with mock.patch.object(pack, "LIMIT", limit), contextlib.redirect_stdout(io.StringIO()):
            pack.main([str(self.root), str(self.root)])
        found = []
        for file in sorted(self.root.glob("sources-*.tar")):
            self.assertLessEqual(file.stat().st_size, max(limit, tarfile.RECORDSIZE * 4))
            with tarfile.open(file) as files:
                found.append([one.name for one in files if one.isfile()])
        return found

    def test_each_file_stays_under_the_limit_and_nothing_is_lost(self):
        """A package is never torn into two files. The list and the recipes stand in the first one."""
        self.assertEqual(self.packed(47000), [["README.txt", "sources.tsv", "recipes/a-1/PKGBUILD", "files/a-1/a.tar.gz"],
                                              ["files/b-1/b.tar.gz"], ["files/c-1/c.tar.gz"]])

    def test_a_small_source_is_one_file(self):
        """Nobody has to put parts together that fit."""
        self.assertEqual([len(names) for names in self.packed(10**9)], [6])

    def test_a_package_that_no_file_can_hold_stops_the_release(self):
        """A release without it would not be whole."""
        with self.assertRaisesRegex(SystemExit, "c-1 alone takes"):
            self.packed(27000)

    def test_packing_asks_for_both_folders(self):
        """One word is not enough."""
        ended = subprocess.run([sys.executable, SPEC.origin, "source"], check=False, capture_output=True, text=True)
        self.assertEqual((ended.returncode, ended.stderr), (1, "usage: pack-sources.py SOURCE OUT\n"))
