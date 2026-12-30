"""The settings files of the image: each can be read, and those that protect the computer say what they must.

They came from beonux-settings, which checked its own copies and not the files of the image.
"""

import configparser
import json
import os
import re
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXTRA = ROOT / "mkosi.extra"
SHARE = EXTRA / "usr/share/beonux"
ACTIONS = {"d", "D", "e", "f", "f+", "F", "w", "w+", "C", "L", "L+", "z", "Z", "r", "R", "x"}


def read(name: str) -> str:
    """A file of the image."""
    return (EXTRA / name).read_text(encoding="utf-8")


def lines(path: Path) -> list[str]:
    """What a file says, without its notes."""
    text = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return [line for line in text if line and line[0] not in "#;"]


def niri() -> str:
    """The settings of the window manager."""
    return (SHARE / "niri/config.kdl").read_text(encoding="utf-8")


class FormTests(unittest.TestCase):
    """A file with a fault in its form is ignored by the program that reads it, and nobody sees it."""

    def files(self, pattern: str) -> list[Path]:
        """All files of one kind. None at all is a fault as well."""
        found = sorted(path for path in EXTRA.glob(pattern) if path.is_file())
        self.assertTrue(found, pattern)
        return found

    def test_every_json_and_toml_file_can_be_read(self):
        """Each has the form of its name."""
        for path in self.files("**/*.json"):
            with self.subTest(path.name):
                json.loads(path.read_text(encoding="utf-8"))
        for path in self.files("**/*.toml"):
            with self.subTest(path.name):
                tomllib.loads(path.read_text(encoding="utf-8"))

    def test_kernel_settings_are_set_once(self):
        """The last of two would win without a word."""
        keys = []
        for path in self.files("usr/lib/sysctl.d/*.conf"):
            for line in lines(path):
                self.assertRegex(line, r"^[a-z0-9_./-]+ *= *\S")
                keys.append(line.split("=")[0].strip())
        self.assertEqual(sorted(keys), sorted(set(keys)))

    def test_every_program_in_the_launcher_has_a_name_and_a_command(self):
        """The launcher leaves out one without a name or a command."""
        for path in self.files("usr/share/**/*.desktop"):
            parser = configparser.ConfigParser(interpolation=None)
            parser.optionxform = str
            parser.read(path, encoding="utf-8")
            with self.subTest(path.name):
                self.assertEqual([key for key in ("Type", "Name", "Exec") if not parser["Desktop Entry"].get(key)], [])

    def test_every_line_for_systemd_and_udev_is_understood(self):
        """systemd and udev pass over a line that they do not understand."""
        for path in [*self.files("**/systemd/**/*.service"), *self.files("**/systemd/**/*.conf"), *self.files("**/systemd/**/*.network")]:
            parser = configparser.ConfigParser(interpolation=None, strict=False, allow_no_value=False)
            with self.subTest(path.name):
                parser.read(path, encoding="utf-8")
                self.assertTrue(parser.sections())
        for path in self.files("usr/lib/udev/rules.d/*.rules"):
            with self.subTest(path.name):
                self.assertTrue(lines(path))
                self.assertEqual([line for line in lines(path) if "=" not in line], [])
        for path in self.files("usr/lib/tmpfiles.d/*.conf"):
            with self.subTest(path.name):
                kinds = {re.sub(r"[-!=~^$?]+$", "", line.split()[0]) for line in lines(path)}
                self.assertEqual(kinds - ACTIONS, set())


class ProtectionTests(unittest.TestCase):
    """What keeps others out."""

    def test_nothing_comes_in_by_itself(self):
        """The firewall drops what it does not know, and the server for SSH is off."""
        firewall = read("etc/nftables.conf")
        for chain in ("input", "forward"):
            self.assertRegex(firewall, rf"hook {chain} priority filter; policy drop;")
        preset = lines(EXTRA / "usr/lib/systemd/system-preset/10-beonux.preset")
        self.assertIn("disable sshd.service", preset)
        self.assertIn("enable nftables.service", preset)

    def test_the_kernel_hides_and_refuses(self):
        """Without these, a program could look into another one or into the kernel."""
        said = dict(re.split(r" *= *", line, maxsplit=1) for line in lines(EXTRA / "usr/lib/sysctl.d/99-beonux-hardening.conf"))
        wanted = {"kernel.kptr_restrict": "2", "kernel.yama.ptrace_scope": "2", "net.ipv4.tcp_syncookies": "1"}
        self.assertEqual({key: said.get(key) for key in wanted}, wanted)

    def test_ssh_prefers_keys_that_last(self):
        """The first choice is the exchange that a later quantum computer cannot undo."""
        choice = re.search(r"(?m)^\s*KexAlgorithms\s+\^?([^,\s]+)", read("etc/ssh/ssh_config.d/10-beonux-pqc.conf"))
        self.assertIsNotNone(choice)
        self.assertEqual(choice[1], "mlkem768x25519-sha256")


class LookTests(unittest.TestCase):
    """What a new account starts with."""

    def test_a_failure_is_told_once_and_not_at_each_start(self):
        """systemd calls OnFailure= at every automatic start too, unless RestartMode= is direct."""
        told = [path for path in EXTRA.glob("usr/lib/systemd/**/*.*") if path.is_file() and "\nOnFailure=" in path.read_text(encoding="utf-8")]
        self.assertTrue(told)
        for path in told:
            self.assertIn("RestartMode=direct", lines(path), path)
        window = lines(EXTRA / "usr/lib/systemd/user/beonux-desktop-stopped.service")
        self.assertTrue([line for line in window if line.startswith("ExecCondition=") and "start-limit-hit" in line])

    def test_the_print_window_names_each_printer_once(self):
        """GTK also offers the command lpr, which leads to the same printers and says nothing to a person."""
        self.assertIn("gtk-print-backends=cups,file", lines(SHARE / "theme/gtk-4.0/settings.ini"))

    def test_only_the_shell_blurs_its_panels(self):
        """A rule of the window manager would blur whole surfaces and cover the edges of windows."""
        rules = re.findall(r"^layer-rule \{\n(.*?)^\}", niri(), re.DOTALL | re.MULTILINE)
        self.assertTrue(rules)
        self.assertEqual([rule for rule in rules if "blur true" in rule], [])
        self.assertIs(json.loads(read("usr/share/beonux/dms/settings.json"))["blurEnabled"], True)

    def test_every_part_uses_the_same_font(self):
        """The shell, the apps, the terminal and the design tokens agree."""
        settings = json.loads(read("usr/share/beonux/dms/settings.json"))
        tokens = json.loads(read("usr/share/beonux/theme/tokens.json"))["typography"]
        self.assertEqual({settings["fontFamily"], tokens["ui_sans"]}, {"Beonux Sans"})
        self.assertEqual({settings["monoFontFamily"], tokens["mono"]}, {"Beonux Sans Mono"})
        self.assertIn("gtk-font-name=Beonux Sans ", read("usr/share/beonux/theme/gtk-4.0/settings.ini"))
        self.assertRegex(read("etc/fonts/conf.d/60-beonux.conf"),
                         r"<family>monospace</family>\s*<prefer>\s*<family>Beonux Sans Mono</family>")


class FirstLoginTests(unittest.TestCase):
    """The first sign-in, with this repository in the place of the image."""

    def sign_in(self, folder: Path) -> Path:
        """Run the script as a person whose home is empty or not, and give the home back."""
        script = read("usr/libexec/beonux-first-login")
        for place in ("/usr/share/beonux", "/etc/fonts"):
            script = script.replace(f" {place}/", f" {EXTRA}{place}/")
        (folder / "first-login").write_text(script, encoding="utf-8")
        home = folder / "home"
        home.mkdir(exist_ok=True)
        env = {"HOME": str(home), "PATH": os.environ["PATH"]}
        subprocess.run(["bash", str(folder / "first-login")], env=env, check=True, capture_output=True)
        return home

    def test_it_fills_what_is_missing_and_changes_nothing(self):
        """A second sign-in leaves alone what the person wrote."""
        with tempfile.TemporaryDirectory() as folder:
            home = self.sign_in(Path(folder))
            for name in ("Applications", ".config/niri/config.kdl", ".config/dms/settings.json", ".local/state/dms/session.json",
                         ".config/yazi/theme.toml", ".config/starship.toml", ".config/mise/config.toml",
                         ".config/tealdeer/config.toml",
                         ".config/fontconfig/conf.d/60-beonux.conf", ".config/gtk-4.0/gtk.css", ".config/gtk-4.0/settings.ini",
                         ".config/gtk-3.0/settings.ini", ".zshrc"):
                self.assertTrue((home / name).exists(), name)
            files = [path for path in home.rglob("*") if path.is_file() and not path.is_symlink()]
            for path in files:
                path.write_text("mine\n", encoding="utf-8")
            self.sign_in(Path(folder))
            self.assertEqual([path.name for path in files if path.read_text(encoding="utf-8") != "mine\n"], [])

    def test_a_file_that_was_cut_short_is_written_again(self):
        """It lies beside its place, and never counts as there."""
        with tempfile.TemporaryDirectory() as folder:
            half = Path(folder) / "home/.config/starship.toml.new"
            half.parent.mkdir(parents=True)
            half.write_text("hal", encoding="utf-8")
            home = self.sign_in(Path(folder))
            self.assertEqual((home / ".config/starship.toml").read_bytes(), (EXTRA / "usr/share/beonux/theme/starship.toml").read_bytes())
            self.assertEqual(list(home.rglob("*.new")), [])


if __name__ == "__main__":
    unittest.main()
