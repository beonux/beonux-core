"""The image test of the shells: a quiet and quick start, and the short commands."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from stand_in_guest import Guest, vm_machine
from stand_in_vm import load

vm_shells = load("vm_shells")


class ShellTests(unittest.TestCase):
    """A computer whose shells are fine, and others."""

    def guest(self, **broken):
        """A system on which some commands answer something else."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        found = Guest(None, self.folder, self.folder)
        found.broken = broken
        return found

    def test_three_quiet_shells_pass_and_their_times_are_kept(self):
        """Each starts twice before it is asked."""
        vm_shells.expect_shells(self.guest())
        self.assertEqual((self.folder / "shells").read_text(encoding="utf-8"), "".join(f"{shell}: 250 ms, then 250 ms\n" for shell in ("zsh", "bash", "fish")))

    def test_a_shell_that_complains_or_is_slow_is_refused(self):
        """What it says, and how long it took, is told."""
        for broken, words in (({"zsh -ic 'll": (0, "command not found: ll")}, "zsh says to a new person: command not found"),
                              ({"fish -ic exit": (0, "1001")}, "fish needs 1001 ms"), ({"dot --version": (1, "")}, "dot --version")):
            with self.subTest(words=words), self.assertRaisesRegex(vm_machine.Failure, words):
                vm_shells.expect_shells(self.guest(**broken))


if __name__ == "__main__":
    unittest.main()
