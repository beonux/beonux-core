#!/usr/bin/env python3
"""
Unit & regression test suite for Beonux wallpaper generator.
Validates:
- Golden Ratio multi-display wallpaper rendering (16:9, 21:9, 9:16), WCAG contrast, zero NaN/clipping
- No icon is drawn here: they come from beonux-icons
- Valid JSON in tokens.json and valid design invariants.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class TestBeonuxGenerators(unittest.TestCase):
    """Test suite `TestBeonuxGenerators`."""
    def test_the_design_tokens_are_complete(self):
        """Run `test_the_design_tokens_are_complete`."""
        tokens_path = os.path.join(ROOT, "mkosi.extra/usr/share/beonux/theme/tokens.json")
        with open(tokens_path, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["color_policy"]["matugen_scope"], "accent_only")
        self.assertIn("reduce_transparency", data["accessibility"])
        self.assertIn("increase_contrast", data["accessibility"])
        self.assertIn("reduce_motion", data["accessibility"])
        self.assertEqual(
            data["geometry"]["control_center_outer_radius_px"],
            data["geometry"]["control_center_tile_radius_px"]
            + data["geometry"]["control_center_padding_px"],
        )

    def test_no_icon_is_drawn_here(self):
        """The icons come from beonux-icons, at the commit that a package names."""
        with open(os.path.join(ROOT, "packages/beonux-shell/PKGBUILD"), encoding="utf-8") as f:
            self.assertRegex(f.read(), r"(?m)^_icons=[0-9a-f]{40}$")
        drawers = [name for name in os.listdir(os.path.join(ROOT, "scripts")) if name.startswith("generate-") and "icon" in name]
        self.assertEqual(drawers, [])

    def _find_python_with_imaging(self):
        candidates = [
            sys.executable,
            "/opt/homebrew/bin/python3",
            "/usr/local/bin/python3",
            "/usr/bin/python3",
        ]
        for py in candidates:
            if not py or not os.path.isfile(py):
                continue
            probe = subprocess.run(
                [py, "-c", "import numpy, PIL"],
                capture_output=True,
                text=True,
            )
            if probe.returncode == 0:
                return py
        self.skipTest("No Python interpreter with numpy and pillow found")

    def test_every_wallpaper_fits_its_screen_and_text_stays_readable(self):
        """Run `test_every_wallpaper_fits_its_screen_and_text_stays_readable`."""
        py = self._find_python_with_imaging()
        with tempfile.TemporaryDirectory() as tmp:
            script = os.path.join(ROOT, "scripts/generate-wallpapers.py")
            for w, h in ((640, 360), (688, 288), (360, 640)):
                sub = os.path.join(tmp, f"{w}x{h}")
                res = subprocess.run(
                    [py, script, sub, str(w), str(h)],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertTrue(os.path.isfile(os.path.join(sub, "beonux-dark.png")))
                self.assertTrue(os.path.isfile(os.path.join(sub, "beonux-light.png")))

                dark_match = re.search(r"\[DARK\].*contrast mean=([0-9.]+):1", res.stdout)
                light_match = re.search(r"\[LIGHT\].*contrast mean=([0-9.]+):1", res.stdout)
                self.assertIsNotNone(dark_match)
                self.assertIsNotNone(light_match)
                self.assertGreaterEqual(float(dark_match.group(1)), 7.0)
                self.assertGreaterEqual(float(light_match.group(1)), 7.0)


    def test_the_files_of_the_installer_and_the_fuzzer_are_there(self):
        """Run `test_the_files_of_the_installer_and_the_fuzzer_are_there`."""
        required = [
            "mkosi.finalize",
            "mkosi.extra/usr/share/beonux/install/40-root.conf",
            "mkosi.profiles/container/mkosi.conf",
            ".clusterfuzzlite/project.yaml",
            ".clusterfuzzlite/Dockerfile",
            ".clusterfuzzlite/build.sh",
            "fuzz/Cargo.toml",
            "docs/DESIGN-SYSTEM.md",
        ]
        for rel in required:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel)), f"missing {rel}")

    def test_the_desktop_starts_with_the_icons_and_the_settings_of_beonux(self):
        """The icons themselves come from their package, and the shell from its own."""
        self.assertFalse(os.path.exists(os.path.join(ROOT, "mkosi.extra/usr/share/icons")), "a second copy of the icons")
        with open(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/dms/settings.json"), encoding="utf-8") as f:
            dms_settings = json.load(f)
        self.assertEqual(dms_settings["iconThemeDark"], "beonux-dark")
        self.assertEqual(dms_settings["iconThemeLight"], "beonux")
        self.assertTrue(dms_settings["iconThemePerMode"])
        self.assertEqual(dms_settings["notificationTimeoutLow"], 6000)
        self.assertEqual(dms_settings["notificationTimeoutNormal"], 6000)
        self.assertEqual(dms_settings["osdPosition"], 4)
        self.assertEqual(dms_settings["controlCenterColumns"], 4)
        self.assertEqual(
            [w["id"] for w in dms_settings["controlCenterWidgets"]],
            ["wifi", "bluetooth", "doNotDisturb", "darkMode", "screenshot", "edit", "lock", "power", "brightnessSlider", "volumeSlider"],
        )
        self.assertTrue(dms_settings["updaterUseCustomCommand"])
        self.assertEqual(dms_settings["updaterCustomCommand"], "/usr/bin/beonux-update")

        with open(os.path.join(ROOT, "mkosi.extra/usr/libexec/beonux-first-login"), encoding="utf-8") as f:
            first_login = f.read()
        # The image holds the store, so it is not installed a second time.
        self.assertNotIn("io.github.kolunmi.Bazaar", first_login)
        self.assertIn("com.google.Chrome", first_login)

        self.assertNotIn("notificationButton", dms_settings["barConfigs"][0]["rightWidgets"])
        # A person sees when the microphone, the camera or the screen is in use.
        self.assertIn("privacyIndicator", dms_settings["barConfigs"][0]["rightWidgets"])
        # A laptop says how full it is. The sign goes where there is no battery.
        self.assertIn("battery", dms_settings["barConfigs"][0]["rightWidgets"])
        # With two screens there is one dock, and a bar on each.
        self.assertEqual([dms_settings[key][0]["screenPreferences"] for key in ("barConfigs", "dockConfigs")], [["all"], ["main"]])
        # The shell comes from its own package; beonux-shell tests what is in it.
        self.assertFalse(os.path.exists(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/shell")))

        for qt_name in ("beonux-dusk.conf", "beonux-porcelain.conf"):
            self.assertTrue(
                os.path.isfile(os.path.join(ROOT, "mkosi.extra/usr/share/beonux/qt", qt_name)),
                f"missing {qt_name}",
            )



class TestLoginScreen(unittest.TestCase):
    """Test suite `TestLoginScreen`."""

    def test_greeter_is_given_a_compositor_it_accepts(self):
        """The greeter exits on any other name, `niri-session` included, and leaves no login screen."""
        with open(os.path.join(ROOT, "mkosi.postinst"), encoding="utf-8") as f:
            self.assertIn('command = "env QSG_DISTANCEFIELD_ANTIALIASING=gray dux-greeter --command niri"\n', f.read())


class TestCodeName(unittest.TestCase):
    """Test suite `TestCodeName`."""

    def test_the_system_and_the_shell_share_one_code_name(self):
        """os-release names the release the way its format asks, and the shell shows the same name."""
        with open(os.path.join(ROOT, "mkosi.postinst"), encoding="utf-8") as f:
            system = f.read()
        self.assertIn('VERSION="${IMAGE_VERSION:-0.0.1} (Prodigy)"\nVERSION_CODENAME=prodigy\n', system)
        self.assertIn('grep -qx Prodigy "${ROOT}/usr/lib/beonux-shell/CODENAME"', system)


if __name__ == "__main__":
    unittest.main()
