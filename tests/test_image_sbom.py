"""The inventory beside an image names every package, where it is from and its licences."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/image-sbom.py"
sys.path.insert(0, str(SCRIPT.parent))
import licences  # noqa: E402


def package(name, version="1-1"):
    """One package in the manifest of mkosi."""
    return {"name": name, "version": version, "type": "pkg", "architecture": "x86_64_v3"}


def about(name, version="1-1", **more):
    """What pacman knows of it."""
    return {"name": name, "base": name, "version": version, "address": "https://example.org", "size": 7, "maker": "arch",
            "licences": ["MIT"], "what": "", "direct": True, "needs": [], "gives": [], **more}


class ImageInventoryTests(unittest.TestCase):
    """The program as the build calls it."""

    def write(self, packages, facts, archives=None):
        """Run it on two lists and the archives, and give its answer and the inventory."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        names = [folder / name for name in ("image.manifest", "packages.json", "image.cdx.json")]
        names[0].write_text(json.dumps({"manifest_version": 1, "packages": packages,
                                        "config": {"name": "beonux-v3", "version": "0.0.1"}}))
        names[1].write_text(json.dumps(facts))
        if archives is None:
            archives = {f"{one['name']}-{one['version']}-x86_64.pkg.tar.zst": one["name"] for one in packages}
        (folder / "cache/pkg").mkdir(parents=True)
        for name, text in archives.items():
            (folder / "cache/pkg" / name).write_text(text)
        done = subprocess.run([sys.executable, SCRIPT, *names, folder / "cache"], capture_output=True, text=True)
        return done, json.loads(names[2].read_text()) if names[2].exists() else None

    def test_these_facts_are_those_that_the_build_writes(self):
        """Field by field: a field that licences.py no longer writes stopped a finished image once."""
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        entry = root / "var/lib/pacman/local/a-1-1/desc"
        entry.parent.mkdir(parents=True)
        entry.write_text("%NAME%\na\n\n%VERSION%\n1-1\n\n%LICENSE%\nMIT\n\n")
        told, = licences.facts(root)
        self.assertEqual(told.keys(), about("a").keys())
        done, bom = self.write([package("a")], [told])
        self.assertEqual((done.stderr, bom["components"][0]["licenses"]), ("", [{"expression": "MIT"}]))

    def test_a_package_has_its_address_licence_and_size(self):
        """The address (purl) is what a program that looks for known faults needs."""
        done, bom = self.write([package("gtk4", "1:4.24+2-1")], [about("gtk4", "1:4.24+2-1", maker="cachyos")])
        self.assertEqual(done.stderr, "")
        self.assertEqual(bom["metadata"]["component"]["name"], "beonux-v3")
        part, = bom["components"]
        self.assertEqual(part["purl"], "pkg:alpm/cachyos/gtk4@1%3A4.24%2B2-1?arch=x86_64_v3")
        self.assertEqual(part["licenses"], [{"expression": "MIT"}])
        self.assertEqual(part["externalReferences"], [{"type": "website", "url": "https://example.org"}])
        self.assertIn({"name": "beonux:package:installed-size", "value": "7"}, part["properties"])

    def test_a_package_of_an_unknown_maker_has_no_address(self):
        """Its licences are names: SPDX does not know them all, and one of them is two in one."""
        said = ["MIT", "custom:x", "MIT OR ISC", "LicenseRef-x"]
        done, bom = self.write([package("a")], [about("a", maker="", address="", licences=said)])
        self.assertEqual(done.stderr, "")
        part, = bom["components"]
        self.assertFalse({"purl", "bom-ref", "externalReferences"} & part.keys())
        self.assertEqual(part["licenses"], [{"license": {"id": "MIT"}}, {"license": {"name": "custom:x"}},
                                            {"license": {"name": "MIT OR ISC"}}, {"license": {"name": "LicenseRef-x"}}])

    def test_each_package_has_the_digest_of_the_file_it_came_from(self):
        """A name that begins alike is another package, and a signature is no archive."""
        _, bom = self.write([package("gtk", "4-1")], [about("gtk", "4-1")], {
            "gtk-4-1-x86_64_v3.pkg.tar.zst": "gtk", "gtk-4-1-x86_64_v3.pkg.tar.zst.sig": "no", "gtk-4-1-docs-1-1-any.pkg.tar.zst": "docs"})
        part, = bom["components"]
        self.assertEqual(part["hashes"], [{"alg": "SHA-256", "content": hashlib.sha256(b"gtk").hexdigest()}])

    def test_a_package_without_its_archive_stops_the_inventory(self):
        """A part that nobody can check does not belong in a list for checking."""
        done, bom = self.write([package("a")], [about("a")], {"b-1-1-any.pkg.tar.zst": "b"})
        self.assertIn("No archive was found for a 1-1", done.stderr)
        self.assertIsNone(bom)

    def test_arm_and_pc_use_only_their_own_package_archive(self):
        """A shared cache can hold the same name and version for two different machines."""
        archives = {"tool-1-1-aarch64.pkg.tar.zst": "ARM", "tool-1-1-x86_64.pkg.tar.zst": "PC"}
        for arch, text in (("aarch64", "ARM"), ("x86_64_v3", "PC")):
            with self.subTest(arch=arch):
                item = dict(package("tool"), architecture=arch)
                done, bom = self.write([item], [about("tool")], archives)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(bom["components"][0]["hashes"], [{"alg": "SHA-256", "content": hashlib.sha256(text.encode()).hexdigest()}])
        done, bom = self.write([dict(package("tool"), architecture="aarch64")], [about("tool")],
                               {"tool-1-1-x86_64.pkg.tar.zst": "PC"})
        self.assertNotEqual(done.returncode, 0)
        self.assertIsNone(bom)

    def test_a_plain_pc_name_needs_an_unambiguous_feature_level(self):
        """A plain manifest entry may use a cache from one PC level; competing files need an exact match."""
        item = dict(package("tool"), architecture="x86_64")
        archives = {"tool-1-1-x86_64_v3.pkg.tar.zst": "v3", "tool-1-1-x86_64_v4.pkg.tar.zst": "v4"}
        done, bom = self.write([item], [about("tool")], archives)
        self.assertIn("Several PC architectures", done.stderr)
        self.assertIsNone(bom)
        archives["tool-1-1-x86_64.pkg.tar.zst"] = "pc"
        _, bom = self.write([item], [about("tool")], archives)
        self.assertEqual(bom["components"][0]["hashes"][0]["content"], hashlib.sha256(b"pc").hexdigest())

    def test_two_different_files_of_one_name_stop_the_inventory(self):
        """Nobody could say which one is in the image."""
        done, _ = self.write([package("a")], [about("a")], {"a-1-1-any.pkg.tar.zst": "one", "a-1-1-any.pkg.tar.xz": "two"})
        self.assertIn("Two different files are called a-1-1-any", done.stderr)

    def test_a_package_that_was_removed_later_is_not_listed(self):
        """The manifest says what is in the image."""
        _, bom = self.write([package("a")], [about("a"), about("sudo")])
        self.assertEqual([part["name"] for part in bom["components"]], ["a"])

    def test_a_package_that_nothing_is_known_of_stops_the_build(self):
        """An inventory that leaves something out is worse than none."""
        for packages, facts in (([], []), ([package("a")], []), ([package("a")], [about("a", "2-1")])):
            done, bom = self.write(packages, facts)
            self.assertNotEqual(done.returncode, 0)
            self.assertIsNone(bom)


if __name__ == "__main__":
    unittest.main()
