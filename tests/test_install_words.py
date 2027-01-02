#!/usr/bin/env python3
"""Every text of the installer has a French one, and the table holds no others."""

import fcntl
import os
import pty
import re
import select
import struct
import subprocess
import tempfile
import termios
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CRATE = ROOT / "cli/beonux-install"
WINDOW = ROOT / "mkosi.extra/usr/libexec/beonux-install-window"
ASK = WINDOW.with_name("beonux-ask")
# sudo asks up to three times, and then says so in English. "good" is the password.
SUDO = """for _ in 1 2 3; do [ "$("$SUDO_ASKPASS")" = good ] && exit; echo "sudo: try again" >&2; done
echo "sudo: maximum 3 incorrect authentication attempts" >&2; exit 1"""
# A sentence, a question or a part of one. Programs, paths and options look different.
FOR_PEOPLE = re.compile(
    r"(?:[A-Z][a-z]* .*|[A-Z][a-z]+)[.:?]|\{\} .*[a-z]{2}.*\.|(?:is|cannot|has) (?:not a|only|written|be|smaller|in|the same) [a-z0-9 GB]+"
)
# Several sentences that are found one by one.
JOINED = re.compile(r"(?<=\.) (?:Nothing was changed\.|Write the USB stick again\.)(?: \{\})?")


def texts():
    """The texts between quotes in the program, without its tests, and with {} for each gap."""
    for file in sorted(set((CRATE / "src").glob("*.rs")) - set((CRATE / "src").glob("*_tests.rs"))):
        source = file.read_text(encoding="utf-8").split("#[cfg(test)]")[0]
        source = re.sub(r"^\s*//.*$", "", source, flags=re.MULTILINE).replace("'\"'", "")
        for found in re.findall(r'"((?:[^"\\]|\\.)*)"', source, re.DOTALL):
            text = re.sub(r"\{[^{}]*\}", "{}", re.sub(r"\\\n\s*", "", found))
            yield from text.split("\\n")


def sentences(text):
    """What is looked up. A text of several is one piece, unless another sentence follows it."""
    alone = JOINED.sub("", text)
    return [alone] if alone == text else re.split(r"(?<=\.) ", alone)


def table():
    """English and French."""
    lines = (CRATE / "languages/fr.txt").read_text(encoding="utf-8").splitlines()
    return dict(line.split(" = ", 1) for line in lines if not line.startswith("#"))


class InstallWordsTests(unittest.TestCase):
    """What a person reads while Beonux is installed."""

    def test_english_and_french_have_the_same_texts(self):
        """A new text without a French one fails here, and so does one that is gone."""
        said = {text for whole in texts() for text in sentences(whole) if FOR_PEOPLE.fullmatch(text)}
        said = {f"{{}} {text}" if text.startswith(("is ", "cannot ", "has ")) else text for text in said}
        # Rows of numbers, a sentence with one part or two, and two sentences that follow others.
        said -= {"{} {}."}
        said |= {"{} GB", "  {}  {}  {} GB", "  {}  {}  {} GB  {}", "{} is ready for {} ({}, {}).", "Everything on {} ({}, {}) will be erased."}
        said |= {"Write the USB stick again.", "Nothing was changed.", "“{}”"}
        self.assertEqual(sorted(said ^ set(table())), [])

    def test_a_gap_stays_a_gap(self):
        """Nothing that the computer puts in may be lost."""
        for english, french in table().items():
            self.assertEqual(english.count("{}"), french.count("{}") + french.count("{*}"), english)

    def window(self, installer, wide=60, installed=False, asks=":", typed=""):
        """What a person sees in a window of this width, with these in place of the installer and sudo's question."""
        with tempfile.TemporaryDirectory() as folder:
            mark = Path(folder, "installed")
            if installed:
                mark.touch()
            sudo = f'if [ "$*" = "-A -v" ]; then\n{asks}\nelse\n{installer}\nfi'
            for name, does in (("dms", ":"), ("sudo", sudo)):
                program = Path(folder, name)
                program.write_text(f"#!/bin/sh\n{does}\n", encoding="utf-8")
                program.chmod(0o755)
            ours, theirs = pty.openpty()
            fcntl.ioctl(theirs, termios.TIOCSWINSZ, struct.pack("4H", 24, wide, 0, 0))
            os.write(ours, typed.encode())
            env = dict(
                os.environ,
                PATH=f"{folder}:{os.environ['PATH']}",
                LANG="fr_FR.UTF-8",  # bash warns about LC_ALL on a computer without French
                LC_ALL="",
                LC_MESSAGES="",
                BEONUX_INSTALLED=str(mark),
                BEONUX_ASK=str(ASK),
                TMPDIR=folder,
            )
            shown = subprocess.Popen(  # noqa: S603
                ["bash", str(WINDOW)], stdin=theirs, stdout=theirs, stderr=theirs, env=env,  # noqa: S607
                start_new_session=True, preexec_fn=lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0),  # noqa: PLW1509
            )  # fmt: skip
            seen = b""
            while b"fermer cette" not in seen and select.select([ours], [], [], 20)[0]:
                seen += os.read(ours, 4096)
            with self.assertRaises(subprocess.TimeoutExpired, msg="it closes before anybody has read it"):
                shown.wait(0.3)
            os.write(ours, b"\n")  # the key that closes the window
            for _ in range(400):  # a terminal of macOS waits until all is read
                if shown.poll() is None and select.select([ours], [], [], 0.05)[0]:
                    seen += os.read(ours, 4096)
            self.assertEqual(shown.wait(20), 0, seen)
            self.assertEqual(list(Path(folder).glob("tmp*")), [], "its notes stay behind")
            os.close(ours)
            os.close(theirs)
        return seen.decode()

    def test_the_window_breaks_lines_between_words(self):
        """It cut "sera effacé" in the middle."""
        seen = self.window("echo installs")
        self.assertIn("installs", seen)
        self.assertNotIn("arrêtée", seen)
        lines = seen.split("\a", 1)[1].splitlines()
        self.assertTrue(all(len(line) <= 60 for line in lines), lines)
        self.assertIn("de ce disque sera effacé.", " ".join(lines))

    def test_a_key_typed_too_early_does_not_close_the_window(self):
        """Somebody who pressed Return once more never read that Beonux is installed."""
        for typed in ("\n", "\n\n\n", "yes\n", "half a line"):
            with self.subTest(typed):
                self.assertIn("installs", self.window("echo installs", typed=typed))

    def test_the_window_says_that_it_was_stopped(self):
        """Control and C before the disk is written; the window stays open."""
        for stops in ({"asks": "kill -INT $PPID; exit 1"}, {"installer": "exit 130"}):
            seen = " ".join(self.window(**{"installer": "echo installs", **stops}).split())
            self.assertIn("Rien n’a été modifié.", seen, stops)
            self.assertIn("fermer cette fenêtre", seen)
        self.assertNotIn("Rien n’a été modifié.", self.window("exit 1"))

    def test_the_window_does_not_deny_an_installation(self):
        """Control and C at the recovery key: the disk is written by then."""
        seen = " ".join(self.window("exit 130", installed=True).split())
        self.assertIn("Beonux est installé", seen)
        self.assertNotIn("Rien n’a été modifié", seen)

    def test_the_window_asks_for_the_password_in_french(self):
        """sudo asked with "[sudo: Mot de passe : ] Password:"."""
        seen = self.window("echo installs", asks=SUDO, typed="bad\ngood\n")
        self.assertEqual(seen.count("Mot de passe : \r\n"), 2, seen)
        self.assertEqual(seen.count("Ce mot de passe n’est pas le bon."), 1)
        self.assertIn("installs", seen)
        self.assertNotIn("sudo", seen)
        self.assertNotIn("arrêtée", seen)

    def test_three_wrong_passwords_change_nothing(self):
        """sudo said it in English, and nobody said that the disk is as it was."""
        seen = self.window("echo installs", asks=SUDO, typed="a\nb\nc\n")
        self.assertIn("faux trois fois", seen)
        self.assertIn("Rien n’a été modifié.", " ".join(seen.split()))
        self.assertNotIn("sudo", seen)
        self.assertNotIn("installs", seen)

    def test_another_refusal_of_sudo_is_shown(self):
        """Such as an account that may not install."""
        seen = self.window("echo installs", asks="echo 'not an administrator' >&2; exit 1")
        self.assertIn("not an administrator", seen)
        self.assertIn("Rien n’a été modifié.", " ".join(seen.split()))

    def test_the_window_says_which_installation_it_means(self):
        """The one before may have ended without its key; Control and C at the password stops only this one."""
        for installed in (False, True):
            seen = " ".join(self.window("echo installs", asks="kill -INT $PPID; exit 1", installed=installed).split())
            self.assertIn("Rien n’a été modifié.", seen)
            self.assertNotIn("Beonux est installé et", seen)
            self.assertEqual("Beonux est déjà sur un disque" in seen, installed)


if __name__ == "__main__":
    unittest.main()
