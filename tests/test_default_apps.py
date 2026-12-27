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

    def test_saved_passwords_open_at_sign_in(self):
        """One password opens the desktop and the store, and the login screen has no store of its own."""
        self.assertIn("gnome-keyring", packages())
        rules = ROOT / "mkosi.extra/etc/pam.d"
        login = (rules / "greetd").read_text(encoding="utf-8").splitlines()
        # The login screen itself never has a password to replace.
        base = [line for line in login if "keyring" not in line and not line.startswith(("password", "# An expired"))]
        self.assertEqual([line.split() for line in login if "keyring" in line],
                         [["auth", "optional", "pam_gnome_keyring.so"], ["password", "optional", "pam_gnome_keyring.so"],
                          ["session", "optional", "pam_gnome_keyring.so", "auto_start"]])
        self.assertEqual((rules / "greetd-greeter").read_text(encoding="utf-8").splitlines()[-5:], base[-5:])
        self.assertRegex((rules / "passwd").read_text(encoding="utf-8"), r"(?m)^password\s+optional\s+pam_gnome_keyring\.so$")
        preset = (ROOT / "mkosi.extra/usr/lib/systemd/user-preset/10-beonux.preset").read_text(encoding="utf-8")
        self.assertIn("disable gnome-keyring-daemon.service", preset)
        self.assertNotIn("disable gnome-keyring-daemon.socket", preset)
        self.assertIn("disable gcr-ssh-agent.socket", preset)

    def test_common_wifi_cards_have_their_firmware(self):
        """Without it the card is there and no network ever shows (D60)."""
        cards = {f"linux-firmware-{maker}" for maker in ("atheros", "broadcom", "mediatek", "realtek")}
        self.assertLessEqual(cards, packages())

    def test_dock_holds_only_installed_apps(self):
        """An app that is not installed shows as a letter."""
        session = json.loads((SHARE / "beonux/dms/session.json").read_text(encoding="utf-8"))
        self.assertEqual(session["dockPins"]["dock"], ["org.gnome.Nautilus", "kitty", "io.github.kolunmi.Bazaar", "dms_settings"])

    def test_one_settings_entry(self):
        """The shell adds its own Settings to the launcher, and the dock pins that one."""
        self.assertFalse((SHARE / "applications/beonux-ctl.desktop").exists())

    def test_choices_in_settings_are_loaded(self):
        """A choice that is saved and never loaded looks as if it worked."""
        lines = [line for line in niri_config().splitlines() if line.startswith("include ")]
        self.assertTrue(all("optional=true" in line for line in lines), "niri must start without these files")
        files = [line.split('"')[1] for line in lines]
        for name in ("input", "cursor", "binds", "outputs"):
            self.assertIn(f"dms/{name}.kdl", files)
        for name in ("windows", "input", "displays"):
            self.assertIn(f"beonux/{name}.kdl", files)
        self.assertLess(files.index("dms/input.kdl"), files.index("beonux/input.kdl"), "the later one wins")
        self.assertLess(files.index("beonux/displays.kdl"), files.index("dms/outputs.kdl"), "the first one wins")

    def test_apps_the_owner_asked_for(self):
        """An app store, disks, documents and two editors. Chrome comes from the store, so no second browser."""
        self.assertLessEqual({"flatpak", "bazaar", "gnome-disk-utility", "papers", "neovim", "nano"}, packages())
        self.assertFalse({"brave-bin", "chromium", "firefox"} & packages())

    def test_documents_and_text_open_in_an_installed_app(self):
        """GTK cannot start a terminal program itself, so Neovim's entry opens kitty."""
        defaults = (SHARE / "applications/mimeapps.list").read_text(encoding="utf-8")
        self.assertIn("application/pdf=org.gnome.Papers.desktop;", defaults)
        self.assertIn("text/plain=org.neovim.nvim.desktop;", defaults)
        entry = (SHARE / "applications/org.neovim.nvim.desktop").read_text(encoding="utf-8")
        self.assertIn("Exec=kitty -e nvim %F", entry)
        self.assertIn("Terminal=false", entry)

    def test_the_store_waits_to_be_opened(self):
        """Nothing goes to the network at the first sign-in."""
        preset = (ROOT / "mkosi.extra/usr/lib/systemd/user-preset/10-beonux.preset").read_text(encoding="utf-8")
        self.assertIn("disable io.github.kolunmi.Bazaar.service", preset)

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
