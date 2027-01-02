"""The encrypted installed disk must boot both versions across a recovery-stick rollback."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_vm import load

installed = load("vm_installed_update")


class TestInstalledRollback(unittest.TestCase):
    """Both disk-only starts and the external recovery must succeed."""

    def setUp(self):
        """Offer a next build to a guest that returns the expected versions in order."""
        self.machine = mock.Mock(results=Path(self.enterContext(tempfile.TemporaryDirectory())))
        self.release = mock.Mock(version="0.0.2")
        self.unlock = mock.Mock()
        self.versions = self.enterContext(mock.patch.object(installed, "version", side_effect=["0.0.1", "0.0.2", "0.0.2", "0.0.1"]))
        self.offer = self.enterContext(mock.patch.object(installed, "offer_signed"))
        self.stick = self.enterContext(mock.patch.object(installed, "use_recovery_stick", side_effect=lambda machine, action: action()))
        self.machine.start.side_effect = lambda answer: answer()
        self.machine.run.return_value = "two kept versions"

    def test_the_previous_version_starts_with_the_stick_removed(self):
        """Both unlocks, the USB action and the final disk-only start must occur."""
        installed.check_installed_rollback(self.machine, self.release, self.unlock)
        self.offer.assert_called_once_with(self.machine, self.release)
        self.stick.assert_called_once()
        self.assertEqual(self.unlock.call_args_list, [mock.call("updated"), mock.call("kept"), mock.call("rolled-back")])
        self.assertEqual(self.machine.start.call_count, 3)
        self.machine.run.assert_any_call("beonux-update --try-once", 600)
        self.machine.run.assert_any_call("beonux-update --keep", 60)
        self.assertIn("two kept versions", (self.machine.results / "installed-rollback.log").read_text())
        self.machine.run.assert_any_call("test ! -e /etc/only-on-the-key && grep -Fx keep /home/beonux/file")

    def test_a_disk_that_keeps_the_wrong_version_fails(self):
        """Neither a missed update nor a missed rollback leaves a success transcript."""
        for versions, wanted in ((["0.0.1", "0.0.1"], "0.0.2"), (["0.0.1", "0.0.2", "0.0.1"], "0.0.2"),
                                 (["0.0.1", "0.0.2", "0.0.2", "0.0.2"], "0.0.1")):
            with self.subTest(versions=versions):
                self.versions.side_effect = versions
                with self.assertRaisesRegex(installed.Failure, f"Expected {wanted}"):
                    installed.check_installed_rollback(self.machine, self.release, self.unlock)
                self.assertFalse((self.machine.results / "installed-rollback.log").exists())


class TestBootEntries(unittest.TestCase):
    """A real loader.conf and two kept entries must agree with Recovery's choice."""

    def test_the_entry_must_match_the_older_kept_version(self):
        """Reject an incorrect selection or a disk with only one kept boot entry."""
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        images = root / "EFI/Linux"
        images.mkdir(parents=True)
        (root / "loader").mkdir()
        older, newer = (images / f"beonux-v3_{v}.efi" for v in ("0.0.1", "0.0.2"))
        for image in (older, newer):
            image.touch()
        (root / "beonux-recovery").write_text(
            '#!/bin/sh\n[ "$1" = --efi ] && [ "$2" = "$ESP" ] || exit 1\n'
            'case "$3" in slots) echo "two versions";; rollback) echo "default $CHOSEN" > "$ESP/loader/loader.conf";; *) exit 1;; esac\n')
        (root / "beonux-recovery").chmod(0o755)
        command = ["bash", "-c", "set -eu\nstart=$3\n" + installed.CHOOSE_PREVIOUS, "test", "0.0.1", "0.0.2", str(root)]
        env = dict(os.environ, PATH=f"{root}{os.pathsep}{os.environ['PATH']}", ESP=str(root))
        for selection, passes in ((older, True), (newer, False)):
            with self.subTest(selection=selection.name):
                result = subprocess.run(command, env=dict(env, CHOSEN=selection.name), capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, passes, result.stdout + result.stderr)
        newer.unlink()
        result = subprocess.run(command, env=dict(env, CHOSEN=older.name), capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Expected a kept boot entry for both", result.stderr)
