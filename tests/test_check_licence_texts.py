"""A package without a licence text is found before the image is built."""

import contextlib
import importlib.util
import io
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_licence_texts", ROOT / "scripts/check-licence-texts.py")
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)


class LicenceTexts(unittest.TestCase):
    """Our own recipes, and the packages of Arch and CachyOS."""

    def setUp(self):
        """An empty repository, with lists of packages as pacman unpacks them."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "licences/packages").mkdir(parents=True)
        (self.root / "licences/spdx").mkdir()
        for place in (mock.patch.object(tool, "ROOT", self.root), mock.patch.object(tool.licences, "OURS", self.root / "licences")):
            place.start()
            self.addCleanup(place.stop)
        self.listed("core", "licenses", files=["usr/share/licenses/spdx/GPL-3.0-only.txt"], licence="0BSD")
        (self.root / "licences/packages/licenses.txt").write_text("a note")

    def recipe(self, name, licence, package):
        """One of our recipes that installs in this way."""
        folder = self.root / "packages" / name
        folder.mkdir(parents=True)
        (folder / "PKGBUILD").write_text(f"pkgname={name}\nlicense=({licence})\npackage() {{\n    {package}\n}}\n")

    def listed(self, store, name, files=(), licence="MIT", needs=(), gives=()):
        """One package in the list of a store."""
        folder = self.root / "lists" / store / f"{name}-1-1"
        folder.mkdir(parents=True)
        blocks = {"NAME": [name], "LICENSE": [licence], "DEPENDS": needs, "PROVIDES": gives}
        (folder / "desc").write_text("\n\n".join("\n".join([f"%{key}%", *lines]) for key, lines in blocks.items() if lines) + "\n\n")
        (folder / "files").write_text("%FILES%\n" + "\n".join(files) + "\n")

    def run_tool(self, *words):
        """What the program answers, and what it says."""
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            answer = tool.main(list(words))
        return answer, said.getvalue()

    def lists(self, *names):
        """Look at these packages in the lists."""
        (self.root / "mkosi.conf").write_text("[Content]\nPackages=\n    # A note\n" + "".join(f"    {name}\n" for name in names) + "\n[Validation]\nSign=no\n")
        return self.run_tool("packages", str(self.root / "lists"))

    def test_a_recipe_without_a_text_is_named(self):
        """This is how beonux-coreutils cost a whole build. A list of its libraries is no text of its own."""
        self.recipe("links", "'MIT OR Apache-2.0'", "ln -s a b")
        self.recipe("lists", "'MIT'", 'python3 scripts/licences.py rust x "$pkgdir/usr/share/licenses/$pkgname"')
        answer, said = self.run_tool("recipes")
        self.assertEqual(answer, 1)
        self.assertIn("links: no text for MIT", said)
        self.assertIn("lists: no text for MIT", said)

    def test_a_copy_that_hides_its_failure_is_no_text(self):
        """The recipe of dux-greeter went on in silence when the text was not there."""
        self.recipe("hides", "'MIT'", 'install -Dm644 LICENSE "${pkgdir}/usr/share/licenses/${pkgname}/LICENSE" 2>/dev/null || true')
        self.assertEqual(self.run_tool("recipes")[0], 1)

    def test_a_recipe_with_a_text_passes(self):
        """It installs one, we keep one, its own Makefile does it, or its licence is the same everywhere."""
        self.recipe("installs", "'MIT'", 'install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"')
        self.recipe("kept", "'MIT'", "ln -s a b")
        (self.root / "licences/packages/kept.txt").write_text("the text")
        self.recipe("made", "'MIT'", 'make -C "$srcdir/made" install DESTDIR="$pkgdir"')
        self.recipe("common", "'GPL-3.0-only'", "ln -s a b")
        (self.root / "licences/spdx/GPL-3.0-only.txt").write_text("the text")
        answer, said = self.run_tool("recipes")
        self.assertEqual(answer, 0, said)
        self.assertIn("4 recipes", said)
        self.assertIn("not seen here, as a Makefile installs them: made", said)

    def test_a_new_package_without_a_text_is_named(self):
        """This is how alacritty cost a whole build. What a new package brings along counts as well."""
        self.listed("extra", "alacritty", needs=["bare>=2", "libshared.so=1-64", "nobody-has-it"])
        self.listed("extra", "bare", licence="ISC")
        self.listed("extra", "shared", ["usr/share/licenses/shared/", "usr/share/licenses/shared/COPYING"], gives=["libshared.so=1-64"])
        answer, said = self.lists("alacritty")
        self.assertEqual(answer, 1)
        self.assertIn("alacritty: no text for MIT", said)
        self.assertIn("bare: no text for ISC", said)
        self.assertNotIn("shared: no", said)

    def test_a_package_with_a_text_passes(self):
        """In its folder for licences, in its manual, or because the words are the same everywhere."""
        self.listed("extra", "own", ["usr/share/licenses/own/LICENSE"])
        self.listed("extra", "manual", ["usr/share/doc/manual/COPYING"])
        self.listed("extra", "common", licence="GPL3")
        answer, said = self.lists("own", "manual", "common", "licenses")
        self.assertEqual(answer, 0, said)
        self.assertIn("4 packages", said)

    def test_an_empty_folder_or_a_patch_is_no_text(self):
        """Only a file that a person can read counts."""
        self.listed("extra", "empty", ["usr/share/licenses/empty/", "usr/share/licenses/empty/a.patch"])
        self.listed("extra", "guide", ["usr/share/doc/guide/README"])
        answer, said = self.lists("empty", "guide")
        self.assertEqual(answer, 1)
        self.assertIn("empty: no text", said)
        self.assertIn("guide: no text", said)

    def test_the_first_store_wins(self):
        """pacman takes a package from the store that stands first, and so does this."""
        self.listed("a-first", "twice", ["usr/share/licenses/twice/LICENSE"])
        self.listed("z-last", "twice")
        self.assertEqual(self.lists("twice")[0], 0)

    def test_a_package_of_a_named_store_is_found(self):
        """Run 52801853216 stopped at `core/zstd`, which is the zstd of that store."""
        self.listed("core", "zstd", ["usr/share/licenses/zstd/LICENSE"])
        self.assertEqual(self.lists("core/zstd")[0], 0)

    def test_an_unknown_name_is_told_and_our_own_is_not(self):
        """A name in mkosi.conf that no store has is a mistake, unless the package is ours."""
        self.recipe("ours", "'MIT'", "true")
        answer, said = self.lists("ours", "mistyped", "licenses")
        self.assertEqual(answer, 1)
        self.assertIn("mistyped: in no list", said)
        self.assertNotIn("ours", said)

    def test_lists_that_are_not_there_are_a_fault(self):
        """Nothing looked at must not pass for nothing found."""
        (self.root / "none").mkdir()
        answer, said = self.run_tool("packages", str(self.root / "none"))
        self.assertEqual(answer, 1)
        self.assertIn("No lists of packages", said)

    def test_the_program_ends_with_its_answer(self):
        """`make check` and the build read the exit status."""
        program = str(ROOT / "scripts/check-licence-texts.py")
        with mock.patch.object(sys, "argv", [program, "recipes"]), self.assertRaises(SystemExit) as end, \
                contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(program, run_name="__main__")
        self.assertEqual(end.exception.code, 0)

    def test_the_recipes_of_this_repository_have_their_texts(self):
        """The real recipes, as `make check` looks at them."""
        with mock.patch.object(tool, "ROOT", ROOT), mock.patch.object(tool.licences, "OURS", ROOT / "licences"):
            answer, said = self.run_tool("recipes")
        self.assertEqual(answer, 0, said)


if __name__ == "__main__":
    unittest.main()
