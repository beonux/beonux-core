"""The collector finds the source of every package, and says which one it cannot find."""

import contextlib
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/collect-sources.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("collect_sources", SCRIPT)
collect = importlib.util.module_from_spec(SPEC)
sys.modules["collect_sources"] = collect
SPEC.loader.exec_module(collect)
Source = sys.modules["recipe_list"].Source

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

    @property
    def headers(self):
        """How long it is."""
        return {"Content-Length": str(len(TEXT))}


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
        elif words[-2] == collect.CACHYOS_KERNEL:
            to.mkdir(parents=True)
        else:
            return self.repository(words, to)
        return ""

    def repository(self, words, to):
        """The other source of left, and what is packed from it. No other repository is there."""
        if "--bare" in words:
            to.mkdir(parents=True)
        elif "archive" in words:
            Path(words[-2].partition("=")[2]).write_bytes(b"12345")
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

    def lacks(self, *more):
        """What the run says is not whole."""
        with contextlib.redirect_stdout(io.StringIO()):
            return collect.main([str(self.packages), str(self.out), *more])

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
        self.assertIn("All packages: 4 recipes, 0.00 GB, 2 incomplete, 0 files without a sum to compare\n", said)
        self.assertIn("Whose licence asks for the source: 2 recipes, 0.00 GB, 2 incomplete, 0 files without a sum to compare\n", said)
        self.assertIn("     1 missing: no recipe of this version", said)
        self.assertIn("--branch=1-1.2-3", next(words for words in self.asked if "left.git" in words[-2]))

    def test_a_release_takes_what_a_licence_asks_for_and_stops_when_it_is_not_whole(self):
        """The list of the image build is enough for it. A package that lacks a file is asked for again first."""
        listing = self.root / "packages.json"
        listing.write_text(json.dumps([{"base": "left", "version": "1:1.2-3.1", "licences": ["LGPL-2.1-only"]},
                                       {"base": "fast", "version": "2-1", "licences": ["MIT"]}]), encoding="utf-8")
        self.packages = listing
        self.assertEqual(self.lacks("--asked"), "Not whole: left. sources.tsv says which file and why.")
        self.assertEqual({line.split("\t")[0] for line in (self.out / "sources.tsv").read_text(encoding="utf-8").splitlines()}, {"left"})
        self.assertEqual(self.naps.count(collect.LONG_REST), collect.ROUNDS - 1)
        with mock.patch.object(self, "open", lambda *_, **__: Answer(TEXT)), mock.patch.object(collect.urllib.request, "urlopen", self.open):
            self.assertIsNone(self.lacks("--asked"))
        self.assertIsNone(self.lacks(), "only a release has to be whole")

    def test_a_lost_signature_is_named_but_holds_no_release_back(self):
        """The source is whole without it. The source itself never counts as one."""
        lost = [["nano", "9", "yes", "nano.tar.xz.asc", "0", "missing: no answer", ""]]
        self.assertEqual(collect.not_whole(lost), set())
        self.assertIn("1 incomplete", collect.report(lost)[0])
        self.assertEqual(collect.not_whole([["nano", "9", "yes", "nano.tar.xz", "0", "missing: no answer", ""]]), {"nano"})

    def test_a_second_run_keeps_the_recipes(self):
        """What was fetched once is not fetched again."""
        first = self.run_it()
        self.asked.clear()
        self.assertEqual(self.run_it(), first)
        self.assertFalse([words for words in self.asked if "clone" in words and "lost.git" not in words[-2] and "fast.git" not in words[-2]])

    def test_files_are_kept_only_with_the_right_sum(self):
        """A file with another sum is thrown away and named."""
        lines, _ = self.run_it("--keep")
        self.assertEqual((self.out / "files/left-1-1.2-3.1/left.tar.gz").read_bytes(), TEXT)
        self.assertIn(("left", "1:1.2-3.1", "yes", "more.git", "5", "found, not compared"), lines)
        with mock.patch(f"{__name__}.TEXT", b"changed"):
            lines, _ = self.run_it("--keep")
        self.assertIn(("left", "1:1.2-3.1", "yes", "left.tar.gz", "0", "missing: ValueError another sum than in the recipe"), lines)
        self.assertEqual(list(self.out.rglob("*.part")), [])

    def test_only_the_version_of_a_repository_is_kept(self):
        """Its history is many times as large, and no licence asks for it."""
        self.run_it("--keep")
        kept = {path.name for path in (self.out / "files/left-1-1.2-3.1").iterdir()}
        self.assertEqual(kept, {"left.tar.gz", "more.git-v1.tar.gz"})

    def test_repositories_and_patches_can_be_missing(self):
        """Each of them is one line in the list."""
        self.missing = ("more.git",)
        for more in ((), ("--keep",)):
            self.assertIn(("left", "1:1.2-3.1", "yes", "more.git", "0", "missing: no answer"), self.run_it(*more)[0])
        (self.out / "recipes/left-1-1.2-3.1/fix.patch").unlink()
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


PLAIN = """# Maintainer: somebody
pkgname=old
pkgver=1.0  # the last one
_commit='abc'
pkgrel={rel}
_now=$(date)
depends=(
  sh
)
source=(https://old.example/old-${{pkgver}}.tar.gz{{,.sig}}
        # a note
        more::git+https://old.example/more.git#commit=$_commit)
sha256sums=('11'
            'SKIP' 'SKIP')

build() {{
    ./configure
}}
"""


class HistoryTests(unittest.TestCase):
    """Recipes that are not where one looks first, and files that left their place."""

    def setUp(self):
        """A repository like that of CachyOS: the version 1.0-2 stands only in its history, with a list for 1.0-1."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.theirs = self.root / "theirs"
        self.recipe = self.theirs / "tools/old"
        self.recipe.mkdir(parents=True)
        self.run_git("init", "--quiet")
        for rel in (1, 2, 3):
            (self.recipe / "PKGBUILD").write_text(PLAIN.format(rel=rel), encoding="utf-8")
            (self.recipe / "fix.patch").write_text(f"patch {rel}", encoding="utf-8")
            if rel != 2:
                (self.recipe / ".SRCINFO").write_text(f"pkgbase = old\n\tpkgver = 1.0\n\tpkgrel = {rel}\n", encoding="utf-8")
            self.run_git("add", ".")
            self.run_git("-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", str(rel))
        self.enterContext(mock.patch.object(collect, "clone_recipe", lambda *_: "fatal: not there"))

    def run_git(self, *words):
        """Git in that repository."""
        subprocess.run(["git", "-C", str(self.theirs), *words], check=True, capture_output=True)

    def ask_for(self, version):
        """The recipe of this version, or nothing."""
        (self.root / "recipes").mkdir(exist_ok=True)
        return collect.recipe(collect.Package("old", version, True), self.root / "recipes", {"old": [self.recipe / ".SRCINFO"]})

    def test_a_recipe_comes_out_of_the_history(self):
        """With its patch of that day, and with a list made from the recipe where the one beside it is older."""
        folder = self.ask_for("1.0-2")
        self.assertEqual((folder / "fix.patch").read_text(encoding="utf-8"), "patch 2")
        names = [(source.name, source.address, source.sum) for source in collect.sources_in((folder / ".SRCINFO").read_text(encoding="utf-8"))]
        self.assertEqual(names, [
            ("old-1.0.tar.gz", "https://old.example/old-1.0.tar.gz", "11"), ("old-1.0.tar.gz.sig", "https://old.example/old-1.0.tar.gz.sig", ""),
            ("more", "git+https://old.example/more.git#commit=abc", "")])

    def test_a_version_that_never_was_is_not_found(self):
        """The nearest one is another one."""
        self.assertIsNone(self.ask_for("1.0-9"))

    def test_a_recipe_of_arch_without_a_list_is_read(self):
        """As lzo has it. A list that is there and fits stays as it is."""
        folder = self.root / "lzo"
        folder.mkdir()
        self.assertFalse(collect.has_list(folder, "1.0-2"))
        (folder / "PKGBUILD").write_text(PLAIN.format(rel=2), encoding="utf-8")
        self.assertTrue(collect.has_list(folder, "1.0-2"))
        made = (folder / ".SRCINFO").read_text(encoding="utf-8")
        self.assertTrue(collect.has_list(folder, "1.0-2"))
        self.assertEqual((folder / ".SRCINFO").read_text(encoding="utf-8"), made)

    def test_a_value_that_must_be_reckoned_makes_no_list(self):
        """Half a list would look like a whole one, and a recipe is never run."""
        for line in ("pkgver=$(date)", "source=(https://a.example/$(uname).gz)", "source=(${_all[@]})", "source=('open)"):
            with self.subTest(line):
                self.assertEqual(collect.list_of(f"pkgver=1\npkgrel=1\n{line}\n"), "")

    def test_a_file_that_moved_is_found_elsewhere(self):
        """The list names the address that answered. When none does, it says so of both."""
        moved = {"https://old.example/": "https://new.example/"}
        answers = {"https://new.example/a.gz": (5, "found")}
        source = Source("a.gz", "https://old.example/a.gz")
        with mock.patch.object(collect, "ELSEWHERE", moved), \
                mock.patch.object(collect, "state", lambda source, *_: answers.get(source.address, (0, "missing: 404"))):
            self.assertEqual(collect.here_or_elsewhere(source, None, None, None), (5, "found, elsewhere", "https://new.example/a.gz"))
            answers.clear()
            self.assertEqual(collect.here_or_elsewhere(source, None, None, None), (0, "missing: 404; elsewhere missing: 404", source.address))

    def test_a_sum_of_mercurial_is_not_asked_of_git(self):
        """The two pack the same files in another way."""
        seen = []
        source = Source("nss", "hg+https://old.example/nss#tag=V1", "sha256", "1a")
        with mock.patch.object(collect, "ELSEWHERE", {"hg+https://old.example/nss": "git+https://new.example/nss.git"}), \
                mock.patch.object(collect, "state", lambda source, *_: seen.append(source) or (0, "missing: 404")):
            collect.here_or_elsewhere(source, None, None, None)
        self.assertEqual(seen, [source, Source("nss", "git+https://new.example/nss.git#tag=V1", "sha256", "")])

    def server(self, listing):
        """A server of Subversion that lists folders as a page, and the addresses that were asked."""
        asked = []

        def ask(address, method):
            """A page for a folder, or the text of a file."""
            asked.append((method, address))
            inner = address.partition("?")[0]
            return io.BytesIO(listing[inner].encode() if inner in listing else b"12345")

        self.enterContext(mock.patch.object(collect, "ask", ask))
        return asked

    def test_a_folder_of_subversion_is_taken_in_its_revision(self):
        """Over the web, with the folders in it, so that no computer needs the program."""
        line = '<li><a href="{}?p=7">x</a></li>\n'
        asked = self.server({"https://a.example/guide/": line.format("../") + line.format("a%20page.html") + line.format("more/"),
                             "https://a.example/guide/more/": line.format("../") + line.format("b.html")})
        source = Source("guide", "svn+https://a.example/guide#revision=7")
        self.assertEqual(collect.state(source, None, collect.look, self.root), (0, "found, a repository"))
        self.assertEqual(collect.state(source, None, collect.take, self.root), (10, "found, not compared"))
        self.assertEqual((self.root / "guide/more/b.html").read_bytes(), b"12345")
        self.assertTrue((self.root / "guide/a page.html").is_file())
        self.assertTrue(all(address.endswith("?p=7") for _, address in asked))

    def test_a_folder_of_subversion_never_writes_outside_its_own(self):
        """A server could name a file that lies elsewhere. An empty folder is not a source either."""
        for name in ("..%2Fout", ".hidden", "a%2Fb", "%2F"):
            with self.subTest(name):
                self.server({"https://a.example/guide/": f'<li><a href="{name}?p=7">x</a></li>'})
                source = Source("guide", "svn+https://a.example/guide#revision=7")
                self.assertRegex(collect.state(source, None, collect.take, self.root)[1], "^missing: ValueError a strange name")
        self.server({"https://a.example/guide/": "nothing"})
        self.assertEqual(collect.state(source, None, collect.look, self.root), (0, "missing: an empty folder"))

    def test_a_program_that_is_not_there_is_named(self):
        """The run goes on without it."""
        self.assertEqual(collect.run("beonux-no-such-program"), ("beonux-no-such-program is not on this computer", ""))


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
