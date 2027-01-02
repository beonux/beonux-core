"""The image test of "dot ai": what it asks of the computer, and the program that speaks in the place of the model."""

import contextlib
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import Clock, load

vm_ai = load("vm_ai")


class ScreenTests(unittest.TestCase):
    """A computer on which the talk goes well, and one on which it does not."""

    def talk(self, **broken):
        """The whole test, on a system on which some commands answer something else."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        for module in (vm_ai, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=Clock(), PATIENCE=1))
        for name in ("restart", "sign_in"):
            self.enterContext(mock.patch.object(vm_ai.vm_times, name))
        guest = Guest(None, folder, folder)
        guest.broken = broken
        vm_ai.expect_dot_ai(guest, "secret")
        return folder

    def test_a_talk_that_survives_a_restart_passes_and_is_kept(self):
        """The person signs in again between the two pictures of the window."""
        folder = self.talk()
        self.assertEqual(sorted(file.name for file in folder.glob("dot-ai-*.txt")), ["dot-ai-after.txt", "dot-ai-before.txt"])
        vm_ai.vm_times.sign_in.assert_called_once_with(mock.ANY, "secret")

    def test_setup_hands_focus_and_the_question_prefix_to_the_real_launcher(self):
        """Both the dedicated setup window and a command in an open terminal reach the same input."""
        folder = self.talk()
        for way in ("window", "terminal"):
            self.assertTrue((folder / f"ai-setup-{way}.png").is_file())
            self.assertTrue((folder / f"ai-setup-{way}.txt").is_file())

    def test_setup_that_only_claims_the_launcher_is_open_fails(self):
        """Its success message alone cannot prove that the focused field contains the prefix."""
        with self.assertRaisesRegex(vm_machine.Failure, "question prefix"):
            self.talk(**{"wl-paste --no-newline": (1, "")})

    def test_nobody_waits_for_the_end_of_the_window(self):
        """It stays open for an hour, so a command that waits for it never answers."""
        guest = mock.Mock()
        vm_ai.open_window(guest, "dot ai")
        self.assertNotIn("--wait", guest.run.call_args.args[0])

    def test_a_missing_answer_is_told_with_the_text_of_the_window(self):
        """Whoever reads the failure sees what a person would have seen."""
        with self.assertRaisesRegex(vm_machine.Failure, "“Turn on Beonux AI(.|\n)*No AI here"):
            self.talk(**{"grep -cF 'Turn on Beonux AI": (1, ""), "capture-pane -p": (0, "No AI here")})

    def test_a_version_that_dot_ai_does_not_know_is_a_fault(self):
        """The image of 1b63fd0 left out the file that holds it, and the first line said "vunknown"."""
        with self.assertRaisesRegex(vm_machine.Failure, "does not know its version(.|\n)*vunknown"):
            self.talk(**{"capture-pane -p": (0, "Version vunknown")})

    def test_the_file_with_the_version_comes_with_the_short_commands(self):
        """It lies beside the folders, and is easily forgotten."""
        recipe = (vm_ai.__file__.rsplit("/", 2)[0]) + "/packages/beonux-dotfiles/PKGBUILD"
        with open(recipe, encoding="utf-8") as file:
            self.assertIn('"$srcdir/dotfiles/package.json"', file.read())


class StandInTests(unittest.TestCase):
    """The program itself, on a socket of its own."""

    def setUp(self):
        """Start it, as the image test does."""
        # The name of a socket may be only about a hundred letters long.
        run = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/tmp")))
        (run / "m.py").write_text(vm_ai.STAND_IN, encoding="utf-8")
        self.way = run / "beonux-ai/model.sock"
        program = subprocess.Popen([sys.executable, run / "m.py"], env=os.environ | {"XDG_RUNTIME_DIR": str(run)},
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(program.wait)
        self.addCleanup(program.kill)
        end = time.monotonic() + 20
        while not self.way.exists() and time.monotonic() < end:
            time.sleep(0.05)

    def ask(self, *said):
        """The first piece of the answer to the last of these messages."""
        body = json.dumps({"messages": [{"role": "user", "content": text} for text in said]}).encode()
        with socket.socket(socket.AF_UNIX) as way:
            way.settimeout(20)
            way.connect(str(self.way))
            way.sendall(b"POST / HTTP/1.1\r\nContent-Length: %d\r\n\r\n" % len(body) + body)
            with way.makefile() as answer:
                piece = next(line for line in answer if line.startswith("data: "))
        return json.loads(piece[6:])["choices"][0]["delta"]["content"]

    def test_the_stand_in_knows_a_word_only_from_the_talk(self):
        """So its answer proves that the screen sent the earlier messages, also when they stand above the question."""
        told = f"please remember {vm_ai.WORD}"
        self.assertEqual(self.ask(told), vm_ai.FINE)
        self.assertEqual(self.ask(told, vm_ai.FINE, "which word"), vm_ai.KNOWN)
        self.assertEqual(self.ask(f"What was said: wait, {told}\n\nwhich word"), vm_ai.KNOWN)
        self.assertEqual(self.ask("which word"), "I know no word.")
        self.assertEqual(self.ask("wait"), vm_ai.BUSY)


if __name__ == "__main__":
    unittest.main()
