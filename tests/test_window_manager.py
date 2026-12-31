# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""The image signs in to our own window manager, and niri is not in it."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECIPE = (ROOT / "packages/beonux-makiniri/PKGBUILD").read_text(encoding="utf-8")


class WindowManagerTests(unittest.TestCase):
    """The package, the image and the machine that builds both."""

    def test_the_image_has_ours_and_not_niri(self):
        """Programs that ask for niri are served by our package."""
        names = {line.strip() for line in (ROOT / "mkosi.conf").read_text(encoding="utf-8").splitlines()}
        self.assertIn("beonux-makiniri", names)
        self.assertNotIn("niri", names)
        self.assertIn("provides=('niri')\nconflicts=('niri')\n", RECIPE)

    def test_a_session_has_all_its_parts(self):
        """The window manager installs its own files, and the image looks for those that a session needs."""
        self.assertIn('NIRI_NAME=1 make install-linux PREFIX=/usr DESTDIR="$pkgdir"\n', RECIPE)
        looked_for = (ROOT / "mkosi.postinst").read_text(encoding="utf-8")
        for part in ("lib/systemd/user/makiniri.service", "share/wayland-sessions/beonux.desktop",
                     "share/xdg-desktop-portal/beonux-portals.conf"):
            self.assertIn(f"usr/{part}", looked_for)
        self.assertIn("libseat-dev", (ROOT / ".github/workflows/build-release.yml").read_text(encoding="utf-8"))

    def test_the_source_is_one_commit(self):
        """What was reviewed is what is built, with the packages that Cargo.lock names."""
        self.assertRegex(RECIPE, r"(?m)^_makiniri=[0-9a-f]{40}$")
        self.assertIn('= "$_makiniri"', RECIPE)

    def test_the_image_looks_for_what_the_recipe_installs(self):
        """A last check that asks for niri's own files would stop every image."""
        ours = "usr/bin/{makiniri,makiniri-session,niri}"
        self.assertIn(ours, (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))
        for file in ("mkosi.postinst", "mkosi.extra/etc/greetd/config.toml"):
            self.assertNotIn("niri-session", (ROOT / file).read_text(encoding="utf-8").replace("makiniri-session", ""))
        self.assertIn("--locked --offline", RECIPE)


if __name__ == "__main__":
    unittest.main()
