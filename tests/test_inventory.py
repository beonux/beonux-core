# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""The list of what Beonux is made of, and the words that a person searches it by."""
import contextlib
import importlib.util
import io
import json
import re
import runpy
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("inventory", ROOT / "scripts/inventory.py")
inventory = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inventory)
WORDS = tomllib.loads((ROOT / "parts.toml").read_text(encoding="utf-8"))
ABOUT = {"kind": "app", "what": "Plays.", "what_fr": "Joue.", "why": "Songs play.", "words": "music",
         "name_fr": "Lecteur audio", "language": "Rust",
         "name": "Audio Player"}


def package(name, **more):
    """What licences.py knows of a package."""
    return {"name": name, "version": "1-1", "address": "https://example.org", "size": 7, "maker": "arch", "licences": ["MIT"],
            "what": "Does it", "direct": False, "needs": [], "gives": [], **more}


def asked_for():
    """Every package that a file of mkosi names."""
    found = set()
    for file in (ROOT / "mkosi.conf", *ROOT.glob("mkosi.conf.d/*.conf"), *ROOT.glob("mkosi.profiles/*/mkosi.conf")):
        for block in re.findall(r"(?m)^Packages=\n((?:[ \t]+.*\n|\n)*)", file.read_text(encoding="utf-8")):
            found |= {line.strip().removeprefix("core/") for line in block.splitlines() if line.strip() and "#" not in line}
    return found


class InventoryTests(unittest.TestCase):
    """The program as the build calls it."""

    def made(self, packages, libraries=(), rows=()):
        """Write the three lists of a build, and give the inventory."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (folder / "packages.json").write_text(json.dumps(packages), encoding="utf-8")
        (folder / "libraries.json").write_text(json.dumps(list(libraries)), encoding="utf-8")
        lines = [f"package\t{one['name']}\t1-1\tMIT\thttps://example.org\t\tspdx/MIT.txt" for one in packages]
        (folder / "attributions.tsv").write_text("\n".join([*lines, *rows]) + "\n", encoding="utf-8")
        words = ["inventory.py", str(folder), "0.0.1", "2026-12-31", str(folder / "out.json")]
        with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(sys, "argv", words):
            runpy.run_path(str(ROOT / "scripts/inventory.py"), run_name="__main__")
        return json.loads((folder / "out.json").read_text(encoding="utf-8"))

    def test_the_head_says_which_form_and_which_system_it_is(self):
        """An older page refuses a newer form."""
        told = self.made([package("glibc")])
        self.assertEqual({key: told[key] for key in ("format", "version", "date", "count")},
                         {"format": 1, "version": "0.0.1", "date": "2026-12-31", "count": 1})

    def test_a_part_that_we_ask_for_has_our_words(self):
        """In each language that is there, with the name that people see."""
        part = inventory.of_package(package("beonux-music", maker="beonux"), ABOUT, {"b", "a"}, ["x.txt"])
        self.assertEqual(part["id"], "package/beonux-music")
        self.assertEqual((part["name"], part["kind"], part["ours"], part["direct"]), ("Audio Player", "app", True, True))
        self.assertEqual((part["what"], part["why"], part["words"]),
                         ({"en": "Plays.", "fr": "Joue."}, {"en": "Songs play."}, {"en": "music"}))
        self.assertEqual(part["names"], {"en": "Audio Player", "fr": "Lecteur audio"})
        self.assertEqual((part["needed_by"], part["texts"], part["language"]), (["a", "b"], ["x.txt"], "Rust"))
        self.assertEqual(part["package"], "https://github.com/beonux/beonux-core/tree/main/packages/beonux-music")

    def test_a_licence_counts_as_known_when_spdx_has_every_name(self):
        """As the format says. It does not matter whether the text is ours or of the project."""
        for licence, known in (("Zlib", True), ("BSD-3-Clause AND (MIT OR Apache-2.0)", True), ("BSD", False), ("MIT AND BSD", False),
                               ("custom:zlib/libpng", False), ("MIT AND LicenseRef-WHENCE", False), ("", False)):
            with self.subTest(licence=licence):
                self.assertEqual(inventory.of_package(package("a", licences=[licence]), {}, (), [])["licence_known"], known)

    def test_a_library_from_our_own_page_is_ours(self):
        """The website shows pages only for what we wrote."""
        library = {"name": "a", "version": "1", "licence": "MIT", "by": "", "what": "", "inside": ["b"], "texts": []}
        for address, ours in (("https://github.com/sebastienrousseau/petitcarnets", True), ("https://github.com/duxlabs-dev/dux-go", False)):
            self.assertEqual(inventory.of_library({**library, "address": address}, {})["ours"], ours)

    def test_a_part_that_another_one_brings_has_its_own_sentence(self):
        """And neither a reason nor words of ours."""
        part, = self.made([package("libfoo", maker="")])["parts"]
        self.assertEqual((part["what"], part["direct"], part["kind"]), ({"en": "Does it"}, False, "library"))
        self.assertFalse({"why", "words", "package", "language"} & part.keys())

    def test_each_part_knows_who_needs_it(self):
        """By its name or by something it gives, and never itself."""
        parts = self.made([package("app", needs=["libssl.so", "glibc"]), package("glibc"),
                           package("openssl", needs=["glibc", "libssl.so"], gives=["libssl.so"])])["parts"]
        self.assertEqual({part["name"]: part["needed_by"] for part in parts},
                         {"app": [], "glibc": ["app", "openssl"], "openssl": ["app"]})

    def test_all_licences_of_a_package_make_one_expression(self):
        """A choice inside a longer list needs brackets."""
        self.assertEqual(inventory.one_licence(["MIT OR ISC"]), "MIT OR ISC")
        self.assertEqual(inventory.one_licence(["MIT OR ISC", "Zlib"]), "(MIT OR ISC) AND Zlib")

    def test_the_kind_follows_from_the_name(self):
        """Where nobody described the part."""
        told = {name: inventory.kind_of(name) for name in ("intel-ucode", "gsfonts", "vulkan-icd-loader", "zlib")}
        self.assertEqual(told, {"intel-ucode": "firmware", "gsfonts": "font", "vulkan-icd-loader": "driver", "zlib": "library"})

    def test_a_library_names_the_programs_that_hold_it(self):
        """With its page at the store of its language. The language itself has none."""
        library = {"name": "toml", "version": "1", "licence": "MIT", "address": "https://t", "by": "Tom", "texts": [],
                   "what": "Reads TOML", "inside": ["b", "a"]}
        go = {**library, "name": "Go", "address": "https://go.dev", "what": ""}
        rust, golang = (inventory.of_library(one, {}) for one in (library, go))
        self.assertEqual((rust["id"], rust["inside"], rust["language"], rust["package"], rust["what"]),
                         ("library/toml/1", ["a", "b"], "Rust", "https://crates.io/crates/toml", {"en": "Reads TOML"}))
        self.assertEqual((golang["language"], golang["what"], "package" in golang), ("Go", {}, False))

    def test_a_wallpaper_names_its_photographer(self):
        """In both languages."""
        row = "picture\tBoat\t\tCC0-1.0\thttps://example.org/boat\tTeddy Kelley\tspdx/CC0-1.0.txt"
        part = self.made([], rows=[row])["parts"][0]
        self.assertEqual((part["id"], part["maker"], part["what"]["fr"]),
                         ("picture/Boat", "Teddy Kelley", "Un fond d’écran de Teddy Kelley"))

    def test_the_picture_of_the_quote_is_no_wallpaper(self):
        """Its words say where a person sees it, and its name is the one that licences.py writes."""
        row = f"picture\t{inventory.QUOTED}\t\tUnsplash License\thttps://example.org/fog\tVitalis Hirschmann\tfog.txt"
        part = self.made([], rows=[row])["parts"][0]
        self.assertEqual(part["what"], {"en": "The picture of the quote, by Vitalis Hirschmann",
                                        "fr": "L’image de la citation, par Vitalis Hirschmann"})
        self.assertIn(f'QUOTED = "{inventory.QUOTED}"\n', (ROOT / "scripts/licences.py").read_text(encoding="utf-8"))

    def test_a_part_without_words_stops_the_build(self):
        """All gaps are named at once."""
        with self.assertRaisesRegex(SystemExit, "beonux-new: ours, and not in parts.toml"):
            self.made([package("beonux-new", maker="beonux")])
        self.assertEqual(list(inventory.faults([], {"a": {"kind": "thing", "what": "x", "why": "y", "what_fr": "x", "why_fr": "y", "words_fr": "z"}})),
                         ["a: no words", "a: kind is one of " + ", ".join(inventory.KINDS)])


class WordsTests(unittest.TestCase):
    """parts.toml, which a person reads."""

    def test_every_package_that_we_ask_for_is_explained(self):
        """And nothing is explained that we do not ask for. A library names the program that it is inside."""
        self.assertEqual(sorted(name for name, about in WORDS.items() if "inside" not in about), sorted(asked_for()))
        self.assertLessEqual({about["inside"] for about in WORDS.values() if "inside" in about}, set(asked_for()))

    def test_a_library_can_have_a_sentence_of_ours(self):
        """Its own makers write for programmers, and in English."""
        library = {"name": "petitcarnets", "version": "1", "what": "Elm architecture", "licence": "MIT", "address": "https://example.org",
                   "by": "Somebody", "inside": ["beonux-dotfiles"], "texts": []}
        part = inventory.of_library(library, WORDS["petitcarnets"])
        self.assertEqual((part["what"]["fr"], part["why"]["en"]), (WORDS["petitcarnets"]["what_fr"], WORDS["petitcarnets"]["why"]))
        self.assertEqual(inventory.of_library(library, {})["what"], {"en": "Elm architecture"})

    def test_each_explanation_is_one_short_sentence(self):
        """It has to be read on a small screen."""
        self.assertEqual(list(inventory.faults([], WORDS)), [])
        for name, about in WORDS.items():
            self.assertEqual("name" in about, "name_fr" in about, name)
            for field in ("what", "why", "what_fr", "why_fr"):
                self.assertRegex(about[field], r"^\w.*[^.]\.$", f"{name}: {field}")
                self.assertLessEqual(len(about[field]), 130, f"{name}: {field}")


if __name__ == "__main__":
    unittest.main()
