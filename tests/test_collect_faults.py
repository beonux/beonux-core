"""The collector never says that a source is whole when it is not, whatever a server or a recipe does."""

import contextlib
import hashlib
import http.client
import importlib.util
import io
import json
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/collect-sources.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("collect_faults", SCRIPT)
collect = importlib.util.module_from_spec(SPEC)
sys.modules["collect_faults"] = collect
SPEC.loader.exec_module(collect)
Source = sys.modules["recipe_list"].Source
needs = sys.modules["source_needs"]
LOCK = """[[package]]
name = "ours"
version = "1.0.0"

[[package]]
name = "left"
version = "1.2.3"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "abc"

[[package]]
name = "right"
version = "2.0.0"
source = "git+https://right.example/right.git?rev=77#7777777777777777777777777777777777777777"
"""


class Answer(io.BytesIO):
    """A server that announces a length, and perhaps sends less."""

    def __init__(self, text, long):
        """What it sends, and how long it says that is."""
        super().__init__(text)
        self.headers = {"Content-Length": long} if long else {}


class FaultTests(unittest.TestCase):
    """One folder, and whatever a server answers."""

    def setUp(self):
        """An empty folder, and a repository with one file, a tag and two commits."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.theirs, self.to = self.root / "theirs", self.root / "to"
        self.theirs.mkdir()
        self.to.mkdir()
        self.run_git("init", "--quiet")
        self.keep("a", "first")
        self.run_git("tag", "v1")

    def run_git(self, *words):
        """Git in that repository, and what it says."""
        names = ("-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false")
        return subprocess.run(["git", "-C", str(self.theirs), *names, *words], check=True, capture_output=True).stdout

    def keep(self, name, text):
        """Write a file and commit it."""
        (self.theirs / name).parent.mkdir(exist_ok=True, parents=True)
        (self.theirs / name).write_text(text, encoding="utf-8")
        self.run_git("add", ".")
        self.run_git("commit", "--quiet", "-m", name)

    def take(self, source, folder=None):
        """What becomes of one file. Repositories may lie in a folder here."""
        with mock.patch.object(collect, "KINDS", collect.KINDS | {"git+file"}):
            return collect.state(source, folder, collect.take, self.to)[1]

    def test_a_download_that_breaks_off_is_missing(self):
        """Also without a sum, and when the connection ends in the middle or is no answer at all."""
        source = Source("a", "https://a.example/a")
        for answer, said in ((Answer(b"only this", "1000"), "missing: ValueError the download broke off"),
                             (Answer(b"all of it", "9"), "found, not compared"), (Answer(b"all of it", ""), "found, not compared")):
            with self.subTest(said), mock.patch.object(collect, "ask", lambda *_, answer=answer: answer):
                self.assertEqual(self.take(source), said)
        for wrong in (http.client.IncompleteRead(b""), http.client.BadStatusLine("nonsense")):
            with self.subTest(wrong), mock.patch.object(collect, "ask", side_effect=wrong):
                self.assertRegex(self.take(source), "^missing: ")

    def test_an_address_that_reads_this_computer_is_refused(self):
        """A recipe could name one, and the release would carry what lies there."""
        for address in ("file:///etc/hosts", "git+file:///etc", "git+ext::touch x://y", "data://x"):
            with self.subTest(address):
                self.assertRegex(collect.state(Source("a", address), None, collect.take, self.to)[1], "is no address that is asked$")

    def test_a_moved_tag_is_noticed(self):
        """The sum of the recipe is reckoned as makepkg does. A commit proves itself, and a tag does not."""
        address, commit = f"git+file://{self.theirs}", self.run_git("rev-parse", "HEAD").decode().strip()
        good = hashlib.sha256(self.run_git("-c", "core.abbrev=no", "archive", "--format=tar", "v1")).hexdigest()
        for name, point, total, said in (("a", "#tag=v1", good, "found"), ("b", "#tag=v1", "0" * 64, "missing: another sum than in the recipe"),
                                         ("c", "#tag=v1", "", "found, not compared"), ("d", f"#commit={commit}", "", "found"),
                                         ("e", "", "", "found, not compared")):
            with self.subTest(name):
                self.assertEqual(self.take(Source(name, address + point, "sha256" if total else "", total)), said)

    def test_a_link_out_of_a_recipe_is_not_its_file(self):
        """The release would carry only the link."""
        (self.root / "recipe").mkdir()
        (self.root / "recipe/fix.patch").symlink_to("/etc/hosts")
        self.assertEqual(self.take(Source("fix.patch", "fix.patch"), self.root / "recipe"), "missing: not with its recipe")

    def test_a_program_that_never_ends_is_given_up(self):
        """One slow server does not end the whole run."""
        with mock.patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 600)):
            self.assertEqual(collect.git("clone"), "git did not end in ten minutes")

    def test_a_list_of_another_version_is_not_taken(self):
        """A recipe that has to be run to be read, beside an older list."""
        (self.root / ".SRCINFO").write_text("pkgver = 1.0\npkgrel = 1\n", encoding="utf-8")
        (self.root / "PKGBUILD").write_text("pkgver=2.0\npkgrel=1\nsource=($(uname))\n", encoding="utf-8")
        self.assertFalse(collect.has_list(self.root, "2.0-1"))

    def test_a_list_that_did_not_fit_is_not_found_on_the_next_try(self):
        """The first try leaves no folder that the second one could take for the recipe."""
        def clone(_package, folder):
            """A recipe that moved on, with a list of an older version."""
            folder.mkdir(parents=True)
            (folder / ".SRCINFO").write_text("pkgver = 1.0\npkgrel = 1\n", encoding="utf-8")
            (folder / "PKGBUILD").write_text("pkgver=$(x)\n", encoding="utf-8")
            return ""

        package = collect.Package("thing", "2.0-1", True)
        with mock.patch.object(collect, "clone_recipe", clone), mock.patch.object(collect, "LONG_REST", 0):
            lines = collect.whole(package, lambda one: collect.collect(one, self.root / "out", {}, collect.take))
        self.assertEqual(lines[0][5], "missing: no recipe of this version")

    def test_a_commit_that_a_repository_lacks_is_missing(self):
        """Another repository under the same address is not the source."""
        source = Source("theirs", f"git+file://{self.theirs}#commit={'9' * 40}")
        self.assertEqual(self.take(source), "missing: no such commit")

    def test_a_clone_that_was_stopped_is_made_again(self):
        """What it left has another name than a whole one."""
        (self.to / "theirs.git.part").mkdir()
        self.enterContext(mock.patch.object(collect, "fetched", lambda *_: "fatal: only the whole"))
        self.assertEqual(self.take(Source("theirs", f"git+file://{self.theirs}#tag=v1")), "found, not compared")
        self.assertEqual({path.name for path in self.to.iterdir()}, {"theirs.git", "theirs-v1.tar.gz"})

    def test_a_file_that_a_project_leaves_out_of_its_archives_counts(self):
        """makepkg reckons its sum with every file, so a right source looked like a changed one. The release has all of them."""
        self.keep("secret.txt", "version $Format:%H$")
        self.keep(".gitattributes", "secret.txt export-ignore export-subst\n")
        self.run_git("tag", "v2")
        whole = self.run_git("-c", "core.abbrev=no", "-c", f"core.attributesFile={self.root / 'none'}", "archive", "--format=tar", "v2")
        (self.theirs / ".git/info/attributes").write_text("* -export-subst -export-ignore\n", encoding="utf-8")
        right = self.run_git("-c", "core.abbrev=no", "archive", "--format=tar", "v2")
        (self.theirs / ".git/info/attributes").unlink()
        self.assertNotEqual(whole, right)
        source = Source("theirs", f"git+file://{self.theirs}#tag=v2", "sha256", hashlib.sha256(right).hexdigest())
        self.assertEqual(self.take(source), "found")
        with tarfile.open(self.to / "theirs-v2.tar.gz") as packed:
            self.assertEqual(packed.extractfile("theirs/secret.txt").read(), b"version $Format:%H$")

    def test_a_folder_named_from_here_works(self):
        """Git is run inside the repository, where such a name leads elsewhere. GitHub names the folder like that."""
        with contextlib.chdir(self.root):
            self.to = self.to.relative_to(self.root)
            self.assertEqual(self.take(Source("theirs", f"git+file://{self.theirs}#tag=v1")), "found, not compared")
            self.assertTrue((self.to / "theirs-v1.tar.gz").is_file())

    def test_files_that_cannot_be_packed_are_missing(self):
        """A full disk leaves no package that looks whole."""
        real = collect.git
        with mock.patch.object(collect, "git", lambda *words: "fatal: no room" if "archive" in words else real(*words)):
            self.assertEqual(self.take(Source("theirs", f"git+file://{self.theirs}#tag=v1")), "missing: its files cannot be packed")

    def test_the_order_of_lines_hides_no_submodule(self):
        """Git reads the list, so a line between the two does no harm. A part that is gone from the tree is left out."""
        self.keep(".gitmodules", '[submodule "x"]\n\turl = https://e.example/x\n\tbranch = m\n\tpath = x\n[submodule "old"]\n\tpath = old\n\turl = b\n')
        self.run_git("update-index", "--add", "--cacheinfo", f"160000,{'5' * 40},x")
        self.run_git("commit", "--quiet", "-m", "x")
        commit = self.run_git("rev-parse", "HEAD").decode().strip()
        for end in ("", "?signed"):
            source = Source("theirs", f"git+file://{self.theirs}#commit={commit}{end}")
            self.assertEqual(self.take(source), "found")
            self.assertEqual(list(needs.submodules(source, self.to)), [Source("x", f"git+https://e.example/x#commit={'5' * 40}")])

    def test_the_strongest_sum_that_is_one_counts(self):
        """SKIP beside a real sum is no sum."""
        listing = "source = https://a.example/a\nsource = https://a.example/b\nb2sums = SKIP\nb2sums = 2b\nsha256sums = 1a\nsha256sums = 1b\n"
        self.assertEqual([(one.kind, one.sum) for one in collect.sources_in(listing)], [("sha256", "1a"), ("blake2b", "2b")])

    def test_our_own_parts_bring_their_submodules_and_libraries(self):
        """A recipe of ours is read from this repository. The locks of the fuzz targets are not in the program."""
        self.keep("Cargo.lock", LOCK)
        self.keep("fuzz/Cargo.lock", LOCK.replace("left", "only-for-tests"))
        self.keep(".gitmodules", '[submodule "part"]\n\tpath = part\n\turl = https://part.example/part.git\n')
        self.run_git("update-index", "--add", "--cacheinfo", f"160000,{'5' * 40},part")
        self.run_git("commit", "--quiet", "-m", "part")
        commit = self.run_git("rev-parse", "HEAD").decode().strip()
        recipe = self.root / "packages/ours"
        recipe.mkdir(parents=True)
        (recipe / "PKGBUILD").write_text(f'pkgver=1\npkgrel=1\nsource=("ours::git+file://{self.theirs}#commit={commit}" "a.patch")\n', encoding="utf-8")
        (recipe / "a.patch").write_text("patch", encoding="utf-8")
        real = collect.state
        asked = []

        def state(source, *more):
            """Ask only for what lies here, and note the rest."""
            if "theirs" in source.address or "://" not in source.address:
                return real(source, *more)
            asked.append(source)
            return 1, "found"

        with mock.patch.object(collect, "OURS", self.root / "packages"), mock.patch.object(collect, "state", state), \
                mock.patch.object(collect, "KINDS", {"git+file"}):
            lines = collect.collect(collect.Package("ours", "1-1", True), self.root / "out", {}, collect.take)
            self.assertIsNone(collect.recipe(collect.Package("ours", "2-1", True), self.root / "out/recipes", {}))
        self.assertEqual(collect.not_whole(lines), set())
        self.assertEqual([line[3] for line in lines], ["ours", "a.patch", "part", "left-1.2.3.crate", "right-2.0.0"])
        self.assertEqual(asked, [Source("part", f"git+https://part.example/part.git#commit={'5' * 40}"),
                                 Source("left-1.2.3.crate", "https://static.crates.io/crates/left/left-1.2.3.crate", "sha256", "abc"),
                                 Source("right-2.0.0", f"git+https://right.example/right.git#commit={'7' * 40}")])

    def test_a_list_of_ours_lies_beside_the_recipe(self):
        """Who has only the files of a release can read then how we reckoned it."""
        folder = self.root / "recipe"
        folder.mkdir()
        (folder / ".SRCINFO").write_text("pkgbase = a\n\tsource = a.patch\n", encoding="utf-8")
        (folder / "a.patch").write_text("patch", encoding="utf-8")
        (self.root / "a-1-1.lock").write_text(LOCK, encoding="utf-8")
        with mock.patch.object(collect, "LIBRARIES", self.root), mock.patch.object(needs, "LIBRARIES", self.root), \
                mock.patch.object(collect, "here_or_elsewhere", return_value=(1, "found", "")):
            lines = collect.files_of(collect.Package("a", "1-1", True), folder, collect.take, self.to)
        self.assertEqual([line[3] for line in lines], ["a.patch", "left-1.2.3.crate", "right-2.0.0"])
        self.assertEqual((folder / "a-1-1.lock").read_text(encoding="utf-8"), LOCK)

    def test_what_takes_the_place_of_a_sum_cannot_move(self):
        """A tag can, and no sum would tell."""
        for old, new in collect.ELSEWHERE.items():
            if new.startswith("git+") and not old.startswith("git+") and "#" in new:
                self.assertRegex(new, r"#commit=[0-9a-f]{40}$")
            elif old.startswith("https://") and new.startswith("git+"):
                self.fail(f"{old} has no commit")

    def test_a_recipe_that_fetches_by_itself_is_not_whole(self):
        """Nobody can say then what the program was built from."""
        folder = self.root / "recipe"
        folder.mkdir()
        (folder / ".SRCINFO").write_text("pkgbase = a\n\tsource = a.patch\n", encoding="utf-8")
        (folder / "a.patch").write_text("patch", encoding="utf-8")
        (folder / "PKGBUILD").write_text("build() {\n  npm ci\n}\n", encoding="utf-8")
        lines = collect.files_of(collect.Package("a", "1-1", True), folder, collect.take, self.to)
        self.assertEqual([line[5] for line in lines], ["with the recipe", "missing: it fetches more by itself: npm"])
        self.assertEqual(collect.not_whole(lines), {"a"})

    def test_a_program_in_rust_without_a_list_of_libraries_is_not_whole(self):
        """Its versions were chosen on the day it was built, and stand nowhere."""
        folder = self.root / "recipe"
        folder.mkdir()
        (folder / ".SRCINFO").write_text("pkgbase = a\n\tmakedepends = cargo\n\tsource = a.patch\n", encoding="utf-8")
        (folder / "PKGBUILD").write_text("cargo cbuild\n", encoding="utf-8")
        (folder / "a.patch").write_text("patch", encoding="utf-8")
        lines = collect.files_of(collect.Package("a", "1-1", True), folder, collect.take, self.to)
        self.assertEqual(lines[1][5], "missing: no list of its libraries in Rust")

    def test_a_repository_without_a_version_is_never_taken_as_it_is_today(self):
        """It is not what the program was built from."""
        part = Source("gvdb", "git+https://x.example/gvdb.git")
        fixed = Source("gvdb", "git+https://x.example/gvdb.git#commit=1")
        for found, said in ((fixed, "found"), (None, "missing: no version is named")):
            (self.root / "gvdb-HEAD.tar.gz").write_bytes(b"today")
            with mock.patch.object(collect, "at_its_point", lambda *_, one=found: one):
                source, line = collect.with_its_point(part, [part], self.root, lambda one: ["a", "1", "yes", one.name, "5", "found", one.address])
            self.assertEqual((source, line[5], line[6]), (found or part, said, (found or part).address))
            self.assertFalse((self.root / "gvdb-HEAD.tar.gz").exists())

    def test_the_list_names_the_version_that_was_taken(self):
        """A reader sees the commit, and not only the address of the recipe."""
        folder = self.root / "recipe"
        folder.mkdir()
        (folder / ".SRCINFO").write_text("pkgbase = a\n\tsource = gvdb::git+https://x.example/gvdb.git\n", encoding="utf-8")
        fixed = Source("gvdb", "git+https://x.example/gvdb.git#commit=1")
        with mock.patch.object(collect, "at_its_point", return_value=fixed), \
                mock.patch.object(collect, "here_or_elsewhere", side_effect=lambda source, *_: (1, "found", source.address)):
            lines = collect.files_of(collect.Package("a", "1-1", True), folder, collect.take, self.to)
        self.assertEqual([line[5:] for line in lines], [["found", fixed.address]])

    def test_a_package_never_leads_out_of_its_folder(self):
        """The list of packages comes from another run."""
        for base, version in (("../x", "1"), (".ssh", "1"), ("a", "1/../../x")):
            (self.root / "packages.json").write_text(json.dumps([{"base": base, "version": version, "licences": []}]), encoding="utf-8")
            with self.subTest(base), self.assertRaisesRegex(SystemExit, "is no package"):
                collect.installed(self.root / "packages.json")

    def test_licences_that_do_not_ask_are_named(self):
        """So that a person can read whether one of them asks after all."""
        (self.root / "packages.json").write_text(json.dumps([
            {"base": "a", "version": "1", "licences": ["MIT", "GPL-2.0-only"]}, {"base": "b", "version": "1", "licences": ["custom"]}]), encoding="utf-8")
        self.assertEqual(collect.silent(self.root / "packages.json"), ["MIT", "custom"])


if __name__ == "__main__":
    unittest.main()
