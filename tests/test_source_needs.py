"""What a program is built from beside its list of files is found, and what nobody sees stops a release."""

import io
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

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

    def archive(self, name):
        """An archive with a list of libraries under this name."""
        with tarfile.open(self.root / "fish.tar.gz", "w:gz") as files:
            one = tarfile.TarInfo(name)
            one.size = len(LOCK)
            files.addfile(one, io.BytesIO(LOCK.encode()))
        return Source("fish.tar.gz", "https://fish.example/fish.tar.gz")

    def found(self, *named, ours=False):
        """What the sources need beside themselves."""
        return list(needs.beside(named, self.root, self.root, ours))

    def test_a_program_of_others_brings_its_libraries_out_of_an_archive(self):
        """Its recipe fetches them while it builds, and names them nowhere."""
        self.assertEqual(self.found(self.archive("fish-4/Cargo.lock")), [LEFT])
        self.assertEqual(self.found(self.archive("fish-4/fuzz/Cargo.lock")), [])
        self.assertEqual(self.found(Source("fix.patch", "fix.patch")), [])

    def test_a_program_of_others_brings_its_libraries_out_of_a_repository(self):
        """Also when the recipe names no point of it. Its submodules are those of its recipe."""
        there = self.root / "fish.git"
        names = ("-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false")
        there.mkdir()
        (there / "Cargo.lock").write_text(LOCK, encoding="utf-8")
        for words in (("init", "--quiet"), ("add", "."), ("commit", "--quiet", "-m", "one")):
            subprocess.run(["git", "-C", str(there), *names, *words], check=True, capture_output=True)
        self.assertEqual(self.found(Source("fish", "git+https://fish.example/fish.git")), [LEFT])

    def test_a_program_without_rust_is_not_searched(self):
        """A list of libraries in its tests says nothing about what was built."""
        self.recipe("makedepends = meson\n")
        self.assertEqual(self.found(self.archive("mesa/Cargo.lock")), [])

    def test_a_recipe_that_fetches_unseen_is_named(self):
        """A word in a comment or in a list of packages fetches nothing."""
        self.recipe("", "makedepends=(\n  curl\n  npm\n)\n# curl https://x.example\nbuild() {\n  git submodule update\n  make # wget ftp://x\n  cargo fetch --locked\n}\n")
        self.assertEqual(needs.fetched_unseen(self.root), [])
        self.recipe("", "prepare() {\n  go mod download\n  curl -L https://x.example/a | tar x\n}\n")
        self.assertEqual(needs.fetched_unseen(self.root), ["curl", "go mod"])
        (self.root / "PKGBUILD").unlink()
        self.assertEqual(needs.fetched_unseen(self.root), [])
