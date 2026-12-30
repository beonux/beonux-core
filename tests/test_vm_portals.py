"""The windows that the desktop opens for an app without rights, on a stand-in and with faults."""
import unittest
from pathlib import Path

from test_vm_cases import Failure, WithGuest, vm_portals

ROOT = Path(__file__).resolve().parents[1]


class PortalTests(WithGuest):
    """An app from the store asks for a file and for a printer."""

    def test_both_windows_open_and_close(self):
        """Each has its picture, and nothing stays."""
        guest = self.guest()
        vm_portals.expect_portals(guest)
        self.assertEqual(list(dict.fromkeys(guest.shots)), ["portal-files", "portal-print"])
        self.assertNotIn("org.beonux.Preview", [window["app_id"] for window in guest.windows])

    def test_each_step_of_an_app_without_rights_must_work(self):
        """A system on which one command fails is refused."""
        asked = self.guest()
        vm_portals.expect_portals(asked)
        for number, command in enumerate(dict.fromkeys(asked.asked)):
            with self.subTest(command=command[:90]), self.assertRaises(Failure):
                vm_portals.expect_portals(self.guest(f"guest-{number}", **{command: (1, "broken")}))

    def test_an_app_without_rights_hears_of_the_dark_look(self):
        """Another answer is a fault."""
        guest = self.guest(**{vm_portals.LOOK: "v u 0"})
        with self.assertRaisesRegex(Failure, "another look: v u 0"):
            vm_portals.expect_portals(guest)


if __name__ == "__main__":
    unittest.main()
