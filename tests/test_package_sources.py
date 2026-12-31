#!/usr/bin/env python3
"""Every package we build must come from one fixed commit."""

import re
import subprocess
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

    def test_image_leaves_out_claude_squad(self) -> None:
        """The owner removed it from the image (decision D38)."""
        packages = (ROOT / "mkosi.conf").read_text(encoding="utf-8").split()
        self.assertFalse("claude-squad" in packages, "it is listed in mkosi.conf")


if __name__ == "__main__":
    unittest.main()
