"""An image is built from the packages that this repository names, and from no others."""

import hashlib
import importlib.util
import io
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/frozen-packages.py"
SPEC = importlib.util.spec_from_file_location("frozen_packages", SCRIPT)
frozen = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(frozen)
CONF = """[options]
SigLevel    = Required DatabaseNever
Include = /etc/mkosi-local.conf

[fast]
Server = https://fast.example/$repo

[core]
Server = https://core.example/$repo

[empty]
Server = https://empty.example/$repo
"""


class FrozenTests(unittest.TestCase):
    """Two stores that both have `b`, in two builds, and a cache as a build leaves it."""

    def setUp(self):
        """The cache holds `a` and `b` of the fast store. The one of core is another build of `b`."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.cache, self.folder, self.list = self.root / "cache", self.root / "out", self.root / "packages.lock"
        (self.cache / "pkg").mkdir(parents=True)
        for name in ("a", "b"):
            (self.cache / f"pkg/{name}-1-1-x86_64.pkg.tar.zst").write_bytes(f"fast {name}".encode())
        (self.cache / "pkg/a-1-1-x86_64.pkg.tar.zst.sig").write_bytes(b"signature")
        # mkosi keeps its keys there too, and the tool for them has a file with the same end.
        (self.cache / "keyring").mkdir()
        (self.cache / "keyring/tofu.db").write_bytes(b"SQLite format 3\0" + bytes(4096))
        self.store("fast.db", {"a": b"fast a", "b": b"fast b", "c": b"fast c"})
        self.store("core.files", {"b": b"core b"})

    def store(self, name, packages, signed="%PGPSIG%\nc2lnbmVk\n"):
        """What a store says of its packages."""
        with tarfile.open(self.cache / name, "w:gz") as listing:
            for package, text in packages.items():
                said = f"%FILENAME%\n{package}-1-1-x86_64.pkg.tar.zst\n\n%SHA256SUM%\n{hashlib.sha256(text).hexdigest()}\n\n{signed}"
                for file, content in (("desc", said), ("files", "%FILES%\nusr/\n")):
                    about = tarfile.TarInfo(f"{package}-1-1/{file}")
                    about.size = len(content)
                    listing.addfile(about, io.BytesIO(content.encode()))

    def keep(self):
        """Freeze the cache."""
        return frozen.main(["keep", str(self.folder), str(self.list), str(self.cache)])

    def test_only_the_packages_of_a_build_are_kept_with_their_signatures(self):
        """From the store that they came from: the other one has another file under the same name."""
        self.assertIsNone(self.keep())
        names = [line.split()[1] for line in self.list.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(names, ["fast/a-1-1-x86_64.pkg.tar.zst", "fast/b-1-1-x86_64.pkg.tar.zst", "fast/fast.db"])
        with tarfile.open(self.folder / "fast/fast.db") as listing:
            self.assertEqual(listing.getnames(), ["a-1-1/desc", "b-1-1/desc"])
            self.assertIn(b"%PGPSIG%\nc2lnbmVk", listing.extractfile("a-1-1/desc").read())
        self.assertIsNone(frozen.main(["check", str(self.folder), str(self.list)]))

    def test_freezing_twice_gives_the_same_list(self):
        """Otherwise nobody could tell a change from a second run."""
        self.keep()
        first = self.list.read_text(encoding="utf-8")
        self.keep()
        self.assertEqual(self.list.read_text(encoding="utf-8"), first)

    def test_a_package_that_no_store_knows_stops_it(self):
        """Also an empty cache, which would freeze nothing."""
        (self.cache / "pkg/x-1-1-x86_64.pkg.tar.zst").write_bytes(b"from nowhere")
        self.assertEqual(self.keep(), "No store knows these packages: x-1-1-x86_64.pkg.tar.zst")
        self.assertEqual(frozen.keep(self.folder, self.list, self.root / "none"), "No store knows these packages: there are none")

    def test_a_changed_a_missing_and_a_new_file_are_named(self):
        """Nothing is built from them."""
        self.keep()
        (self.folder / "fast/a-1-1-x86_64.pkg.tar.zst").write_bytes(b"changed")
        (self.folder / "fast/b-1-1-x86_64.pkg.tar.zst").unlink()
        (self.folder / "fast/new").write_bytes(b"new")
        said = frozen.main(["check", str(self.folder), str(self.list)])
        for name in ("fast/a-1-1", "fast/b-1-1", "fast/new"):
            self.assertIn(name, said)
        self.list.write_text("# nothing\n", encoding="utf-8")
        self.assertIn("Not the packages", frozen.main(["check", str(self.root / "none"), str(self.list)]))

    def test_pacman_asks_nobody_else(self):
        """The order and the demand for signatures stay. A store without a package is gone."""
        conf = self.root / "pacman.conf"
        conf.write_text(CONF, encoding="utf-8")
        self.keep()
        # Found by the session beonux-qr: a folder that the list does not name became a store of pacman.
        (self.folder / "core").mkdir()
        (self.folder / "empty").symlink_to(self.cache, target_is_directory=True)
        self.assertIsNone(frozen.main(["config", str(self.folder), str(self.list), str(conf), "http://127.0.0.1:8"]))
        said = conf.read_text(encoding="utf-8")
        self.assertTrue(said.startswith(CONF.split("[fast]", maxsplit=1)[0]))
        self.assertEqual([line for line in said.splitlines() if line.startswith("Server")],
                         ["Server = http://127.0.0.1:8/fast"])
        # pacman asks for this file, although the list has the same signature. Image 9d16701 was not built without it.
        self.assertEqual((self.folder / "fast/a-1-1-x86_64.pkg.tar.zst.sig").read_bytes(), b"signed")

    def test_a_signature_that_the_list_leaves_out_comes_as_its_file(self):
        """CachyOS has five such packages in the image. Without the file, nothing is kept."""
        self.store("fast.db", {"a": b"fast a", "b": b"fast b"}, signed="")
        self.assertEqual(self.keep(), "These signatures are missing: b-1-1-x86_64.pkg.tar.zst.sig")
        (self.cache / "pkg/b-1-1-x86_64.pkg.tar.zst.sig").write_bytes(b"signature")
        self.assertIsNone(self.keep())
        self.assertIn("  fast/b-1-1-x86_64.pkg.tar.zst.sig\n", self.list.read_text(encoding="utf-8"))
        self.assertIsNone(frozen.main(["check", str(self.folder), str(self.list)]))
        conf = self.root / "pacman.conf"
        conf.write_text(CONF, encoding="utf-8")
        self.assertIsNone(frozen.main(["config", str(self.folder), str(self.list), str(conf), "http://127.0.0.1:8"]))

    def test_a_name_that_leaves_the_store_is_refused(self):
        """The list comes from a server, and its names become files here."""
        self.store("fast.db", {"../../a": b"a"})
        with self.assertRaises(TypeError):
            self.keep()

    def test_a_package_without_a_signature_stops_it(self):
        """It says so before pacman does, and by name."""
        self.keep()
        frozen.write_list(self.folder / "fast/fast.db", [("a-1-1/desc", b"%FILENAME%\na-1-1-x86_64.pkg.tar.zst\n")])
        said = frozen.main(["config", str(self.folder), str(self.list), str(self.root / "none"), "http://127.0.0.1:8"])
        self.assertEqual(said, "Nobody signed these packages: a-1-1-x86_64.pkg.tar.zst")

    def test_a_link_or_a_pipe_is_no_package(self):
        """A store outside of the folder, a link to the very same file, and a pipe: each is named."""
        self.keep()
        package = self.folder / "fast/a-1-1-x86_64.pkg.tar.zst"
        (self.folder / "core").symlink_to(self.cache, target_is_directory=True)
        os.mkfifo(self.folder / "pipe")
        package.rename(self.root / "same")
        package.symlink_to(self.root / "same")
        said = frozen.main(["check", str(self.folder), str(self.list)])
        for name in ("core", "pipe", "fast/a-1-1-x86_64.pkg.tar.zst"):
            self.assertIn(name, said)

    def test_a_folder_that_does_not_open_is_named(self):
        """What lies in it would stay unseen."""
        self.keep()
        closed = self.folder / "fast/closed"
        closed.mkdir()
        with mock.patch.object(frozen.os, "access", side_effect=lambda path, _: path != closed):
            self.assertIn("fast/closed", frozen.main(["check", str(self.folder), str(self.list)]))

    def test_a_folder_in_use_is_not_written_down(self):
        """What an earlier run left there would stand in the list."""
        self.assertIsNone(self.keep())
        self.assertIn("is not empty", self.keep())

    def pack(self, archive, state):
        """Build the small package bundle as tar does in the image job."""
        with tarfile.open(archive, "w") as bundle:
            for path in self.folder.rglob("*"):
                name = f"stores/{path.relative_to(self.folder)}"
                if path.name == "fast.db" and state == "missing":
                    continue
                if path.name == "fast.db" and state == "changed":
                    path = self.list
                bundle.add(path, name, recursive=False)
            if state == "extra":
                bundle.add(self.list, "stores/fast/unused")

    def test_only_a_complete_locked_archive_becomes_a_store(self):
        """The files, their names and the hashes all come from the repository lock."""
        self.assertIsNone(self.keep())
        archive, result = self.root / "packages.tar", self.root / "installed"
        for state in ("changed", "missing", "extra"):
            with self.subTest(state=state):
                self.pack(archive, state)
                self.assertIsNotNone(frozen.unpack(archive, result, self.list))
                self.assertFalse(result.exists())
        self.pack(archive, "complete")
        self.assertIsNone(frozen.main(["unpack", str(archive), str(result), str(self.list)]))
        self.assertIsNone(frozen.check(result, self.list))
        self.assertIn("already exists", frozen.unpack(archive, result, self.list))
        self.list.write_text("malformed entry\n", encoding="utf-8")
        self.assertIn("Unexpected package path", frozen.unpack(archive, self.root / "unused", self.list))

    def test_no_name_of_a_package_reaches_github(self):
        """It refuses a file with a colon in its name, and a package with an epoch has one. So all go in one file."""
        build = (SCRIPT.parents[1] / ".github/workflows/build-release.yml").read_text(encoding="utf-8")
        taken = build.partition("      - name: Upload the packages that went into it\n")[2].split("name: packages-of-${{ matrix.profile }}\n")[1].split("if-no-files-found")[0]
        self.assertEqual(taken.split(), ["path:", "|", "build/frozen/packages.tar", "build/frozen/packages.lock"])
        self.assertIn("tar --remove-files -cf build/frozen/packages.tar -C build/frozen stores\n", build)
        self.assertIn('run-id: ${{ steps.frozen.outputs.run }}', build)
        self.assertIn('path: ${{ runner.temp }}/frozen', build)
        self.assertIn('scripts/frozen-packages.py unpack "$RUNNER_TEMP/frozen/packages.tar" "$RUNNER_TEMP/frozen/stores" "$LOCK"', build)

    def test_the_freezer_says_how_it_is_used(self):
        """Without words it does nothing."""
        done = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 1)
        self.assertIn("usage: frozen-packages.py", done.stderr)


if __name__ == "__main__":
    unittest.main()
