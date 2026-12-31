"""What the image test says when System Settings shows no window."""

import sys
import unittest
from unittest import mock

from stand_in_guest import vm_machine
from stand_in_vm import load

load("test-vm")
vm_settings = sys.modules["vm_settings"]


class TestOpenPage(unittest.TestCase):
    """The desktop is asked for a page of the app."""

    def open_page(self, window):
        """Ask a machine that shows its window or not, and give what it was asked."""
        machine = mock.create_autospec(vm_machine.Machine, instance=True)
        machine.run.return_value = "opened"
        machine.wait_for.side_effect = None if window else vm_machine.Failure("Waited in vain for System Settings")
        machine.try_run.return_value = (0, "42 beonux-system-settings")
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


if __name__ == "__main__":
    unittest.main()
