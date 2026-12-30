#!/usr/bin/env python3
"""Commands in the terminal: the modern tools answer the plain ones, and a
command with options runs the program that it names.
"""

import os
import pathlib
import pty
import re
import select
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE = ROOT / "mkosi.extra/etc/profile.d/90-beonux-rust-userland.sh"
FISH = ROOT / "mkosi.extra/etc/fish/conf.d/90-beonux-names.fish"
GIT = ROOT / "mkosi.extra/etc/gitconfig"
TOOLS = "eza ls bat cat rg grep fd find dust du duf df procs ps btm top gping ping doggo dig difft diff tldr sd sed".split()
SHELLS = {"bash": (PROFILE, ["--norc", "--noprofile", "--noediting"]), "zsh": (PROFILE, ["-f", "+Z", "+o", "promptsp"]), "fish": (FISH, ["--no-config"])}
HERE = [shell for shell in SHELLS if shutil.which(shell)]


def plain(said):
    """These lines, without the words that fish adds by itself and without the first prompt."""
    return re.sub(r"\A\S+[$%#] ", "", said).replace(" --color=auto", "").replace("ls -F\n", "ls\n").splitlines()


def on_a_screen(command, script):
    """What a program writes when a person looks at it: its output is a terminal of its own, as in a window."""
    lines, typing = os.pipe()
    os.write(typing, script.encode())
    os.close(typing)
    shell, screen = pty.fork()
    if not shell:
        os.dup2(lines, 0)
        os.execv(command[0], command)
    os.close(lines)
    said = []
    try:
        while select.select([screen], [], [], 20)[0] and (part := os.read(screen, 4096)):
            said.append(part)
    except OSError:  # Linux ends a terminal that nobody holds any more with this.
        pass
    os.close(screen)
    os.waitpid(shell, 0)
    return b"".join(said).decode().replace("\r\n", "\n")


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
        path = f'set -gx PATH "{self.folder}"' if shell == "fish" else f'PS1=; PATH="{self.folder}"'
        script = "\n".join([path, f'. "{names}"', *lines, "exit"]) + "\n"
        said = on_a_screen([shutil.which(shell), *options, "-i"], script)
        return [line for line in plain(said) if line.split(" ")[0] in TOOLS]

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
            "find": "fd --hidden --no-ignore",
            "find . -name x": "find . -name x",
            "find .": "find .",
            "grep word notes": "rg word notes",
            "grep -rn word .": "grep -rn word .",
            "grep 'two words' notes": "rg two words notes",
            "grep 'apple\\|pear' notes": "grep apple\\|pear notes",
            "grep 'f(x' notes": "grep f(x notes",
            "grep a.b notes": "grep a.b notes",
            "df -h": "df -h",
            "dig +short example.org": "dig +short example.org",
            "diff -u a b": "diff -u a b",
            "diff a b": "difft --exit-code a b",
            "ping -c 1 example.org": "ping -c 1 example.org",
            "top": "btm",
            "top -b -n 1": "top -b -n 1",
            "htop": "btm",
            "help tar": "tldr tar",
            "man tar": "tldr tar",
            "sed s/a/b/ notes": "sed s/a/b/ notes",
        }
        for shell in HERE:
            with self.subTest(shell=shell):
                self.assertEqual(self.answers(shell, lines), list(lines.values()))

    def test_a_pipe_gets_the_originals(self):
        """A table for eyes is of no use to the next program. du, df and ps wrote one into a pipe."""
        words = ["ls", "cat notes", "grep word notes", "find", "du", "df", "ps", "diff a b"]
        for shell in HERE:
            with self.subTest(shell=shell):
                self.assertEqual(self.answers(shell, [f"{line} | while read -l said; echo $said; end" if shell == "fish" else
                                                      f"{line} | while read -r said; do echo $said; done" for line in words]), words)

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

    def test_the_manuals_of_a_person_come_first(self):
        """The image has none, so "man" shows examples until somebody adds the program."""
        tool = self.folder / "man"
        tool.write_text('#!/bin/sh\necho sed manual "$@"\n', encoding="utf-8")
        tool.chmod(0o755)
        for shell in HERE:
            with self.subTest(shell=shell):
                self.assertEqual(self.answers(shell, ["man tar"]), ["sed manual tar"])

    def test_bash_in_a_window_has_the_names(self):
        """Image b0b6dd3 had them only at sign-in: a window reads /etc/bash.bashrc and then the file of the person."""
        steps = (ROOT / "mkosi.postinst").read_text(encoding="utf-8")
        line = next(line for line in steps.splitlines() if "shopt -q login_shell" in line)
        for place in ("etc/skel", "etc/profile.d"):
            (self.folder / place).mkdir(parents=True)
        (self.folder / "etc/skel/.bashrc").write_text("alias ls='ls --color=auto'\nalias grep='grep --color=auto'\nmine=1\n", encoding="utf-8")
        shutil.copy(PROFILE, self.folder / "etc/profile.d")
        clean = next(line for line in steps.splitlines() if "etc/skel/.bashrc" in line)
        subprocess.run(["bash", "-euc", f"{line}\n{clean}"], env={**os.environ, "ROOT": str(self.folder)}, check=True)
        person = (self.folder / "etc/skel/.bashrc").read_text(encoding="utf-8")
        self.assertEqual(person, "mine=1\n")
        first = (self.folder / "etc/bash.bashrc").read_text(encoding="utf-8").replace(" /etc/", f" {self.folder}/etc/")
        lines = [f'PS1=; PATH="{self.folder}"', *first.splitlines(), *person.splitlines(), "ls", "grep word", "exit"]
        said = on_a_screen([shutil.which("bash"), *SHELLS["bash"][1], "-i"], "\n".join(lines) + "\n")
        self.assertEqual(plain(said), ["eza", "rg word", "exit"])

    def test_the_editor_is_one_that_is_there(self):
        """git and others start it by this name."""
        self.assertIn("neovim", (ROOT / "mkosi.conf").read_text(encoding="utf-8").split())
        for shell in HERE:
            with self.subTest(shell=shell):
                self.assertEqual(self.answers(shell, ["ls $EDITOR $VISUAL", "ls -d $EDITOR"])[1], "ls -d nvim")

    @unittest.skipUnless("zsh" in HERE, "zsh is not here")
    def test_escape_in_zsh_keeps_the_keys_and_the_last_answer(self):
        """An editor of the vi kind gave zsh the keys of vi, and there starship drew over the last answer."""
        tool = self.folder / "starship"
        tool.write_text("#!/bin/sh\necho 'again() { :; }; zle -N zle-keymap-select again; echo sed drawn'\n", encoding="utf-8")
        tool.chmod(0o755)
        keys = 'case "$(bindkey "^A")" in *beginning-of-line) echo sed plain;; *) echo sed vi;; esac'
        drawn = "zle -l zle-keymap-select && echo sed over || echo sed kept"
        self.assertEqual(self.answers("zsh", ["bindkey -v", f'. "{PROFILE}"', keys, drawn]), ["sed drawn", "sed drawn", "sed plain", "sed kept"])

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
