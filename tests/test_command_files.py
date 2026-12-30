"""beonux-ctl comes with a manual page and completions that say what its help says."""
import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("command_files", ROOT / "scripts/command-files.py")
command_files = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(command_files)
HELP = """tool 1.2 - does one thing

Usage:
  tool go [--fast]     Start it
  tool version         The version of this program

Options:
  --fast               Do not wait
"""
TARGETS = ("help", "check", "test", "coverage", "rustdoc", "bench", "docs", "build", "build-dux-greeter", "test-vm", "clean", "lean",
           "telemetry", "sbom", "release-image", "release-bundle", "install", "uninstall", "fuzz-replay")


class CommandFileTests(unittest.TestCase):
    """The files, and the `make` targets that lead to them."""

    def setUp(self):
        """A program that prints a help text, whatever it is asked."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.program = self.folder / "tool"
        self.program.write_text(f"#!/bin/sh\ncat <<'END'\n{HELP}END\n", encoding="utf-8")
        self.program.chmod(0o755)

    def test_each_file_has_every_word_of_the_help(self):
        """What a person reads and what the Tab key offers are the same."""
        with patch("sys.argv", ["command-files.py", str(self.program), str(self.folder / "out")]):
            command_files.main()
        texts = {str(path.relative_to(self.folder / "out")): path.read_text(encoding="utf-8") for path in (self.folder / "out").rglob("*.*")}
        texts |= {name: (self.folder / "out" / name).read_text(encoding="utf-8") for name in ("bash/tool", "zsh/_tool")}
        self.assertEqual(sorted(texts), ["bash/tool", "fish/tool.fish", "man1/tool.1", "zsh/_tool"])
        for name, text in texts.items():
            for word in ("go", "version", "fast"):
                with self.subTest(name, word=word):
                    self.assertIn(word, text)
        self.assertIn(".B go [\\-\\-fast]\nStart it\n", texts["man1/tool.1"])

    def test_the_shells_understand_their_files(self):
        """Each shell that is here reads its own file."""
        for name, text in command_files.files(HELP).items():
            shell = name.split("/")[0]
            if shutil.which(shell):
                path = self.folder / shell
                path.write_text(text, encoding="utf-8")
                with self.subTest(shell):
                    self.assertEqual(subprocess.run([shell, "-n", path], capture_output=True, text=True).stderr, "")

    def test_a_help_that_cannot_be_read_is_refused(self):
        """A line that was dropped in silence would be missed in all four files."""
        with self.assertRaisesRegex(ValueError, "not understood: Wrong"):
            command_files.files(HELP + "Wrong\n")
        with self.assertRaisesRegex(ValueError, "apostrophe"):
            command_files.files(HELP.replace("Do not", "Don't"))

    def test_the_command_file_writer_explains_itself_when_called_wrongly(self):
        """Without a folder there is nowhere to write."""
        with patch("sys.argv", ["command-files.py"]), self.assertRaises(SystemExit) as stop:
            command_files.main()
        self.assertEqual(stop.exception.code, command_files.__doc__)

    def make(self, *words):
        """Run make, without what an outer make has handed down."""
        plain = {name: value for name, value in os.environ.items() if name not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS")}
        return subprocess.run(["make", *words], cwd=ROOT, env=plain, capture_output=True, text=True)

    def test_install_and_uninstall_leave_nothing_behind(self):
        """Packagers stage the tree in a folder of their own."""
        self.program.write_text(self.program.read_text(encoding="utf-8").replace("tool", "beonux-ctl"), encoding="utf-8")
        words = (f"CTL={self.program}", f"DESTDIR={self.folder}/stage", "PREFIX=/usr")
        done = self.make("install", *words)
        self.assertEqual(done.returncode, 0, done.stderr)
        stage = self.folder / "stage/usr"
        placed = sorted(str(path.relative_to(stage)) for path in stage.rglob("*") if path.is_file())
        self.assertEqual(placed, ["bin/beonux-ctl", "share/bash-completion/completions/beonux-ctl", "share/fish/vendor_completions.d/beonux-ctl.fish",
                                  "share/man/man1/beonux-ctl.1", "share/zsh/site-functions/_beonux-ctl"])
        self.assertEqual(self.make("uninstall", *words).returncode, 0)
        self.assertEqual([path for path in stage.rglob("*") if path.is_file()], [])

    def test_every_make_target_names_only_files_that_exist(self):
        """A target that calls a missing script fails the first person who tries it."""
        rules = "".join((ROOT / name).read_text(encoding="utf-8") for name in ("Makefile", "GNUmakefile"))
        self.assertEqual({name for name in re.findall(r"(?m)^([a-z-]+):", rules)}, set(TARGETS))
        for target in TARGETS:
            with self.subTest(target):
                done = self.make("--dry-run", target)
                self.assertEqual(done.returncode, 0, done.stderr)
                for name in re.findall(r"(?:scripts|cli|tools)/[\w./-]+\.(?:py|sh|toml)", done.stdout):
                    self.assertTrue((ROOT / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
