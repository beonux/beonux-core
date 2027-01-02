"""The windows that the desktop opens for an app without rights, on a stand-in and with faults."""
import json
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
        self.assertEqual(list(dict.fromkeys(guest.shots)), ["portal-files", "portal-files-scale-2", "portal-print"])
        report = json.loads((guest.results / "portal-files-scale-2.json").read_text())
        self.assertEqual(report["display"]["scale"], 2)
        self.assertEqual(report["window"]["pid"], 37)
        self.assertLess(guest.asked.index(vm_portals.OUTPUTS), guest.asked.index(f"{vm_portals.SESSION} niri msg output Virtual-1 scale auto"))
        self.assertNotIn("org.beonux.Preview", [window["app_id"] for window in guest.windows])

    def test_a_scale_request_that_the_display_ignored_is_reported(self):
        """A picture taken at another scale provides no evidence for this trial."""
        display = {"Virtual-1": {"logical": {"scale": 1, "width": 1280, "height": 800}}}
        guest = self.guest(**{vm_portals.OUTPUTS: json.dumps(display)})
        with self.assertRaisesRegex(Failure, "scale 1"):
            vm_portals.expect_portals(guest)
        self.assertTrue((guest.results / "portal-files-scale-2.json").is_file())

    def test_both_actions_must_fit_the_visible_chooser(self):
        """At scale two the old 375-point column clipped the Open button."""
        window = {"pid": 37, "layout": {"window_size": [375, 280]}}
        for number, buttons in enumerate(({"header": [0, 0, 375, 48], "Cancel": [8, 4, 76, 32]},
                                          {"header": [0, 0, 375, 48], "Cancel": [8, 4, 76, 32], "Open": [520, 4, 76, 32]})):
            guest = self.guest(f"button-{number}", **{"Atspi.CoordType.WINDOW": json.dumps(buttons)})
            with self.assertRaisesRegex(Failure, "Open button"):
                vm_portals.check_chooser_buttons(guest, window)
            report = guest.results / "portal-files-scale-2-buttons.json"
            self.assertEqual(json.loads(report.read_text()), buttons)

    def test_the_accessibility_origin_includes_the_window_shadow(self):
        """The published 614-point chooser shows a complete 76-point Open button."""
        window = {"pid": 37, "layout": {"window_size": [614, 280]}}
        buttons = {"header": [20, 14, 614, 50], "Cancel": [26, 20, 76, 44], "Open": [552, 20, 76, 44]}
        guest = self.guest(**{"Atspi.CoordType.WINDOW": json.dumps(buttons)})
        vm_portals.check_chooser_buttons(guest, window)
        for number, header in enumerate(([20, 14, 700, 50], [20, 14, 614, 0])):
            buttons["header"] = header
            guest = self.guest(f"header-{number}", **{"Atspi.CoordType.WINDOW": json.dumps(buttons)})
            with self.assertRaisesRegex(Failure, "header"):
                vm_portals.check_chooser_buttons(guest, window)

    def test_the_window_under_inspection_has_an_identifiable_process(self):
        """A missing window or PID cannot attest to the running GTK backend."""
        for number, window in enumerate((None, {"pid": None})):
            guest = self.guest(f"missing-{number}", **{vm_portals.FOCUSED: json.dumps(window)})
            with self.assertRaisesRegex(Failure, "identify the focused file chooser"):
                vm_portals.expect_portals(guest)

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
