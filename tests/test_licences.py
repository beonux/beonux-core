"""Everything in the image has a licence whose text a person can read there."""

import contextlib
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/licences.py"
SPEC = importlib.util.spec_from_file_location("licences", SCRIPT)
licences = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(licences)

WALLPAPERS = """
our_licence = "CC0-1.0"
[wallpapers.boat]
title = "Boat"
photo = "Dog Adventures"
author = "Teddy Kelley"
address = "https://example.org/boat"
licence = "CC0-1.0"
[wallpapers.gold]
title = "Golden light"
source = "Drawn by our own program"
author = "Ada"
[wallpapers.jetty]
title = "Jetty"
author = "Nobody, as it is not in the image"
"""


def crate(name, source="registry", licence="MIT", folder="/none"):
    """One package as `cargo metadata` tells of it."""
    return {"id": name, "name": name, "version": "1.0", "source": source, "license": licence, "repository": None,
            "authors": ["Ada <ada@example.org>", "Bob"], "manifest_path": f"{folder}/Cargo.toml"}


def need(name, kind=None):
    """One package that another one needs, in the way that `cargo metadata` tells it."""
    return {"pkg": name, "dep_kinds": [{"kind": kind}]}


class Licences(unittest.TestCase):
    """The lists of our programs, and the one of a small made-up image."""

    def setUp(self):
        """An image with the common texts and the wallpapers."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.texts = self.root / "usr/share/licenses"
        for name in ("MIT", "GPL-3.0-only", "LGPL-3.0-only", "exceptions/Linux-syscall-note"):
            self.write(f"spdx/{name}.txt", name)
        self.write("beonux-wallpapers/wallpapers.toml", WALLPAPERS)
        pictures = self.root / "usr/share/beonux/wallpapers"
        pictures.mkdir(parents=True)
        for name in ("boat", "gold"):
            (pictures / f"{name}-dark.jpg").touch()

    def write(self, name, words):
        """A file among the licences."""
        path = self.texts / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(words, encoding="utf-8")

    def package(self, name, *names):
        """An installed package with these licences."""
        folder = self.root / f"var/lib/pacman/local/{name}-1"
        folder.mkdir(parents=True)
        said = "%LICENSE%\n" + "\n".join(names) + "\n\n" if names else ""
        (folder / "desc").write_text(f"%NAME%\n{name}\n\n%VERSION%\n1-1\n\n%URL%\nhttps://example.org\n\n{said}")

    def image(self):
        """The list of the image, as rows of fields."""
        with contextlib.redirect_stdout(io.StringIO()):
            licences.main(["image", str(self.root)])
        listing = (self.root / "usr/share/beonux/attributions.tsv").read_text(encoding="utf-8")
        return [line.split("\t") for line in listing.splitlines()]

    def test_the_protobuf_library_of_the_arm_image_has_its_text(self):
        """The second build for ARM ended here: the package names BSD-3-Clause and brings no text."""
        self.package("python-protobuf", "BSD-3-Clause")
        self.assertEqual(self.image()[0][6], "python-protobuf/python-protobuf.txt")

    def test_a_text_that_is_a_link_becomes_the_text(self):
        """xz and systemd link to their manuals, which the image leaves out."""
        self.package("xz", "custom")
        manual = self.root / "usr/share/doc/xz"
        manual.mkdir(parents=True)
        for name in ("COPYING", "COPYING.0BSD"):
            (manual / name).write_text(name, encoding="utf-8")
        own = self.texts / "xz"
        own.mkdir()
        (own / "COPYING").symlink_to("/usr/share/doc/xz/COPYING")
        (own / "COPYING.0BSD").symlink_to("../../doc/xz/COPYING.0BSD")
        (own / "LOST").symlink_to("/usr/share/doc/xz/LOST")
        self.assertEqual(self.image()[0][6], "xz/COPYING xz/COPYING.0BSD")
        self.assertFalse((own / "COPYING").is_symlink())
        self.assertEqual((own / "COPYING.0BSD").read_text(encoding="utf-8"), "COPYING.0BSD")

    def test_the_gpl_is_known_by_its_title(self):
        """A library inside the desktop's program has it, and says so only in its text."""
        text = self.root / "LICENSE"
        text.write_text("   GNU GENERAL PUBLIC LICENSE\n   Version 3, 29 June 2007\n", encoding="utf-8")
        self.assertEqual(licences.said_by([text]), "GPL-3.0-only")

    def test_a_person_reads_names_that_say_something(self):
        """Today's names, no offer that Beonux does not take, and a word in place of "custom"."""
        for licences_of, wanted in ((["GPL3", "BSD", "custom"], "GPL-3.0-only, BSD, See the licence text"),
                                    (["custom:none"], "See the licence text"),
                                    (["LicenseRef-None", "LicenseRef-custom"], "See the licence text"),
                                    (["LGPL-3.0-only", "LicenseRef-Qt-Commercial"], "LGPL-3.0-only"),
                                    (["LicenseRef-Beonux-Icons"], "LicenseRef-Beonux-Icons")):
            self.assertEqual(licences.shown(licences_of), wanted)

    def test_a_package_comes_with_its_own_texts(self):
        """Its patches and the lists of its libraries are no licences."""
        self.package("greetd", "GPL-3.0-only")
        for name in ("LICENSE", "deep/NOTICE", "a.patch", "parts.tsv", "texts/0.txt"):
            self.write(f"greetd/{name}", "")
        self.assertEqual(self.image()[0], ["package", "greetd", "1-1", "GPL-3.0-only", "https://example.org", "",
                                           "greetd/LICENSE greetd/deep/NOTICE spdx/GPL-3.0-only.txt"])

    def test_a_list_of_authors_is_no_licence(self):
        """The GPL and others like it are the same text everywhere, so the line leads to it. The MIT licence names people."""
        for name, licence in (("gdbm", "GPL3"), ("small", "MIT"), ("lost", "GPL-2.0-or-later")):
            self.package(name, licence)
            self.write(f"{name}/AUTHORS", "somebody")
        lost = []
        lines = [line.split("\t") for line in licences.packages(self.root, lost)]
        self.assertEqual({line[1]: line[6] for line in lines},
                         {"gdbm": "gdbm/AUTHORS spdx/GPL-3.0-only.txt", "small": "small/AUTHORS"})
        self.assertEqual(lost, ["lost: no text for GPL-2.0-or-later"])

    def test_a_package_without_texts_gets_the_common_ones(self):
        """Old names and combined ones too. The LGPL comes with the GPL that it adds to."""
        self.package("a", "GPL3 WITH Linux-syscall-note", "MIT")
        self.package("b", "LGPL-3.0-only", "LicenseRef-Qt-Commercial")
        rows = self.image()
        self.assertEqual(rows[0][6], "spdx/GPL-3.0-only.txt spdx/exceptions/Linux-syscall-note.txt spdx/MIT.txt")
        self.assertEqual(rows[1][6], "spdx/LGPL-3.0-only.txt spdx/GPL-3.0-only.txt")

    def test_the_inventory_hears_who_built_a_package(self):
        """Our own by its recipe, the others by the person who packed them."""
        for name, packager in (("beonux-ctl", "Unknown Packager"), ("glibc", "CachyOS <admin@cachyos.org>"),
                               ("acl", "Ada <ada@archlinux.org>"), ("x", "Somebody")):
            self.package(name, "MIT")
            with (self.root / f"var/lib/pacman/local/{name}-1/desc").open("a", encoding="utf-8") as file:
                file.write(f"%PACKAGER%\n{packager}\n\n%SIZE%\n42\n\n")
        out = self.root / "packages.json"
        with contextlib.redirect_stdout(io.StringIO()):
            licences.main(["image", str(self.root), str(out)])
        told = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual({part["name"]: part["maker"] for part in told},
                         {"beonux-ctl": "beonux", "glibc": "cachyos", "acl": "arch", "x": ""})
        self.assertEqual(told[0], {"name": "acl", "base": "acl", "version": "1-1", "address": "https://example.org", "size": 42,
                                   "maker": "arch", "licences": ["MIT"], "what": "", "direct": True,
                                   "needs": [], "gives": []})
        self.assertEqual(json.loads((self.root / "libraries.json").read_text(encoding="utf-8")), [])

    def test_the_inventory_hears_what_a_package_needs(self):
        """Without the versions behind the names, and whether we asked for it."""
        self.package("a", "MIT")
        with (self.root / "var/lib/pacman/local/a-1/desc").open("a", encoding="utf-8") as file:
            file.write("%DESC%\nDoes it\n\n%REASON%\n1\n\n%DEPENDS%\nglibc>=2.40\nlibssl.so=3-64\n\n%PROVIDES%\nliba.so=1-64\n\n")
        told, = licences.facts(self.root)
        self.assertEqual({key: told[key] for key in ("what", "direct", "needs", "gives")},
                         {"what": "Does it", "direct": False, "needs": ["glibc", "libssl.so"], "gives": ["liba.so"]})

    def test_the_inventory_hears_todays_name_of_a_licence(self):
        """And only the offers that Beonux takes."""
        self.package("a", "GPL3", "MIT OR Unheard-1.0", "LicenseRef-Qt-Commercial")
        told, = licences.facts(self.root)
        self.assertEqual(told["licences"], ["GPL-3.0-only", "MIT OR Unheard-1.0"])

    def test_a_licence_that_the_package_brings_is_listed_once(self):
        """System Settings would show the same text twice."""
        self.package("a", "GPL-3.0-only")
        self.write("a/GPL-3.0-only.txt", "the GPL")
        self.assertEqual(self.image()[0][6], "a/GPL-3.0-only.txt")

    def test_a_text_that_lies_only_with_the_manual_is_kept(self):
        """The image leaves the manuals out."""
        self.package("acl", "Strange")
        manual = self.root / "usr/share/doc/acl"
        manual.mkdir(parents=True)
        for name in ("COPYING", "README"):
            (manual / name).write_text(name)
        self.assertEqual(self.image()[0][6], "acl/COPYING")

    def test_a_text_that_a_project_forgot_comes_from_this_repository(self):
        """Fish names four licences, and its package has no text."""
        self.package("fish", "GPL-2.0-only AND ISC")
        self.write("spdx/GPL-2.0-only.txt", "the GPL")
        self.assertEqual(self.image()[0][6], "fish/fish.txt spdx/GPL-2.0-only.txt")

    def test_an_image_with_a_missing_text_is_refused(self):
        """Every fault is told at once, and there is no list."""
        self.package("a", "Unheard-1.0")
        self.package("b")
        self.write("beonux-shell/parts.tsv", "left\t1\t\thttps://l\t\t0.txt\nright\t2\tMIT\thttps://r\t\t\n")
        done = subprocess.run([sys.executable, SCRIPT, "image", self.root], capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)
        for fault in ("a: no text for Unheard-1.0", "b: no text for its licence, and no licence",
                      "left in beonux-shell: no licence", "right in beonux-shell: no text"):
            self.assertIn(fault, done.stderr)
        self.assertFalse((self.root / "usr/share/beonux/attributions.tsv").exists())

    def test_libraries_and_wallpapers_are_listed_once(self):
        """A library in two of our programs is one line."""
        for name in ("beonux-shell", "dux-greeter"):
            self.write(f"{name}/parts.tsv", "toml\t1\tMIT\thttps://t\tTom\t0.txt\n")
        self.assertEqual(self.image(), [
            ["library", "toml", "1", "MIT", "https://t", "Tom", "beonux-shell/texts/0.txt"],
            ["picture", "Boat", "", "CC0-1.0", "https://example.org/boat", "Teddy Kelley", "spdx/CC0-1.0.txt"],
            ["picture", "Golden light", "", "CC0-1.0", "https://github.com/beonux/beonux-wallpapers", "Ada",
             "spdx/CC0-1.0.txt"],
        ])

    def test_a_library_names_every_program_that_holds_it(self):
        """One list was written before the sentence about each library, and has six fields."""
        self.write("beonux-shell/parts.tsv", "toml\t1\tMIT\thttps://t\tTom\t0.txt\n")
        self.write("dux-greeter/parts.tsv", "toml\t1\tMIT\thttps://t\tTom\t0.txt\tReads TOML\n")
        told, = licences.libraries(self.root)
        self.assertEqual((told["inside"], told["what"]), (["beonux-shell", "dux-greeter"], "Reads TOML"))

    def test_a_wallpaper_without_a_name_stops_the_image(self):
        """Image 193 stopped here with a word of Python and no reason."""
        self.write("beonux-wallpapers/wallpapers.toml", WALLPAPERS.replace('author = "Teddy Kelley"\n', ""))
        with self.assertRaisesRegex(licences.Missing, "Boat in beonux-wallpapers: nobody is named"):
            self.image()

    def test_the_photograph_of_the_wiser_one_names_who_took_it(self):
        """Only where the shell brings it."""
        self.assertNotIn("Vitalis Hirschmann", str(list(licences.pictures(self.root, []))))
        self.write(licences.PHOTO, "Unsplash License")
        shown = str(list(licences.pictures(self.root, []))[-1])
        for said in ("Vitalis Hirschmann", "Unsplash License", "4ErRQkRiOv4", licences.PHOTO):
            self.assertIn(said, shown)

    def test_only_libraries_that_are_in_the_program_count(self):
        """Not ours, and not those that only build it or test it."""
        metadata = {
            "packages": [crate("app", None), crate("used"), crate("below"), crate("builds"), crate("tests"),
                         crate("ours", "git+https://github.com/beonux/beonux-decisions")],
            "workspace_members": ["app"],
            "resolve": {"nodes": [
                {"id": "app", "deps": [need("used"), need("ours"), need("builds", "build"), need("tests", "dev")]},
                {"id": "used", "deps": [need("below")]}, {"id": "below", "deps": [need("used")]},
                {"id": "ours", "deps": []}, {"id": "builds", "deps": []}, {"id": "tests", "deps": []},
            ]},
        }
        self.assertEqual([package["name"] for package in licences.crates(metadata)], ["below", "used"])

    def test_one_program_of_many_is_counted_alone(self):
        """The guard comes from a workspace with a gateway that Beonux does not have."""
        metadata = {
            "packages": [crate("guard", None), crate("gateway", None), crate("used"), crate("other")],
            "workspace_members": ["guard", "gateway"],
            "resolve": {"nodes": [{"id": "guard", "deps": [need("used")]}, {"id": "gateway", "deps": [need("other")]},
                                  {"id": "used", "deps": []}, {"id": "other", "deps": []}]},
        }
        self.assertEqual([package["name"] for package in licences.crates(metadata, "guard")], ["used"])
        with self.assertRaisesRegex(licences.Missing, "nobody: there is no such program"):
            licences.crates(metadata, "nobody")

    def test_the_list_of_a_rust_program_has_each_text_once(self):
        """Two libraries with the same words share one file."""
        for name in ("left", "right"):
            folder = self.root / name
            folder.mkdir()
            (folder / "LICENSE-MIT").write_text("Permission is hereby granted, free of charge")
        packages = [crate("app", None), crate("left", licence="MIT/Apache-2.0", folder=self.root / "left"),
                    crate("right", licence=None, folder=self.root / "right")]
        told = json.dumps({
            "packages": packages, "workspace_members": ["app"],
            "resolve": {"nodes": [{"id": "app", "deps": [need("left"), need("right")]}, {"id": "left", "deps": []},
                                  {"id": "right", "deps": []}]},
        })
        out = self.root / "out"
        answers = [mock.Mock(stdout="rustc 1.98.0 (abc 2026-11-01)\nhost: aarch64-unknown-linux-gnu\nrelease: 1.98.0\n"), mock.Mock(stdout=told)]
        with mock.patch.object(licences.subprocess, "run", side_effect=answers) as run, \
                contextlib.redirect_stdout(io.StringIO()):
            licences.main(["rust", str(self.root), str(out)])
        # The image for ARM has the libraries of ARM.
        self.assertIn("--filter-platform=aarch64-unknown-linux-gnu", run.call_args.args[0])
        rows = [line.split("\t") for line in (out / "parts.tsv").read_text().splitlines()]
        self.assertEqual([row[:5] for row in rows], [
            ["Rust", "1.98.0", "MIT OR Apache-2.0", "https://www.rust-lang.org", ""],
            ["left", "1.0", "MIT OR Apache-2.0", "https://crates.io/crates/left", "Ada, Bob"],
            ["right", "1.0", "MIT", "https://crates.io/crates/right", "Ada, Bob"],
        ])
        self.assertEqual({row[5] for row in rows}, {path.name for path in (out / "texts").iterdir()})
        self.assertEqual(rows[1][5], rows[2][5])

    def test_a_program_with_a_library_without_a_text_is_not_packaged(self):
        """The build of image 196 ended with this gap after everything else was done."""
        rows = {"rust": lambda *_: iter([licences.row("a", "1", "MIT", "", "", "0.txt"), licences.row("b", "2", "MIT", "", "", "")])}
        with mock.patch.multiple(licences, **rows), self.assertRaisesRegex(licences.Missing, "^b$"):
            licences.main(["rust", ".", str(self.root)])
        self.assertFalse((self.root / "parts.tsv").exists())

    def test_the_list_of_a_go_program_has_the_language_too(self):
        """Its own library is in every program."""
        for name, words in (("go", "Redistribution and use. Neither the name of Google"), ("toml", "Nothing known")):
            (self.root / name).mkdir()
            (self.root / name / "LICENSE").write_text(words)
        answers = [mock.Mock(stdout=f"\nexample.org/toml\tv1.5\t{self.root}/toml\n\n"),
                   mock.Mock(stdout=f"{self.root}/go\ngo1.27.4\n")]
        with mock.patch.object(licences.subprocess, "run", side_effect=answers):
            rows = [line.split("\t") for line in licences.go(self.root, self.root / "out")]
        self.assertEqual([row[:4] for row in rows], [
            ["Go", "1.27.4", "BSD-3-Clause", "https://go.dev"],
            ["example.org/toml", "v1.5", "", "https://pkg.go.dev/example.org/toml"],
        ])

    def test_texts_in_a_folder_and_forgotten_ones_are_found(self):
        """A library has them in LICENSES, and another one only here."""
        (self.root / "lib/LICENSES").mkdir(parents=True)
        (self.root / "lib/LICENSES/MIT.txt").write_text("")
        (self.root / "bare").mkdir()
        self.assertEqual([path.name for path in licences.texts_beside(self.root / "lib", "lib")], ["MIT.txt"])
        for name in ("libseat", "libseat-sys", "github.com/yeqown/reedsolomon"):
            self.assertEqual(len(licences.texts_beside(self.root / "bare", name)), 1, name)
        self.assertEqual(licences.texts_beside(self.root / "bare", "lib"), [])

    def test_every_program_of_ours_collects_its_licences(self):
        """A recipe that compiles Rust or Go with other people's libraries calls the script, and the image checks."""
        for recipe in ROOT.glob("packages/*/PKGBUILD"):
            words = recipe.read_text(encoding="utf-8")
            if re.search(r"cargo (fetch|build)|fetch_go", words):
                self.assertRegex(words, r'scripts/licences\.py" (rust|go) "\$(src|start)dir/', recipe.parent.name)
        self.assertIn('scripts/licences.py" image "${ROOT}"', (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))

    def test_no_recipe_runs_a_whole_gate(self):
        """Without a target, make takes the first one. In Terminal that is every check, and an image failed on it."""
        for recipe in ROOT.glob("packages/*/PKGBUILD"):
            for line in re.findall(r'make -C "\$srcdir.*', recipe.read_text(encoding="utf-8")):
                self.assertRegex(line, r'make -C "[^"]+" [a-z-]+', recipe.parent.name)

    def test_every_text_of_ours_says_where_it_is_from(self):
        """The README beside them names each one."""
        words = (ROOT / "licences/README.md").read_text(encoding="utf-8")
        for text in (ROOT / "licences").glob("*/*.txt"):
            place = "spdx/*.txt" if text.parent.name == "spdx" else f"{text.parent.name}/{text.name}"
            self.assertIn(f"`{place}`", words)


if __name__ == "__main__":
    unittest.main()
