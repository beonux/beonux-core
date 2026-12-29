#!/usr/bin/env python3
"""Commands in the terminal: the modern tools answer the plain ones, and a
command with options runs the program that it names.
"""

import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE = ROOT / "mkosi.extra/etc/profile.d/90-beonux-rust-userland.sh"
TOOLS = "eza ls bat cat rg grep fd find dust du duf df procs ps btop top gping ping doggo dig difft diff".split()


class TerminalCommandTests(unittest.TestCase):
    """What runs for a line that a person types."""

    def setUp(self):
        """Programs that say their name and what they were given."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        for name in TOOLS:
            tool = self.folder / name
            tool.write_text(f'#!/bin/sh\necho {name} "$@"\n', encoding="utf-8")
            tool.chmod(0o755)

    def answers(self, shell, lines):
        """What an interactive shell runs for these lines."""
        options = {"bash": ["--norc", "--noprofile"], "zsh": ["-f"]}[shell]
        script = "\n".join([f'PATH="{self.folder}"', f'. "{PROFILE}"', *lines, "exit"]) + "\n"
        command = [shutil.which(shell), *options, "-i"]
        done = subprocess.run(command, input=script, capture_output=True, text=True, timeout=20, check=False)
        return [line for line in done.stdout.splitlines() if line.split(" ")[0].split("%")[-1] in TOOLS]

    def test_options_run_the_program_that_was_named(self):
        """In both shells; "ps aux" has no dash, and "find ." means a folder."""
        lines = {
            "cat notes": "bat notes",
            "cat -v notes": "cat -v notes",
            "cat 'my -notes'": "bat my -notes",
            "ls": "eza",
            "ls -lt": "ls -lt",
            "ps": "procs",
            "ps aux": "ps aux",
            "find": "fd",
            "find . -name x": "find . -name x",
            "find .": "find .",
            "grep word notes": "rg word notes",
            "grep -rn word .": "grep -rn word .",
            "df -h": "df -h",
            "dig +short example.org": "dig +short example.org",
            "diff -u a b": "diff -u a b",
            "ping -c 1 example.org": "ping -c 1 example.org",
            "htop": None,
        }
        wanted = [answer for answer in lines.values() if answer]
        for shell in filter(shutil.which, ("bash", "zsh")):
            with self.subTest(shell=shell):
                self.assertEqual(self.answers(shell, lines), wanted)


if __name__ == "__main__":
    unittest.main()
