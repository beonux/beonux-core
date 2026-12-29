"""The collector finds the source of every package, and says which one it cannot find."""

import contextlib
import hashlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/collect-sources.py"
SPEC = importlib.util.spec_from_file_location("collect_sources", SCRIPT)
collect = importlib.util.module_from_spec(SPEC)
sys.modules["collect_sources"] = collect
SPEC.loader.exec_module(collect)

TEXT = b"the source of left"
LEFT = f"""pkgbase = left
\tpkgver = 1.2
\tpkgrel = 3
\tepoch = 1
\tsource = left.tar.gz::https://left.example/v1.2?raw=1
\tsource = fix.patch
\tsource = git+https://left.example/more.git#tag=v1
\tsha256sums = {hashlib.sha256(TEXT).hexdigest()}
\tsha256sums = SKIP
\tsha256sums = SKIP
\tsource_x86_64 = https://left.example/blob.bin

pkgname = left
"""


class Answer(io.BytesIO):
    """What a server sends."""

    headers = {"Content-Length": str(len(TEXT))}


class CollectTests(unittest.TestCase):
    """Three packages: one of Arch, one that CachyOS made, and one that nobody has."""

    def setUp(self):
        """An image with its packages, and an internet that has two of the recipes."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.packages, self.out, self.asked = self.root / "local", self.root / "out", []
        for name, version, base, licence in (
                ("left", "1:1.2-3.1", "left", "MIT"), ("left-libs", "1:1.2-3.1", "left", "LGPL-2.1-only"),
                ("fast", "2-1", "fast", "MIT"), ("lost", "9-9", "lost", "GPL-3.0-only"), ("beonux-shell", "0.0.1-1", "", "MIT")):
            (self.packages / f"{name}-{version}").mkdir(parents=True)
            said = [f"%NAME%\n{name}", f"%VERSION%\n{version}", f"%LICENSE%\n{licence}", *([f"%BASE%\n{base}"] if base else [])]
            (self.packages / f"{name}-{version}/desc").write_text("\n\n".join(said) + "\n\n", encoding="utf-8")
        self.missing, self.naps = (), []
        self.enterContext(mock.patch.object(collect, "git", self.git))
        self.enterContext(mock.patch.object(collect.time, "sleep", self.naps.append))
        self.enterContext(mock.patch.object(collect.urllib.request, "urlopen", self.open))

    def git(self, *words):
        """The repositories of left, of its other source, and of CachyOS."""
        self.asked.append(words)
        if any(word in " ".join(words) for word in self.missing):
            return "fatal: not there"
        to = Path(words[-1])
        if "clone" in words and "/left.git" in words[-2]:
            to.mkdir(parents=True)
            (to / ".SRCINFO").write_text(LEFT, encoding="utf-8")
            (to / "fix.patch").write_text("patch", encoding="utf-8")
        elif words[-2] == collect.CACHYOS:
            for folder, version in (("old/fast", 1), ("fast", 2), ("empty", 0)):
                (to / folder).mkdir(parents=True)
                said = f"pkgbase = fast\n\tpkgver = {version}\n\tpkgrel = 1\n" if version else ""
                (to / folder / ".SRCINFO").write_text(said, encoding="utf-8")
        elif "--bare" in words:
            to.mkdir(parents=True)
            (to / "pack").write_bytes(b"12345")
        elif "clone" in words:
            return "fatal: Remote branch not found"
        return ""

    def open(self, request, timeout):
        """One file is there, and the other one is not."""
        self.assertEqual(timeout, collect.PATIENCE)
        if request.full_url.endswith("blob.bin"):
            raise urllib.error.HTTPError(request.full_url, 404, "Not Found", None, None)
        return Answer(b"" if request.get_method() == "HEAD" else TEXT)

    def run_it(self, *more):
        """The lines of the list without the addresses, and what was said."""
        with contextlib.redirect_stdout(io.StringIO()) as said:
            collect.main([str(self.packages), str(self.out), *more])
        lines = (self.out / "sources.tsv").read_text(encoding="utf-8").splitlines()
        return [tuple(line.split("\t")[:6]) for line in lines], said.getvalue()

    def test_every_file_is_looked_for_and_the_lost_are_named(self):
        """Sizes come from the server. A recipe of another version is not taken."""
        lines, said = self.run_it()
        left = ("left", "1:1.2-3.1", "yes")
        self.assertEqual(lines, [
            ("beonux-shell", "0.0.1-1", "no", "-", "0", "ours"),
            ("fast", "2-1", "no", "-", "0", "with the recipe"),
            (*left, "left.tar.gz", "18", "found"), (*left, "fix.patch", "5", "with the recipe"),
            (*left, "more.git", "0", "found, a repository"),
            (*left, "blob.bin", "0", "missing: HTTPError HTTP Error 404: Not Found"),
            ("lost", "9-9", "yes", "-", "0", "missing: no recipe of this version")])
        self.assertIn("All packages: 4 recipes, 0.00 GB, 2 incomplete\n", said)
        self.assertIn("Whose licence asks for the source: 2 recipes, 0.00 GB, 2 incomplete\n", said)
        self.assertIn("     1 missing: no recipe of this version", said)
        self.assertIn("--branch=1-1.2-3", next(words for words in self.asked if "left.git" in words[-2]))

    def test_a_second_run_keeps_the_recipes(self):
        """What was fetched once is not fetched again."""
        first = self.run_it()
        self.asked.clear()
        self.assertEqual(self.run_it(), first)
        self.assertFalse([words for words in self.asked if "clone" in words and "lost.git" not in words[-2] and "fast.git" not in words[-2]])

    def test_files_are_kept_only_with_the_right_sum(self):
        """A file with another sum is thrown away and named."""
        lines, _ = self.run_it("--keep")
        self.assertEqual((self.out / "files/left/left.tar.gz").read_bytes(), TEXT)
        self.assertIn(("left", "1:1.2-3.1", "yes", "more.git", "5", "found"), lines)
        with mock.patch(f"{__name__}.TEXT", b"changed"):
            lines, _ = self.run_it("--keep")
        self.assertIn(("left", "1:1.2-3.1", "yes", "left.tar.gz", "0", "missing: ValueError another sum than in the recipe"), lines)
        self.assertEqual(list(self.out.rglob("*.part")), [])

    def test_repositories_and_patches_can_be_missing(self):
        """Each of them is one line in the list."""
        self.missing = ("more.git",)
        for more, reason in (((), "missing: no answer"), (("--keep",), "missing: no such commit")):
            self.assertIn(("left", "1:1.2-3.1", "yes", "more.git", "0", reason), self.run_it(*more)[0])
        (self.out / "recipes/left/fix.patch").unlink()
        self.assertIn(("left", "1:1.2-3.1", "yes", "fix.patch", "0", "missing: not with its recipe"), self.run_it()[0])

    def test_without_cachyos_nothing_is_claimed(self):
        """Half a list would look like a whole one."""
        self.missing = (collect.CACHYOS,)
        with self.assertRaisesRegex(SystemExit, "CachyOS cannot be fetched"):
            self.run_it()

    def test_a_server_that_was_asked_too_often_gets_a_rest(self):
        """A refusal is not a missing recipe: the script waits, and at last it stops and says so."""
        refused = ["error: 429", "error: 429"]
        package = collect.Package("left", "1-1", False)
        with mock.patch.object(collect, "git", lambda *words: refused.pop() if refused else self.git(*words)):
            self.assertEqual(collect.clone_recipe(package, self.out / "left"), "")
        self.assertEqual(self.naps, [collect.REST, collect.LONG_REST] * 2 + [collect.REST])
        with mock.patch.object(collect, "git", lambda *_: "error: 429"), self.assertRaisesRegex(SystemExit, "goes on where it stopped"):
            collect.clone_recipe(package, self.out / "other")

    def test_names_of_repositories_follow_the_rules_of_arch(self):
        """As pkgctl writes them."""
        for base, name in (("gtk+", "gtkplus"), ("libsigc++", "libsigcplusplus"), ("a+b", "a-b"), ("tree", "unix-tree"), ("x@y__z", "x-y-z")):
            self.assertEqual(collect.project(base), name)


class GitTests(unittest.TestCase):
    """The program itself."""

    def test_git_says_whether_it_worked(self):
        """It never asks a question."""
        self.assertEqual(collect.git("--version"), "")
        self.assertIn("no-such-command", collect.git("no-such-command"))

    def test_it_says_how_it_is_used(self):
        """Started without a folder, it does nothing else."""
        done = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 2)
        self.assertIn("usage: collect-sources.py", done.stderr)


if __name__ == "__main__":
    unittest.main()
