"""What the image test says when System Settings shows no window."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import vm_machine
from stand_in_vm import load

load("test-vm")
vm_settings = sys.modules["vm_settings"]


class TestOpenPage(unittest.TestCase):
    """The desktop is asked for a page of the app."""

    answers = ((0, "42 beonux-system-settings"), (0, "Interface reply"), (0, "Direct launch succeeded"))

    def open_page(self, window):
        """Ask a machine that shows its window or not, and give what it was asked."""
        machine = mock.create_autospec(vm_machine.Machine, instance=True)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        machine.results = Path(folder.name)
        self.machine = machine
        machine.run.return_value = "opened"
        machine.wait_for.side_effect = None if window else vm_machine.Failure("Waited in vain for System Settings")
        machine.try_run.side_effect = self.answers
        vm_settings.open_page(machine, "users")
        return machine

    def test_a_window_that_comes_needs_no_reason(self):
        """Nothing else is asked."""
        machine = self.open_page(window=True)
        machine.run.assert_called_once_with(f"{vm_settings.SESSION} dms ipc call settings openWith users")
        machine.try_run.assert_not_called()

    def test_a_missing_window_says_who_did_not_answer(self):
        """So the log of a failed run is enough to find the cause."""
        with self.assertRaisesRegex(vm_machine.Failure, "in vain for System Settings\nThe desktop answered: 'opened'\n42 beonux"):
            self.open_page(window=False)
        self.machine.screenshot.assert_called_once_with("settings-missing")
        calls = self.machine.try_run.call_args_list
        self.assertEqual(calls[:2], [mock.call(vm_settings.SETTINGS_STATE), mock.call(vm_settings.PORTAL_READ)])
        self.assertTrue(calls[2].args[0].endswith("beonux-system-settings users"))
        log = (self.machine.results / "settings-startup.log").read_text()
        self.assertIn("Portal ReadAll exit 0: Interface reply", log)
        self.assertIn("Direct launch exit 0: Direct launch succeeded", log)

    def test_a_lost_guest_keeps_the_original_startup_failure(self):
        """Even the partial report survives a lost connection during diagnosis."""
        self.answers = [vm_machine.Failure("The system stopped")]
        with self.assertRaisesRegex(vm_machine.Failure, "in vain for System Settings"):
            self.open_page(window=False)
        log = (self.machine.results / "settings-startup.log").read_text()
        self.assertIn("Stopped collecting session evidence: The system stopped", log)


if __name__ == "__main__":
    unittest.main()
