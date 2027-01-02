# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Which programs a new account sees, and which ones run without being asked."""

import configparser
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARE = ROOT / "mkosi.extra/usr/share"


def packages():
    """The package names in mkosi.conf, and those for Intel and AMD."""
    parts = (ROOT / "mkosi.conf", ROOT / "mkosi.conf.d/x86-64.conf")
    lines = "\n".join(part.read_text(encoding="utf-8") for part in parts).splitlines()
    return {line.strip() for line in lines if line.startswith("    ")}


def niri_config():
    """The compositor's settings for a new account."""
    return (SHARE / "beonux/niri/config.kdl").read_text(encoding="utf-8")


class DefaultAppsTests(unittest.TestCase):
    """The desktop of a new account."""

    def test_folders_open_in_one_app(self):
        """GNOME Files opens folders. yazi stays, for the terminal."""
        self.assertIn("nautilus", packages())
        self.assertIn("NoDisplay=true", (SHARE / "applications/yazi.desktop").read_text(encoding="utf-8"))
        self.assertIn("inode/directory=org.gnome.Nautilus.desktop;",
                      (SHARE / "applications/mimeapps.list").read_text(encoding="utf-8"))
        self.assertIn('spawn "nautilus" "--new-window"', niri_config())

    def test_no_program_waits_for_the_desktop_of_gnome(self):
        """GNOME's windows for files and sharing speak only to GNOME. Those of GTK and wlroots are used."""
        named = {name for name in packages() if name.startswith("xdg-desktop-portal")}
        self.assertEqual(named, {"xdg-desktop-portal", "xdg-desktop-portal-gtk", "xdg-desktop-portal-wlr"})

    def test_windows_follow_light_and_dark(self) -> None:
        """The shell writes the shadow of the mode; its file comes after the fixed dark one."""
        config = niri_config()
        self.assertLess(config.index("shadow {"), config.index('include optional=true "dms/colors.kdl"'))
        tokens = json.loads((SHARE / "beonux/theme/tokens.json").read_text(encoding="utf-8"))
        self.assertNotIn("focus-ring", config, "the window manager draws it, in colours of its own")
        self.assertIn(f'color "{tokens["dark"]["window_shadow"]}"', config)

    def test_saved_passwords_open_at_sign_in(self):
        """One password opens the desktop and the store, and the login screen has no store of its own."""
        self.assertIn("gnome-keyring", packages())
        rules = ROOT / "mkosi.extra/etc/pam.d"
        login = (rules / "greetd").read_text(encoding="utf-8").splitlines()
        # The login screen itself never has a password to replace, nor a security key.
        base = [line for line in login if "keyring" not in line and "pam_u2f" not in line and "pam_exec" not in line and not line.startswith(("password", "#"))]
        self.assertEqual([line.split() for line in login if "keyring" in line],
                         [["auth", "optional", "pam_gnome_keyring.so"], ["password", "optional", "pam_gnome_keyring.so", "use_authtok"],
                          ["session", "optional", "pam_gnome_keyring.so", "auto_start"]])
        self.assertEqual((rules / "greetd-greeter").read_text(encoding="utf-8").splitlines()[-5:], base[-5:])
        self.assertRegex((rules / "passwd").read_text(encoding="utf-8"), r"(?m)^password\s+optional\s+pam_gnome_keyring\.so use_authtok$")
        preset = (ROOT / "mkosi.extra/usr/lib/systemd/user-preset/10-beonux.preset").read_text(encoding="utf-8")
        self.assertIn("disable gnome-keyring-daemon.service", preset)
        self.assertNotIn("disable gnome-keyring-daemon.socket", preset)
        for idle in ("gcr-ssh-agent.socket", "gcr-ssh-agent.service", "filter-chain.service", "p11-kit-server.service",
                     "podman-restart.service"):
            self.assertIn(f"disable {idle}\n", preset)

    def test_the_keys_of_the_keyboard_light_do_something(self):
        """No key was bound to it, so on a laptop they did nothing."""
        rules = niri_config()
        for key, way in (("Up", "up"), ("Down", "down")):
            self.assertRegex(rules, rf'(?m)^    XF86KbdBrightness{key} allow-when-locked=true .*"brightness" "keyboard" "{way}"; }}$')

    def test_a_new_password_is_long_enough(self):
        """One letter was accepted (F274). The rule comes before the one that saves, and the factory password goes past it."""
        etc = ROOT / "mkosi.extra/etc"
        for name in ("greetd", "passwd"):
            rules = [line.split()[1:3] for line in (etc / "pam.d" / name).read_text(encoding="utf-8").splitlines() if line.startswith("password")]
            self.assertEqual([rule[0] for rule in rules], ["requisite", "include", "optional"], name)
            self.assertEqual(rules[0][1], "pam_pwquality.so", name)
        rule = (etc / "security/pwquality.conf.d/beonux.conf").read_text(encoding="utf-8")
        self.assertRegex(rule, r"(?m)^minlen = 8$")
        self.assertRegex(rule, r"(?m)^enforce_for_root$")
        self.assertFalse((etc / "pam.d/chpasswd").exists())

    def test_the_store_gets_the_new_password(self):
        """PAM keeps the public password after a forced change, so the login screen signs in again with the new one."""
        patch = (ROOT / "packages/dux-greeter/sign-in.patch").read_text(encoding="utf-8")
        self.assertRegex(patch, r"(?s)function onReadyToLaunch.*root\.signInAgain\(newPassword\);")
        steps = [patch.index(step) for step in ("+    function signInAgain", "+        Greetd.cancelSession();", "+        startAuthSession(true);")]
        self.assertEqual(steps, sorted(steps))

    def test_a_slip_asks_for_the_new_password_again(self):
        """PAM ends the change after two different passwords, and the runtime then ends the session once more."""
        patch = (ROOT / "packages/dux-greeter/sign-in.patch").read_text(encoding="utf-8")
        self.assertEqual(patch.count("+            if (root.resumePasswordChange())"), 2, "a refusal and an error")
        again = patch[patch.index("+    function resumePasswordChange() {"):]
        steps = [again.index(step) for step in ('GreeterState.newPassword === ""', "Greetd.cancelSession();", "Qt.callLater(", "startAuthSession(true);")]
        self.assertEqual(steps, sorted(steps))

    def test_the_sign_in_screen_names_who_signs_in(self):
        """With two people only the picture was there, and both had the same one. A box offered to sign in by itself."""
        folder = ROOT / "packages/dux-greeter"
        patch = (folder / "people.patch").read_text(encoding="utf-8")
        self.assertIn("+                text: GreeterUsersService.displayName(GreeterState.username)", patch)
        self.assertIn("+            visible: (root.host?.multipleUsersAvailable ?? false) && GreeterState.showPasswordInput", patch)
        self.assertIn("+    readonly property bool autoLoginAvailable: false", patch)
        recipe = (folder / "PKGBUILD").read_text(encoding="utf-8")
        self.assertIn('patch -p1 -i "${srcdir}/people.patch"', recipe)
        self.assertIn(hashlib.sha256(patch.encode()).hexdigest(), recipe)

    def test_words_on_the_bare_picture_of_the_sign_in_screen_are_ink(self):
        """On our dark picture red has 5.3 to 1 and the accent 6.0, white 11.8. Small text needs 7."""
        folder = ROOT / "packages/dux-greeter"
        patch = (folder / "sign-in.patch").read_text(encoding="utf-8")
        self.assertIn("+        color: Theme.lockScreenContentColor\n", patch)
        self.assertNotRegex(patch, r"\+ +color: .*Theme\.error")
        recipe = (folder / "PKGBUILD").read_text(encoding="utf-8")
        self.assertIn("manual username entry/{n;s/Theme.primary/root.plainColor/;}", recipe)
        self.assertIn(hashlib.sha256(patch.encode()).hexdigest(), recipe)

    def test_the_sign_in_screen_has_the_keyboard_of_the_desktop(self):
        """Its own one had English letters only, so a password with an accent could not be typed by touch."""
        folder = ROOT / "packages/dux-greeter"
        recipe = (folder / "PKGBUILD").read_text(encoding="utf-8")
        for file in ("overlay/Keyboard.qml", "quickshell/Common/TouchBoard.qml", "quickshell/Common/TouchKeyboard.js"):
            name = file.rsplit("/", 1)[1]
            self.assertIn(f'"{name}::https://raw.githubusercontent.com/beonux/beonux-shell/${{_shell}}/{file}"', recipe)
            self.assertIn(f'"${{srcdir}}/{name}"', recipe)
        sums = re.search(r"sha256sums=\((.*?)\)", recipe, re.DOTALL)[1].split()
        self.assertEqual(len(sums), recipe.count("::https://raw") + recipe.count("::git+") + len(list(folder.glob("*.patch"))))

    def test_the_group_of_the_wifi_service_exists(self):
        """Without it a person who is no administrator could not join a network."""
        self.assertIn("g network - -", (ROOT / "mkosi.extra/usr/lib/sysusers.d/beonux.conf").read_text(encoding="utf-8").splitlines())

    def test_only_an_administrator_is_offered_the_installer(self):
        """Others were told in the words of sudo that they may not."""
        login = (ROOT / "mkosi.extra/usr/libexec/beonux-first-login").read_text(encoding="utf-8")
        offer = login[login.index("    /dev/* | overlay)"):login.index("esac", login.index("    /dev/* | overlay)"))]
        self.assertLess(offer.index('[[ " $(id -nG) " == *" wheel "* ]]'), offer.index("install -Dm0644"))

    def test_a_laptop_on_battery_rests(self):
        """The screen goes off after five minutes and the computer sleeps after fifteen. On the cable it does neither."""
        chosen = json.loads((ROOT / "mkosi.extra/usr/share/beonux/dms/settings.json").read_text(encoding="utf-8"))
        self.assertEqual((chosen.get("batteryMonitorTimeout"), chosen.get("batterySuspendTimeout")), (300, 900))
        self.assertTrue(chosen["lockBeforeSuspend"])
        self.assertFalse({"acMonitorTimeout", "acSuspendTimeout"} & set(chosen))

    def test_an_empty_field_is_no_wrong_password(self):
        """Return on an empty field went to PAM, and the fifth one locked the account for ten minutes."""
        folder = ROOT / "packages/dux-greeter"
        patch = (folder / "keys.patch").read_text(encoding="utf-8")
        self.assertRegex(patch, r'(?m)^\+        if \(GreeterState\.passwordBuffer !== ""\)\n\+            root\.host\.startAuthSession\(true\);')
        self.assertEqual(len(re.findall(r"(?m)^-.*root\.host\.startAuthSession\(true\);", patch)), 2, "the key and the button")
        self.assertEqual(len(re.findall(r"(?m)^\+ .*root\.submitTyped\(\);", patch)), 2)
        recipe = (folder / "PKGBUILD").read_text(encoding="utf-8")
        self.assertIn('patch -p1 -i "${srcdir}/keys.patch"', recipe)
        self.assertIn(hashlib.sha256(patch.encode()).hexdigest(), recipe)

    def test_the_list_of_people_works_without_a_mouse(self):
        """The arrows, Tab, Return and Escape did nothing in it."""
        patch = (ROOT / "packages/dux-greeter/keys.patch").read_text(encoding="utf-8")
        for key in ("Down", "Up", "Tab", "Backtab", "Return", "Enter", "Space", "Escape"):
            self.assertIn(f"+        case Qt.Key_{key}:", patch)
        self.assertIn("+                            if (event.key === Qt.Key_Backtab && root.pickerAvailable", patch)

    def test_tab_goes_round_with_one_account_too(self):
        """It stopped at the keyboard button, and Escape did nothing in the field for a name."""
        patch = (ROOT / "packages/dux-greeter/keys.patch").read_text(encoding="utf-8")
        for line in (
            "                    KeyNavigation.tab: enterButton",
            "            inputField.forceActiveFocus(Qt.TabFocusReason);",
            "                                    root.host.returnToUserListFromManualEntry();",
        ):
            self.assertIn(f"\n+{line}\n", patch)

    def test_five_passwords_may_be_wrong(self):
        """The sign-in screen says how many there are, and reads the number in this file."""
        rules = [line.split("=") for line in (ROOT / "mkosi.extra/etc/security/faillock.conf").read_text(
            encoding="utf-8").splitlines() if line and not line.startswith("#")]
        self.assertEqual([[word.strip() for word in rule] for rule in rules], [["deny", "5"]])

    def test_a_locked_account_says_so(self):
        """After five wrong passwords the right one is refused too. The login screen gave no reason (F265)."""
        patch = (ROOT / "packages/dux-greeter/sign-in.patch").read_text(encoding="utf-8")
        left, locked = (re.search(form, patch)[1] for form in (r"const left = /(.+)/i\.exec", r"else if \(/(.+)/i\.test"))
        # The two lines of pam_faillock.
        self.assertRegex("The account is locked due to 5 failed logins.", locked)
        self.assertEqual(re.search(left, "(10 minutes left to unlock)")[1], "10")
        self.assertEqual(re.search(left, "(1 minute left to unlock)")[1], "1")
        heard = patch[patch.index("+            if (!responseRequired && GreeterState.hearLock(message)) {"):]
        self.assertLess(heard.index("currentAuthMessage()"), heard.index("answerPasswordChange(message"))
        theirs = "Too many failed attempts - account may be locked"  # its French is there already
        for text in set(re.findall(r'^\+.*I18n\.tr\("([^"]+)"\)', patch, re.MULTILINE)) - {theirs}:
            self.assertIn(f'+  "{text}": {{', patch, "it has no French text")

    def test_common_wifi_cards_have_their_firmware(self):
        """Without it the card is there and no network ever shows (D60)."""
        cards = {f"linux-firmware-{maker}" for maker in ("atheros", "broadcom", "mediatek", "realtek")}
        self.assertLessEqual(cards, packages())

    def test_dock_holds_only_installed_apps(self):
        """An app that is not installed shows as a letter."""
        session = json.loads((SHARE / "beonux/dms/session.json").read_text(encoding="utf-8"))
        pins = session["dockPins"]["dock"]
        self.assertEqual(pins, ["org.gnome.Nautilus", "org.beonux.Browser", "org.beonux.Terminal", "io.github.kolunmi.Bazaar", "org.beonux.Settings"])

    def test_dock_keeps_a_place_for_a_browser(self):
        """The order is the owner's: files, the launcher, the browser. Without a browser, the place opens the welcome."""
        settings = json.loads((SHARE / "beonux/dms/settings.json").read_text(encoding="utf-8"))
        order = settings["dockConfigs"][0]["order"]
        self.assertEqual(order[:3], ["pin:org.gnome.Nautilus", "dock_launcher", "pin:org.beonux.Terminal"])
        entry = (SHARE / "applications/org.beonux.Browser.desktop").read_text(encoding="utf-8")
        self.assertIn("\nExec=dms ipc call welcome open\n", entry)
        self.assertIn("\nNoDisplay=true\n", entry)

    def test_the_launcher_has_one_settings_app(self):
        """System Settings is the app of beonux-settings, from its own package. The shell offers none of its own."""
        self.assertFalse((SHARE / "applications/beonux-ctl.desktop").exists())
        self.assertIn("beonux-system-settings", packages())
        recipe = (ROOT / "packages/beonux-system-settings/PKGBUILD").read_text(encoding="utf-8")
        self.assertRegex(recipe, r"(?m)^_settings=(?!0{40})[0-9a-f]{40}$")

    def test_choices_in_settings_are_loaded(self):
        """A choice that is saved and never loaded looks as if it worked."""
        lines = [line for line in niri_config().splitlines() if line.startswith("include ")]
        self.assertTrue(all("optional=true" in line for line in lines), "niri must start without these files")
        files = [line.split('"')[1] for line in lines]
        for name in ("input", "cursor", "binds", "outputs"):
            self.assertIn(f"dms/{name}.kdl", files)
        for name in ("windows", "input", "displays", "shortcuts"):
            self.assertIn(f"beonux/{name}.kdl", files)
        self.assertLess(files.index("dms/input.kdl"), files.index("beonux/input.kdl"), "the later one wins")
        self.assertLess(files.index("beonux/displays.kdl"), files.index("dms/outputs.kdl"), "the first one wins")

    def test_the_apps_the_owner_asked_for_are_there(self):
        """An app store, disks, documents and two editors. Chrome comes from the store, so no second browser."""
        self.assertLessEqual({"flatpak", "bazaar", "gnome-disk-utility", "neovim", "nano"}, packages())
        self.assertFalse({"brave-bin", "chromium", "firefox"} & packages())

    def test_documents_and_text_open_in_an_installed_app(self):
        """GTK cannot start a terminal program itself, so Neovim's entry opens ours."""
        defaults = (SHARE / "applications/mimeapps.list").read_text(encoding="utf-8")
        self.assertIn("application/pdf=org.beonux.Preview.desktop;org.gnome.Papers.desktop;", defaults)
        self.assertIn("text/plain=org.beonux.Notepad.desktop;org.neovim.nvim.desktop;", defaults)
        entry = (SHARE / "applications/org.neovim.nvim.desktop").read_text(encoding="utf-8")
        for line in ("Exec=beonux-terminal --class org.beonux.Terminal.Editor -e nvim %F", "StartupWMClass=org.beonux.Terminal.Editor"):
            self.assertIn(f"{line}\n", entry, "the dock knows its window by this")
        self.assertIn("Terminal=false", entry)
        notepad = (SHARE / "applications/org.beonux.Notepad.desktop").read_text(encoding="utf-8")
        self.assertIn(r'Exec=sh -c "exec dms ipc call notepad editFile \\"\\$1\\"" notepad %f' "\n", notepad, "a program that gives no file opens the notes")
        for kind in re.search(r"^MimeType=(.+);$", notepad, re.MULTILINE)[1].split(";"):
            self.assertIn(f"\n{kind}=org.beonux.Notepad.desktop;", defaults)

    def test_stylesheets_and_both_shell_types_offer_the_two_installed_editors(self):
        """The desktop image and older MIME databases use different names for shell scripts."""
        folder = SHARE / "applications"
        defaults = (folder / "mimeapps.list").read_text().splitlines()
        editors = ("org.beonux.Notepad.desktop", "org.neovim.nvim.desktop")
        for kind in ("text/css", "text/x-shellscript", "application/x-shellscript"):
            with self.subTest(kind=kind):
                self.assertIn(f"{kind}={';'.join(editors)};", defaults)
                for editor in editors:
                    line = next(line for line in (folder / editor).read_text().splitlines() if line.startswith("MimeType="))
                    self.assertIn(kind, line.removeprefix("MimeType=").split(";"))

    def test_pictures_and_text_open_in_an_app_that_is_there(self):
        """The first one that is named is in the image, or is Chrome, which the welcome installs."""
        defaults = (SHARE / "applications/mimeapps.list").read_text(encoding="utf-8")
        first = dict(line.split(";")[0].split("=") for line in defaults.splitlines() if "=" in line)
        kinds = [kind for kind in first if kind.startswith("image/") or kind in ("text/plain", "text/html", "application/pdf")]
        self.assertGreater(len(kinds), 8)
        there = {"org.beonux.Preview.desktop", "org.beonux.Notepad.desktop", "com.google.Chrome.desktop"}
        self.assertEqual({kind: first[kind] for kind in kinds if first[kind] not in there}, {})

    @unittest.skipUnless(shutil.which("nvim"), "needs Neovim")
    def test_neovim_shows_the_background_of_the_terminal(self):
        """In both modes. The colours a person chose stay."""
        look = ROOT / "mkosi.extra/etc/xdg/nvim/plugin/beonux.lua"
        done = subprocess.run(["nvim", "--clean", "--headless", "-l", str(ROOT / "tests/neovim_background.lua"), str(look)],
                              capture_output=True, text=True, timeout=20)
        self.assertEqual(done.returncode, 0, done.stderr + done.stdout)

    def test_the_store_waits_to_be_opened(self):
        """Nothing goes to the network at the first sign-in."""
        preset = (ROOT / "mkosi.extra/usr/lib/systemd/user-preset/10-beonux.preset").read_text(encoding="utf-8")
        self.assertIn("disable io.github.kolunmi.Bazaar.service", preset)

    def test_x11_and_a_second_wallpaper_are_left_out(self):
        """The shell draws the wallpaper, and X11 programs are not supported."""
        self.assertFalse(packages() & {"xwayland-satellite", "swaybg"})
        self.assertNotIn("spawn-at-startup", niri_config())

    def test_gtk_apps_use_our_icons(self):
        """GTK takes its icon theme from this setting, not from settings.ini."""
        defaults = configparser.ConfigParser()
        defaults.read(SHARE / "glib-2.0/schemas/90_beonux.gschema.override")
        self.assertEqual(defaults["org.gnome.desktop.interface"]["icon-theme"], "'beonux-dark'")
        self.assertIn("glib-compile-schemas", (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))

    def test_gtk_apps_follow_both_appearances(self):
        """One file holds dark and light, from the tokens. A copy of the dark one stayed dark in the light theme."""
        theme = SHARE / "beonux/theme"
        tokens = json.loads((theme / "tokens.json").read_text(encoding="utf-8"))
        css = (theme / "gtk-4.0/gtk.css").read_text(encoding="utf-8")
        dark, light = css.split("@media (prefers-color-scheme: light)")
        light = light.split(".sidebar-pane")[0]
        for name, part in (("dark", dark), ("light", light)):
            for variable, token in (("window-bg", "surface_page"), ("sidebar-bg", "surface_card"), ("popover-bg", "surface_raised"),
                                    ("window-fg", "text_primary"), ("accent-bg", "accent_fill"), ("accent", "accent")):
                with self.subTest(theme=name, variable=variable):
                    self.assertIn(f"  --{variable}-color: {tokens[name][token]};", part)
        self.assertIn(f"min-width: {tokens['sizes']['sidebar_px']}px", css)
        login = (ROOT / "mkosi.extra/usr/libexec/beonux-first-login").read_text(encoding="utf-8")
        self.assertIn('@import url("file:///usr/share/beonux/theme/gtk-4.0/gtk.css");', login)

    def test_controls_are_large_on_a_touch_screen(self):
        """A finger needs 44. Lines of Files were 34, and its X 24."""
        here = "/run/beonux/touch.css"
        theme = SHARE / "beonux/theme/gtk-4.0"
        sheet = (theme / "gtk.css").read_text(encoding="utf-8")
        self.assertLess(sheet.index(f'@import url("file://{here}");'), sheet.index("{"), "GTK reads an import only at the start")
        rule = (ROOT / "mkosi.extra/usr/lib/udev/rules.d/64-beonux-touch.rules").read_text(encoding="utf-8")
        self.assertIn('ENV{ID_INPUT_TOUCHSCREEN}=="1"', rule)
        self.assertIn(f"/usr/share/beonux/theme/gtk-4.0/touch.css {here}", rule)
        always = (ROOT / "mkosi.extra/usr/lib/tmpfiles.d/beonux-touch.conf").read_text(encoding="utf-8")
        self.assertIn(f"f {here} ", always)
        large = (theme / "touch.css").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"min-height: (\d+)px", large)), {"34", "44"})
        for control in ("headerbar button", "windowcontrols > button", "window .navigation-sidebar > row", "popover modelbutton"):
            self.assertIn(control, large)
        # The rule for every button outranks the app's own height, so it leaves those out that are large already.
        self.assertIn("window button:not(.round):not(.plain):not(.main):not(.own-size) {", large)
        self.assertNotRegex(large, r"window button \{")

    def test_no_app_draws_window_buttons(self):
        """Files and the window that asks for a file had an X, and our own windows have none (D77)."""
        settings = configparser.ConfigParser(interpolation=None)
        settings.read(SHARE / "glib-2.0/schemas/90_beonux.gschema.override")
        self.assertEqual(settings["org.gnome.desktop.wm.preferences"]["button-layout"], "''")

    def test_the_launcher_sees_the_first_app(self):
        """The shell watches only folders that are there when it starts, and Flatpak makes this one with its first app."""
        made = (ROOT / "mkosi.extra/usr/lib/tmpfiles.d/beonux-apps.conf").read_text(encoding="utf-8")
        folder = "/var/lib/flatpak/exports/share/applications"
        for path in (folder, *map(str, Path(folder).parents[:3])):
            self.assertIn(f"d {path} 0755 root root -\n", made)

    def test_terminal_opens_ready(self):
        """A window of Terminal is no login shell, so it had no prompt of ours, and zsh asked a new person questions."""
        zshrc = (ROOT / "mkosi.extra/etc/zsh/zshrc").read_text(encoding="utf-8")
        self.assertIn("\nsource /etc/profile.d/90-beonux-rust-userland.sh\n", zshrc)
        self.assertTrue((ROOT / "mkosi.extra/etc/profile.d/90-beonux-rust-userland.sh").is_file())
        self.assertIn("| seed .zshrc", (ROOT / "mkosi.extra/usr/libexec/beonux-first-login").read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("zsh"), "zsh is not here")
    def test_a_sign_in_shell_of_zsh_sets_its_prompt_as_itself(self):
        """While zsh played sh, the prompt lost its hooks: its sign stayed green after a command that failed."""
        names = ROOT / "mkosi.extra/etc/profile.d/90-beonux-rust-userland.sh"
        with tempfile.TemporaryDirectory() as folder:
            # A mise of this computer would put its own starship before this one.
            for name, says in (("starship", "echo 'echo prompt'"), ("atuin", ":"), ("mise", ":"), ("zoxide", ":")):
                program = Path(folder) / name
                program.write_text(f"#!/bin/sh\n{says}\n", encoding="utf-8")
                program.chmod(0o755)
            told = [subprocess.run(["zsh", "-fic", f"path=({folder} /usr/bin /bin); {how}"], capture_output=True, text=True, check=False,
                                   stdin=subprocess.DEVNULL).stdout for how in (f"emulate sh -c 'source {names}'", f"source {names}")]
        self.assertEqual(told, ["", "prompt\n"])

    def test_the_text_console_can_be_read(self):
        """Its colours are 7 to 1 or more on its ground, and its prompt uses signs that its letters have."""
        text = (ROOT / "mkosi.conf").read_text(encoding="utf-8")
        parts = [re.search(rf"^    vt\.default_{part}=(\S+)$", text, re.MULTILINE)[1].split(",") for part in ("red", "grn", "blu")]
        self.assertEqual([len(part) for part in parts], [16, 16, 16])

        def light(colour):
            """How bright a colour is, as WCAG counts it."""
            red, green, blue = (value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
                                for value in (int(value) / 255 for value in colour))
            return 0.2126 * red + 0.7152 * green + 0.0722 * blue + 0.05
        ground, *others = map(light, zip(*parts))
        self.assertGreaterEqual(min(others) / ground, 7)
        theme = ROOT / "mkosi.extra/usr/share/beonux/theme"
        window, console = (tomllib.loads((theme / name).read_text(encoding="utf-8")) for name in ("starship.toml", "starship-console.toml"))
        self.assertTrue((theme / "starship-console.toml").read_text(encoding="utf-8").isascii())
        self.assertEqual(console["git_branch"].pop("symbol"), "")
        console["character"] = {name: sign.replace(">", "❯") for name, sign in console["character"].items()}
        self.assertEqual(console, window)

    @unittest.skipUnless(shutil.which("zsh"), "zsh is not here")
    def test_a_console_shows_a_prompt_and_asks_nothing(self):
        """Who signed in on a text console saw the questions of zsh, and the text of a command as the prompt."""
        zshrc = ROOT / "mkosi.extra/etc/zsh/zshrc"
        told = subprocess.run(["zsh", "-fc", f"emulate sh -c true; unsetopt prompt_subst; source {zshrc} 2>/dev/null; "
                               "zsh-newuser-install; [[ -o prompt_subst ]] && whence -w zsh-newuser-install"],
                              capture_output=True, text=True, check=False).stdout
        self.assertEqual(told.strip(), "zsh-newuser-install: function")

    def test_curl_saves_on_a_stick(self):
        """The profile of curl allows the home folder only. Ours adds what the person mounted, and nothing of others."""
        rules = (ROOT / "mkosi.extra/etc/apparmor.d/local/curl").read_text(encoding="utf-8").splitlines()
        self.assertEqual([rule for rule in rules if not rule.startswith("#")], ["owner /run/media/*/** rw,"])

    def test_software_update_opens_one_window(self):
        """Its entry named a terminal and asked for another one, so two opened. The dock knows the window by its class."""
        entry = (SHARE / "applications/org.beonux.Update.desktop").read_text(encoding="utf-8").splitlines()
        for line in ("Name=Software Update", "Name[fr]=Mise à jour logicielle", "Terminal=false", "StartupWMClass=org.beonux.Update",
                     "Exec=beonux-terminal --class org.beonux.Update -e /usr/bin/beonux-update"):
            self.assertIn(line, entry)

    def test_headings_of_a_table_can_be_read(self):
        """GTK gives them 40 per cent of the colour of text, 2.3 to 1 in light mode."""
        css = (SHARE / "beonux/theme/gtk-4.0/gtk.css").read_text(encoding="utf-8")
        for table in ("columnview", "treeview.view"):
            share = re.search(re.escape(table) + r" > header > button > box[^{]*\{[^}]*currentColor (\d+)%", css)
            self.assertIsNotNone(share, table)
            self.assertGreaterEqual(int(share[1]), 90)

    def test_a_window_without_focus_keeps_its_colours(self):
        """libadwaita draws these parts of it at half of their colour."""
        css = (SHARE / "beonux/theme/gtk-4.0/gtk.css").read_text(encoding="utf-8")
        parts = re.search(r"([^}/]*:backdrop[^}]*)\{ filter: none; \}", css)[1]
        for part in ("headerbar", ".top-bar", ".bottom-bar", "tabbar .box", "searchbar", "actionbar", "banner"):
            self.assertRegex(parts, rf"{re.escape(part)}[^,]*:backdrop > [a-z*]+")

    def test_no_key_ends_the_session_at_once(self):
        """Signing out closes every app with what is not saved, so a key only opens the menu that asks."""
        keys = self.keys()
        self.assertNotIn("quit", keys.values())
        self.assertEqual(keys["Mod+Shift+Q"], keys["Ctrl+Alt+Delete"])
        self.assertIn('"lock" "lock"', keys["Mod+Escape"])
        for number in "12345":
            self.assertEqual(keys[f"Mod+Alt+Ctrl+{number}"], f"move-column-to-workspace {number}")

    @staticmethod
    def keys():
        """Every key of the desktop and what it does."""
        return dict(re.findall(r"(?m)^    ((?:\w+\+)*\w+)(?: [a-z-]+=(?:\w+|\"[^\"]*\"))* \{ (.*); \}$", niri_config()))

    def test_super_alone_stays_free_for_apps(self):
        """Super and a letter is Control and that letter in an app, so only these few are the desktop's."""
        self.assertIn("super-for-apps", niri_config())
        alone = {key for key in self.keys() if re.fullmatch(r"Mod\+\w+", key)}
        self.assertEqual(alone, {"Mod+Space", "Mod+Return", "Mod+Tab", "Mod+Q", "Mod+M", "Mod+H", "Mod+Escape"})

    def test_what_is_typed_at_once_reaches_the_launcher(self):
        """The key says that it opens something to type into; the letters wait for it."""
        self.assertRegex(niri_config(), r"(?m)^    Mod\+Space .*types-into=true")

    def test_every_shortcut_has_a_name(self):
        """The sign on the screen and the page in Settings say what a key does."""
        binds = niri_config().split("\nbinds {", 1)[1]
        nameless = [line for line in binds.splitlines() if re.match(r"    \S*\+", line) and "hotkey-overlay-title" not in line]
        self.assertEqual(nameless, [])

    def test_the_manual_lists_every_shortcut(self):
        """By the same names, so that a new key is not forgotten there."""
        manual = (ROOT / "docs/USER-MANUAL.md").read_text(encoding="utf-8")
        names = set(re.findall(r'(?m)^    \w+\+.*hotkey-overlay-title="([^"]+?)(?: \d)?"', niri_config()))
        self.assertEqual([name for name in names if not re.search(rf"\| {re.escape(name)}(?:, by its number)? \|", manual)], [])

    def test_no_letter_has_edges_in_colour(self):
        """Neither on the desktop nor at the login screen: Qt would draw them red and blue."""
        for file in ("mkosi.postinst", "mkosi.extra/usr/lib/systemd/user/dms.service.d/beonux.conf"):
            self.assertIn("QSG_DISTANCEFIELD_ANTIALIASING=gray", (ROOT / file).read_text(encoding="utf-8"), file)

    def test_three_corners_of_the_screen_do_something(self):
        """All windows, the windows of this app, and the desktop."""
        corners = re.search(r"hot-corners \{([^}]*)\}", niri_config())[1].split()
        self.assertEqual(corners, ["bottom-left", '"windows"', "bottom-right", '"app"', "top-right", '"desktop"'])

    def test_the_image_has_no_second_way_to_update(self):
        """Beonux is updated as a whole image: no notifier, no list of mirrors, no store in the settings of pacman."""
        self.assertEqual({"cachy-update", "cachyos-keyring", "cachyos-mirrorlist", "cachyos-v4-mirrorlist"} & packages(), set())
        self.assertNotIn("Include", (ROOT / "mkosi.extra/etc/pacman.conf").read_text(encoding="utf-8"))
        self.assertIn("mask archlinux-keyring-wkd-sync.timer", (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))

    def test_no_start_waits_for_a_network(self):
        """systemd-networkd switches this service on with itself, so only a mask keeps it off."""
        self.assertIn("mask systemd-networkd-wait-online.service", (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))

    def test_only_languages_that_can_be_chosen_keep_their_texts(self):
        """The texts of all others took 200 MB, and nobody can add a language to a signed system."""
        postinst = (ROOT / "mkosi.postinst").read_text(encoding="utf-8")
        chosen = set(re.findall(r"([a-z]{2})_[A-Z]{2}\\\.UTF-8 UTF-8", postinst))
        kept = re.search(r"! -regex '\.\*/\(([a-z|]+)\)", postinst)[1]
        self.assertEqual(set(kept.split("|")), chosen)


if __name__ == "__main__":
    unittest.main()
