#!/usr/bin/env python3
"""Every text of the installer has a French one, and the table holds no others."""

import fcntl
import os
import pty
import re
import struct
import subprocess
import tempfile
import termios
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CRATE = ROOT / "cli/beonux-install"
WINDOW = ROOT / "mkosi.extra/usr/libexec/beonux-install-window"
# A sentence, a question or a part of one. Programs, paths and options look different.
FOR_PEOPLE = re.compile(
    r"(?:[A-Z][a-z]* .*|[A-Z][a-z]+)[.:?]|\{\} .*[a-z]{2}.*\.|(?:is|cannot) (?:not a|only|written|be|smaller|in) [a-z0-9 GB]+"
)
# Several sentences that are found one by one.
JOINED = re.compile(r"(?<=\.) (?:Nothing was changed\.|Write the USB key again\.)(?: \{\})?")


def texts():
    """The texts between quotes in the program, without its tests, and with {} for each gap."""
    for file in sorted(set((CRATE / "src").glob("*.rs")) - {CRATE / "src/install_tests.rs"}):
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
        said = {f"{{}} {text}" if text.startswith(("is ", "cannot ")) else text for text in said}
        # Rows of numbers, a sentence with one part or two, and two sentences that follow others.
        said -= {"{} {}."}
        said |= {"{} GB", "  {}  {}  {} GB", "  {}  {}  {} GB  {}", "{} is ready for {} ({}, {})."}
        said |= {"Write the USB key again.", "Nothing was changed."}
        self.assertEqual(sorted(said ^ set(table())), [])

    def test_a_gap_stays_a_gap(self):
        """Nothing that the computer puts in may be lost."""
        for english, french in table().items():
            self.assertEqual(english.count("{}"), french.count("{}") + french.count("{*}"), english)

    def window(self, installer, wide=60, installed=False):
        """What a person sees in a window of this width, with this in place of the installer."""
        with tempfile.TemporaryDirectory() as folder:
            mark = Path(folder, "installed")
            if installed:
                mark.touch()
            for name, does in (("dms", ":"), ("sudo", installer)):
                program = Path(folder, name)
                program.write_text(f"#!/bin/sh\n{does}\n", encoding="utf-8")
                program.chmod(0o755)
            ours, theirs = pty.openpty()
            fcntl.ioctl(theirs, termios.TIOCSWINSZ, struct.pack("4H", 24, wide, 0, 0))
            os.write(ours, b"\n")  # the key that closes the window
            env = dict(os.environ, PATH=f"{folder}:{os.environ['PATH']}", LC_ALL="fr_FR.UTF-8",
                       BEONUX_INSTALLED=str(mark))
            done = subprocess.run(  # noqa: S603
                ["bash", str(WINDOW)], stdin=theirs, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,  # noqa: S607
                env=env, check=False, timeout=20,
            )  # fmt: skip
            os.close(ours)
            os.close(theirs)
        return done.stdout.decode()

    def test_the_window_breaks_lines_between_words(self):
        """It cut "sera effacé" in the middle."""
        seen = self.window("echo installs")
        self.assertIn("installs", seen)
        self.assertNotIn("arrêtée", seen)
        lines = seen.split("\a", 1)[1].splitlines()
        self.assertTrue(all(len(line) <= 60 for line in lines), lines)
        self.assertIn("de ce disque sera effacé.", " ".join(lines))

    def test_the_window_says_that_it_was_stopped(self):
        """Control and C before the disk is written; the window stays open."""
        for stops in ("kill -INT $PPID; exit 1", "exit 130"):
            seen = " ".join(self.window(stops).split())
            self.assertIn("Rien n’a été modifié.", seen, stops)
            self.assertIn("fermer cette fenêtre", seen)
        self.assertNotIn("Rien n’a été modifié.", self.window("exit 1"))

    def test_the_window_does_not_deny_an_installation(self):
        """Control and C at the recovery key: the disk is written by then."""
        seen = " ".join(self.window("exit 130", installed=True).split())
        self.assertIn("Beonux est installé", seen)
        self.assertNotIn("Rien n’a été modifié", seen)

    def test_the_window_asks_for_the_password_in_french(self):
        """sudo asked with "Password:"."""
        self.assertIn("(Mot de passe : )", self.window('echo "($SUDO_PROMPT)"'))

    def test_the_window_says_which_installation_it_means(self):
        """The one before may have ended without its key; Control and C at the password stops only this one."""
        for installed in (False, True):
            seen = " ".join(self.window("kill -INT $PPID; exit 1", installed=installed).split())
            self.assertIn("Rien n’a été modifié.", seen)
            self.assertNotIn("Beonux est installé et", seen)
            self.assertEqual("Beonux est déjà sur un disque" in seen, installed)


if __name__ == "__main__":
    unittest.main()
