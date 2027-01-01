#!/usr/bin/env python3
"""Every package we build must come from one fixed commit."""

import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestPackageSources(unittest.TestCase):
    """A source without a commit can change between two builds."""

    def test_every_git_source_names_a_full_commit(self) -> None:
        """Follow the variable a recipe uses and check that it is a commit."""
        recipes = sorted(ROOT.glob("packages/*/PKGBUILD"))
        self.assertTrue(recipes)
        for recipe in recipes:
            text = recipe.read_text(encoding="utf-8")
            for source in re.findall(r'git\+[^"\s]+', text):
                with self.subTest(recipe=recipe.parent.name, source=source):
                    pin = re.search(r"#commit=\$\{(\w+)\}$", source)
                    self.assertIsNotNone(pin, "no commit is named")
                    self.assertRegex(text, rf"(?m)^{pin[1]}=[0-9a-f]{{40}}$")

    def test_no_recipe_asks_for_the_whole_of_gcc(self) -> None:
        """gcc-libs brings eight libraries for finding faults. A program needs libgcc, or libstdc++."""
        for recipe in ROOT.glob("packages/*/PKGBUILD"):
            with self.subTest(recipe=recipe.parent.name):
                self.assertNotRegex(recipe.read_text(encoding="utf-8"), r"(?m)^depends=.*gcc-libs")

    def test_our_packages_win_over_outside_ones(self) -> None:
        """pacman takes a package from the first repository that has the name.

        CachyOS also has a dux-greeter, and it replaced ours while the local
        repository came last.
        """
        configs = sorted(ROOT.glob("mkosi.profiles/*/sandbox/etc/pacman.conf"))
        self.assertTrue(configs)
        for config in configs:
            with self.subTest(profile=config.parts[-4]):
                text = config.read_text(encoding="utf-8")
                first = re.search(r"(?m)^(?:Include = (\S+)|\[(?!options\]).*\])$", text)
                self.assertEqual(first[1], "/etc/mkosi-local.conf")

    def test_one_commit_gives_one_date_and_one_set_of_numbers(self) -> None:
        """Two builds of a commit can be compared, and a newer one of the same commit still is newer."""
        def told(after):
            """The date and the numbers, as a build would take them."""
            code = f'AFTER={after}; source scripts/build-date.sh; echo "$SOURCE_DATE_EPOCH ${{same[*]}}"'
            return subprocess.run(["bash", "-c", code], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()

        date, *numbers = told(0)
        self.assertEqual(told(0), [date, *numbers])
        self.assertEqual(numbers[0], f"--source-date-epoch={date}")
        self.assertRegex(numbers[1], r"^--seed=[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$")
        later, _, seed = told(60)
        self.assertEqual((int(later) - int(date), seed), (60, numbers[1]))
        builders = [".github/workflows/build-release.yml", ".github/workflows/build-arm.yml", "scripts/build-local.sh", "scripts/build-release-image.sh"]
        for name in builders:
            with self.subTest(builder=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertLess(text.index("scripts/build-date.sh"), text.index("bash scripts/build-image-packages.sh\n"))
                self.assertIn('"${same[@]}"', text)

    def test_go_downloads_are_tried_again(self) -> None:
        """One slow answer from Go's servers must not end an image build."""
        fetch = (ROOT / "scripts/fetch-go.sh").read_text(encoding="utf-8")
        for name in ("build-image-packages.sh", "build-dux-greeter.sh"):
            self.assertIn('/scripts/fetch-go.sh"\n', (ROOT / "scripts" / name).read_text(encoding="utf-8"))
        for failures, status, calls in ((0, 0, 1), (2, 0, 3), (9, 1, 5)):
            with self.subTest(failures=failures):
                fake = f"n=0; go() {{ n=$((n + 1)); ((n > {failures})); }}; sleep() {{ :; }}\n"
                done = subprocess.run(["bash", "-c", f"{fake}{fetch}\nfetch_go core; echo $? $n"],
                                      capture_output=True, text=True, check=True)
                self.assertEqual(done.stdout.split(), [str(status), str(calls)])
        for recipe in ROOT.glob("packages/*/PKGBUILD"):
            text = recipe.read_text(encoding="utf-8")
            if re.search(r"makedepends=.*'go'", text):
                with self.subTest(recipe=recipe.parent.name):
                    self.assertIn("    fetch_go core\n", text)

    def test_a_package_that_no_recipe_made_stops_the_build(self) -> None:
        """The folder of our own packages is used without a signature, and before Arch. An old or a strange file is no part."""
        text = (ROOT / "scripts/build-image-packages.sh").read_text(encoding="utf-8")
        look = text[text.index('for archive in "$PKGDEST"'):text.index("repo-add")]
        with tempfile.TemporaryDirectory() as folder:
            made = Path(folder, "ours-1-1-any.pkg.tar.zst")
            made.touch()
            words = ["bash", "-c", f'PKGDEST={folder}; packages=("$PKGDEST/{made.name}"); {look}']
            self.assertEqual(subprocess.run(words, check=False).returncode, 0)
            Path(folder, "strange-1-1-any.pkg.tar.zst").touch()
            done = subprocess.run(words, capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 1)
        self.assertRegex(done.stderr, "No recipe made .*strange")

    def test_image_leaves_out_claude_squad(self) -> None:
        """The owner removed it from the image (decision D38)."""
        packages = (ROOT / "mkosi.conf").read_text(encoding="utf-8").split()
        self.assertFalse("claude-squad" in packages, "it is listed in mkosi.conf")


if __name__ == "__main__":
    unittest.main()
