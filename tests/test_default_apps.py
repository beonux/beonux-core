# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Which programs a new account sees, and which ones run without being asked."""

import configparser
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARE = ROOT / "mkosi.extra/usr/share"


def packages():
    """The package names in mkosi.conf."""
    lines = (ROOT / "mkosi.conf").read_text(encoding="utf-8").splitlines()
    return {line.strip() for line in lines if line.startswith("    ")}


def niri_config():
    """The compositor's settings for a new account."""
    return (SHARE / "beonux/niri/config.kdl").read_text(encoding="utf-8")


class DefaultAppsTests(unittest.TestCase):
    """The desktop of a new account."""

    def test_one_files_app(self):
        """GNOME Files opens folders. yazi stays, for the terminal."""
        self.assertIn("nautilus", packages())
        self.assertIn("NoDisplay=true", (SHARE / "applications/yazi.desktop").read_text(encoding="utf-8"))
        self.assertIn("inode/directory=org.gnome.Nautilus.desktop;",
                      (SHARE / "applications/mimeapps.list").read_text(encoding="utf-8"))
        self.assertIn('spawn "nautilus" "--new-window"', niri_config())

    def test_dock_holds_only_installed_apps(self):
        """An app that is not installed shows as a letter."""
        session = json.loads((SHARE / "beonux/dms/session.json").read_text(encoding="utf-8"))
        self.assertEqual(session["dockPins"]["dock"], ["org.gnome.Nautilus", "kitty", "dms_settings"])

    def test_one_settings_entry(self):
        """The shell adds its own Settings to the launcher, and the dock pins that one."""
        self.assertFalse((SHARE / "applications/beonux-ctl.desktop").exists())

    def test_no_x11_and_no_second_wallpaper(self):
        """The shell draws the wallpaper, and X11 programs are not supported."""
        self.assertFalse(packages() & {"xwayland-satellite", "swaybg"})
        self.assertNotIn("spawn-at-startup", niri_config())

    def test_icons_of_gtk_apps(self):
        """GTK takes its icon theme from this setting, not from settings.ini."""
        defaults = configparser.ConfigParser()
        defaults.read(SHARE / "glib-2.0/schemas/90_beonux.gschema.override")
        self.assertEqual(defaults["org.gnome.desktop.interface"]["icon-theme"], "'beonux-dark'")
        self.assertIn("glib-compile-schemas", (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))

    def test_nothing_checks_arch_packages(self):
        """beonux is updated as a whole image."""
        preset = (ROOT / "mkosi.extra/usr/lib/systemd/user-preset/10-beonux.preset").read_text(encoding="utf-8")
        self.assertIn("disable arch-update.timer", preset)
        self.assertIn("etc/xdg/autostart/arch-update-tray.desktop",
                      (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
