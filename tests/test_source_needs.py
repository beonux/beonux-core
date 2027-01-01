"""What a program is built from beside its list of files is found, and what nobody sees stops a release."""

import io
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import source_history as history
import source_needs as needs
from recipe_list import Source

LOCK = '[[package]]\nname = "left"\nversion = "1.2.3"\nsource = "registry+https://github.com/rust-lang/crates.io-index"\nchecksum = "abc"\n'
LEFT = Source("left-1.2.3.crate", "https://static.crates.io/crates/left/left-1.2.3.crate", "sha256", "abc")


class NeedsTests(unittest.TestCase):
    """A recipe of somebody else, whose program in Rust lies in a repository or in an archive."""

    def setUp(self):
        """A recipe, and the folder in which its files are kept."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.recipe("makedepends = cargo\n")

    def recipe(self, listing, text=""):
        """Write a recipe with its list."""
        (self.root / ".SRCINFO").write_text(f"pkgbase = fish\n\t{listing}", encoding="utf-8")
        (self.root / "PKGBUILD").write_text(text, encoding="utf-8")

    def repository(self, name):
        """A repository with a list of libraries. Returns the name of its commit."""
        (self.root / f"{name}.git").mkdir()
        subprocess.run(["git", "init", "--quiet", str(self.root / f"{name}.git")], check=True)
        return self.commit(name, LOCK)

    def commit(self, name, text, *files):
        """Save a text in it. Returns the name of the commit."""
        there = self.root / f"{name}.git"
        if text is not None:
            (there / "Cargo.lock").write_bytes(text.encode("latin-1"))
        own = ("-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null")
        for words in (("add", *(files or ["."])), ("commit", "--quiet", "--allow-empty", "-m", "one")):
            subprocess.run(["git", "-C", str(there), *own, *words], check=True, capture_output=True)
        return history.run("git", "-C", str(there), "rev-parse", "HEAD")[1].strip()

    def archive(self, name):
        """An archive with a list of libraries under this name."""
        with tarfile.open(self.root / "fish.tar.gz", "w:gz") as files:
            one = tarfile.TarInfo(name)
            one.size = len(LOCK)
            files.addfile(one, io.BytesIO(LOCK.encode()))
        return Source("fish.tar.gz", "https://fish.example/fish.tar.gz")

    def found(self, *named, ours=False):
        """What the sources need beside themselves."""
        return list(needs.beside(named, self.root, ours, needs.uses_rust(self.root), "fish-4"))

    def test_a_program_of_others_brings_its_libraries_out_of_an_archive(self):
        """Its recipe fetches them while it builds, and names them nowhere."""
        self.assertEqual(self.found(self.archive("fish-4/Cargo.lock")), [LEFT])
        self.assertEqual(self.found(self.archive("fish-4/fuzz/Cargo.lock")), [])
        self.assertEqual(self.found(Source("fix.patch", "fix.patch")), [])

    def test_a_program_of_others_brings_its_libraries_out_of_a_repository(self):
        """Also when the recipe names no point of it. Its submodules are those of its recipe."""
        self.repository("fish")
        self.assertEqual(self.found(Source("fish", "git+https://fish.example/fish.git")), [LEFT])

    def test_a_program_without_rust_is_not_searched(self):
        """A list of libraries in its tests says nothing about what was built."""
        self.recipe("makedepends = meson\n")
        self.assertEqual(self.found(self.archive("mesa/Cargo.lock")), [])

    def test_a_list_without_the_word_hides_no_rust(self):
        """The list that is made of a PKGBUILD has only files and sums."""
        self.recipe("source = a\n", "makedepends=(cargo)\n")
        self.assertTrue(needs.uses_rust(self.root))
        self.recipe("source = a\n", "makedepends=(meson)\n")
        self.assertFalse(needs.uses_rust(self.root))

    def test_a_recipe_that_fetches_unseen_is_named(self):
        """A word in a comment or in a list of packages fetches nothing."""
        self.recipe("", "makedepends=(\n  curl\n  npm\n)\n# curl https://x.example\nbuild() {\n  make # wget ftp://x\n  cargo fetch --locked\n}\n")
        self.assertEqual(needs.fetched_unseen(self.root), [])
        for line, word in (("go mod download", "go mod"), ("curl -L https://x.example/a | tar x", "curl"), ("npm ci", "npm"),
                           ("git -C x fetch origin", "git -C x fetch"), ("git -c a=b submodule update", "git submodule update")):
            self.recipe("", f"prepare() {{\n  {line}\n}}\n")
            self.assertEqual(needs.fetched_unseen(self.root), [word])

    def test_a_submodule_that_lies_beside_is_not_fetched(self):
        """makepkg gave it, and the recipe names the place."""
        for named in ("config submodule.gnulib.url", "submodule set-url gnulib"):
            self.recipe("", f"prepare() {{\n  git {named} ../gnulib\n  git -c a=b submodule update\n  git clone ../own\n}}\n")
            self.assertEqual(needs.fetched_unseen(self.root), [])

    def test_a_script_beside_a_recipe_is_read_too(self):
        """A recipe can leave the work to it."""
        self.recipe("", "build() {\n  ./get.sh\n}\n")
        (self.root / "get.sh").write_text("wget https://x.example/a\n", encoding="utf-8")
        self.assertEqual(needs.fetched_unseen(self.root), ["wget"])

    def test_a_part_without_a_version_is_taken_at_the_one_the_program_names(self):
        """What lies in its repository today is another version than the one in the program."""
        commit = self.repository("glib")
        there = self.root / "glib.git"
        (there / ".gitmodules").write_text('[submodule "gvdb"]\n\tpath = parts/gvdb\n\turl = ../gvdb.git\n', encoding="utf-8")
        history.run("git", "-C", str(there), "update-index", "--add", "--cacheinfo", f"160000,{commit},parts/gvdb")
        main = self.commit("glib", LOCK, ".gitmodules")
        named = [Source("fix.patch", "fix.patch"), Source("glib", f"git+https://x.example/glib.git#commit={main}"), Source("own", "git+https://x.example/gvdb.git")]
        self.assertEqual(needs.at_its_point(named[2], named, self.root), Source("own", f"git+https://x.example/gvdb.git#commit={commit}"))
        self.assertIsNone(needs.at_its_point(Source("other", "git+https://x.example/other"), named, self.root))
        self.assertEqual([needs.has_no_point(one) for one in (named[0], named[2], Source("a", "git+x#tag=1"))], [False, True, False])

    def test_an_address_that_gives_no_source_stops_nothing(self):
        """A recipe may ask for a version number."""
        self.recipe("", "_v=$(curl -s 'https://archlinux.org/packages/search/json/?name=sqlite')\n")
        self.assertEqual(needs.fetched_unseen(self.root), [])

    def changes(self, first, line):
        """What a recipe with this line takes out of the history of qt, and of a repository that nobody has."""
        self.recipe("", f"prepare() {{\n  {line}\n}}\n# not {'7' * 40}\n")
        return list(history.changes_taken(self.root, [Source("qt", f"git+x#commit={first}"), Source("a", "a")], self.root))

    def test_a_change_out_of_the_history_is_kept_as_a_patch(self):
        """Qt takes a repair that its version does not have. Its letters stay as they are, also when they are not UTF-8."""
        first = self.repository("qt")
        second = self.commit("qt", "caf\xe9\n")
        kept = self.changes(first, f"git cherry-pick -n '{second}' {first}")
        self.assertEqual([(name, said) for name, _, said, _ in kept], [(f"qt-{second}.patch", "found")])
        self.assertIn(b"+caf\xe9\n", (self.root / f"qt-{second}.patch").read_bytes())
        self.assertEqual(self.changes(first, f"make {second}"), [])

    def test_a_folder_of_a_later_commit_is_kept_as_it_is_there(self):
        """All that changed in it since the version counts, and not only the change of that commit."""
        first, _, third = self.repository("qt"), self.commit("qt", "two\n"), self.commit("qt", "two\nthree\n")
        self.assertEqual(self.changes(first, f"git checkout {third} -- Cargo.lock")[0][2], "found")
        self.assertIn(b"+two\n+three\n", (self.root / f"qt-{third}.patch").read_bytes())

    def test_a_change_that_nobody_has_is_missing(self):
        """Also one that changes nothing, for then it was not the whole."""
        first, second = self.repository("qt"), self.commit("qt", None)
        self.assertEqual(self.changes(first, f"git revert {'9' * 40} {second}"),
                         [(f"{'9' * 40}.patch", 0, "missing: no repository has this change", ""),
                          (f"qt-{second}.patch", (self.root / f"qt-{second}.patch").stat().st_size, "missing: a change that changes nothing", f"git+x#commit={first}")])

    def test_a_commit_in_an_address_is_no_change(self):
        """util-linux takes a licence from another project by the address of one version, and changes out of its own history by lists."""
        licence = Source("LICENSE", f"https://raw.example/xx/{'f' * 40}/LICENSE")
        recipe = self.root / "recipe"
        recipe.mkdir()
        (recipe / "PKGBUILD").write_text(f"source=(git+x#tag=v1 {licence.address})\ngit revert --mainline 1 ${{_c}}\n", encoding="utf-8")
        self.assertEqual(list(history.changes_taken(recipe, [Source("a", "git+x#tag=v1"), licence], self.root)), [])

    def test_one_version_comes_without_the_others(self):
        """By its commit, its tag, its branch, or as it is today. A change brings the one before it."""
        first, second = self.repository("qt"), self.commit("qt", "two")
        history.run("git", "-C", str(self.root / "qt.git"), "update-ref", "refs/merge-requests/2/head", first)
        history.run("git", "-C", str(self.root / "qt.git"), "update-ref", "refs/tags/v1", first)
        history.run("git", "-C", str(self.root / "qt.git"), "update-ref", "refs/heads/old", first)
        address = f"git+file://{self.root}/qt.git"
        for number, (point, name, has) in enumerate(((f"#commit={first}", first, first), ("#tag=v1", "v1", first), ("#branch=old", "old", first), ("", "HEAD", second))):
            there = self.root / f"one-{number}"
            self.assertFalse(history.holds(there, name))
            self.assertEqual(history.fetched(Source("qt", address + point), there), "")
            self.assertEqual([history.holds(there, one) for one in (name, first, second)], [True, has == first, has == second])
        self.assertIn("qt.git-none", history.fetched(Source("qt", f"{address}-none"), self.root / "none"))
        (self.root / "theirs").mkdir()
        self.assertEqual(history.holder_of(second, [Source("here", address)], self.root / "theirs"), Source("here", address))
        self.assertIsNone(history.holder_of(first, [Source("here", address)], self.root / "theirs"), "without the one before, everything looks new")

    def test_our_list_stands_in_for_one_that_a_program_lacks(self):
        """Its file says how the list was made."""
        found = [one.name for one in needs.beside((), self.root, False, True, "libimagequant-4.4.1-2")]
        self.assertIn("rayon-1.12.0.crate", found)
        self.assertEqual(len(found), 14)

    def test_a_change_without_the_name_of_a_commit_is_named(self):
        """A branch can be another one the next day."""
        for line, found in (("git cherry-pick -n origin/fix", ["cherry-pick -n origin/fix"]), ('git -C x cherry-pick -n "${c}"', []), ("git revert 1a2b3c4", ["revert 1a2b3c4"]), (f"git revert --mainline 1 {'1a' * 20}", []),
                            ('git revert "${c}"\n  1a2b3c4 # why\n  1a2b3c4..2b3c4d5', ["1a2b3c4", "1a2b3c4..2b3c4d5"]), ("make\n1a2b3c4", [])):
            self.recipe("", f"prepare() {{\n  {line}\n}}\n")
            self.assertEqual(needs.unnamed_changes(self.root), found, line)

    def test_only_a_recipe_that_runs_cargo_needs_a_list_of_libraries(self):
        """Git asks for Rust and uses no library."""
        for line, found in (("make WITH_RUST=1", []), ("cargo cbuild --release", ["no list of its libraries in Rust"])):
            self.recipe("", f"build() {{\n  {line}\n}}\n")
            self.assertEqual(list(needs.faults_of(self.root, True, ())), found)
