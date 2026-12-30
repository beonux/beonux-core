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
FISH = ROOT / "mkosi.extra/etc/fish/conf.d/90-beonux-names.fish"
GIT = ROOT / "mkosi.extra/etc/gitconfig"
TOOLS = "eza ls bat cat rg grep fd find dust du duf df procs ps btm top gping ping doggo dig difft diff tldr sd sed".split()
SHELLS = {"bash": (PROFILE, ["--norc", "--noprofile"]), "zsh": (PROFILE, ["-f"]), "fish": (FISH, ["--no-config"])}
HERE = [shell for shell in SHELLS if shutil.which(shell)]


def plain(said):
    """These lines, without the word that fish adds by itself."""
    return said.replace(" --color=auto", "").splitlines()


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
        names, options = SHELLS[shell]
        path = f'set -gx PATH "{self.folder}"' if shell == "fish" else f'PATH="{self.folder}"'
        script = "\n".join([path, f'. "{names}"', *lines, "exit"]) + "\n"
        command = [shutil.which(shell), *options, "-i"]
        done = subprocess.run(command, input=script, capture_output=True, text=True, timeout=20, check=False)
        return [line for line in plain(done.stdout) if line.split(" ")[0].split("%")[-1] in TOOLS]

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
            "top": "btm",
            "top -b -n 1": "top -b -n 1",
            "htop": "btm",
            "help tar": "tldr tar",
            "sed s/a/b/ notes": "sed s/a/b/ notes",
        }
        for shell in HERE:
            with self.subTest(shell=shell):
                self.assertEqual(self.answers(shell, lines), list(lines.values()))

    def test_a_script_keeps_the_originals(self):
        """One that a person starts at the prompt, and one that another program starts."""
        words = ["cat notes", "ls", "grep word notes", "find", "du", "ps", "top", "diff a b"]
        script = self.folder / "script"
        script.write_text("#!/bin/sh\n" + "\n".join(words) + "\n", encoding="utf-8")
        script.chmod(0o755)
        for shell in HERE:
            with self.subTest(shell=shell):
                names, options = SHELLS[shell]
                self.assertEqual(self.answers(shell, ["script"]), words)
                command = [shutil.which(shell), *options, "-c", f'. "{names}"; ' + "; ".join(words)]
                done = subprocess.run(command, env={"PATH": str(self.folder)}, capture_output=True, text=True, timeout=20, check=False)
                self.assertEqual(plain(done.stdout), words, done.stderr)

    def test_a_program_that_is_not_there_changes_nothing(self):
        """The image of a person who took one out."""
        for name in ("eza", "bat", "tldr"):
            (self.folder / name).unlink()
        for shell in HERE:
            with self.subTest(shell=shell):
                self.assertEqual(self.answers(shell, ["ls", "cat notes", "grep word"]), ["ls", "cat notes", "rg word"])

    def test_the_editor_is_one_that_is_there(self):
        """git and others start it by this name."""
        self.assertIn("neovim", (ROOT / "mkosi.conf").read_text(encoding="utf-8").split())
        for shell in HERE:
            with self.subTest(shell=shell):
                self.assertEqual(self.answers(shell, ["ls $EDITOR $VISUAL", "ls -d $EDITOR"])[1], "ls -d nvim")

    def test_the_folders_come_last(self):
        """zoxide warns when another program changes the prompt behind it."""
        for name in ("atuin", "starship", "zoxide"):
            tool = self.folder / name
            tool.write_text(f'#!/bin/sh\necho "ls -{name} $*;"\n', encoding="utf-8")
            tool.chmod(0o755)
        for shell in HERE:
            with self.subTest(shell=shell):
                wanted = [f"ls -atuin init {shell}", f"ls -starship init {shell}", f"ls -zoxide init --cmd cd {shell}"]
                self.assertEqual(self.answers(shell, []), wanted)

    def test_git_waits_for_no_program_that_is_missing(self):
        """delta would start less, and less is not in the image."""
        words = GIT.read_text(encoding="utf-8")
        self.assertIn("pager = delta --paging=never\n", words)
        self.assertNotIn("less", (ROOT / "mkosi.conf").read_text(encoding="utf-8").split())

    @unittest.skipUnless(shutil.which("git"), "needs git")
    def test_what_git_says_to_a_script_is_plain(self):
        """The pager is delta, and only a terminal gets it."""
        self.assertIn("git-delta", (ROOT / "mkosi.conf").read_text(encoding="utf-8").split())
        about = {"GIT_CONFIG_SYSTEM": str(GIT), "GIT_CONFIG_GLOBAL": "/dev/null", "PATH": f"{self.folder}:/usr/bin:/bin"}
        delta = self.folder / "delta"
        delta.write_text("#!/bin/sh\necho delta\n", encoding="utf-8")
        delta.chmod(0o755)
        said = [
            subprocess.run([shutil.which("git"), *words], env=about, cwd=self.folder, capture_output=True, text=True, timeout=20, check=False).stdout
            for words in (["config", "core.pager"], ["-p", "help", "-g"], ["init", "-q"], ["log"])
        ]
        self.assertEqual(said[0], "delta --paging=never\n")
        self.assertNotIn("delta", "".join(said[1:]))


if __name__ == "__main__":
    unittest.main()
