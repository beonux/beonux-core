"""The basic commands are the Rust ones, and the tools that the owner named are there."""
import re
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECIPE = ROOT / "packages/beonux-coreutils/PKGBUILD"
NAMED = {"alacritty", "bandwhich", "bottom", "dust", "git-delta", "gitui", "hyperfine", "sd", "tealdeer", "xh"}


class CoreToolsTests(unittest.TestCase):
    """What a person and every script gets for a name such as cp."""

    def test_each_basic_command_leads_to_its_rust_program(self):
        """Run the recipe as makepkg does: 102 names, each once, and the library of stdbuf."""
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run(["bash", "-euc", f'pkgdir={folder}; source "{RECIPE}"; package'], check=True)
            links = {path.name: str(path.readlink()) for path in Path(folder, "usr/bin").iterdir()}
            self.assertEqual(str(Path(folder, "usr/lib/coreutils/libstdbuf.so").readlink()), "../uutils-coreutils/libstdbuf.so")
        self.assertEqual(len(links), 102)
        self.assertEqual({target for name, target in links.items() if target != f"uu-{name}"}, set())
        self.assertLessEqual({"[", "cp", "ls", "mv", "rm", "sort", "sha256sum", "timeout"}, set(links))

    def test_names_of_other_packages_are_left_to_them(self):
        """uutils has these too, but util-linux, procps and inetutils bring them in Arch."""
        words = set(re.search(r"_names=\((.*?)\n\)", RECIPE.read_text(encoding="utf-8"), re.DOTALL)[1].split())
        self.assertFalse(words & {"arch", "coreutils", "hostname", "kill", "more", "uptime"})

    def test_both_terminals_have_the_same_colours(self):
        """Alacritty reads its own kind of file, so the colours stand there twice."""
        with (ROOT / "mkosi.extra/etc/alacritty/alacritty.toml").open("rb") as file:
            theirs = tomllib.load(file)
        lines = (ROOT / "mkosi.extra/usr/share/beonux/theme/kitty-beonux.conf").read_text(encoding="utf-8").splitlines()
        ours = dict(line.split() for line in lines if line and not line.startswith("#"))
        colors = theirs["colors"]
        self.assertEqual([*colors["normal"].values(), *colors["bright"].values()], [ours[f"color{n}"] for n in range(16)])
        self.assertEqual(colors["primary"], {name: ours[name] for name in ("foreground", "background")})
        self.assertGreaterEqual(theirs["window"]["padding"]["x"], 13)

    def test_the_image_has_the_named_tools_and_not_the_refused_ones(self):
        """Ten by name. The large ones come with one click, and three were refused."""
        packages = set(re.findall(r"(?m)^ {4}([a-z0-9-]+)$", (ROOT / "mkosi.conf").read_text(encoding="utf-8")))
        self.assertLessEqual(NAMED | {"beonux-coreutils", "uutils-coreutils"}, packages)
        self.assertFalse(packages & {"atuin", "coreutils", "helix", "nushell", "paru", "rustdesk", "xdg-desktop-portal-gnome",
                                     "xwayland-satellite", "zed", "zellij"})


if __name__ == "__main__":
    unittest.main()
