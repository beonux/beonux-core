"""Two separate windows receive mouse and direct-touch input in the virtual PC."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_vm import load

test_vm = load("test-vm")
handles = sys.modules["vm_handles"]


class HandleTests(unittest.TestCase):
    """Use the compositor's actual coordinate and event shapes at the QEMU boundary."""

    def setUp(self):
        """Place two distinct windows on one screen and arrange delayed input observations."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.machine = mock.Mock(results=folder, more=())
        self.windows = [{"id": i, "app_id": f"{handles.TERMINAL}{i}", "layout": {
            "tile_pos_in_workspace_view": [left, 55], "window_offset_in_tile": [2, 3], "window_size": [400, 350]}}
                        for i, left in ((1, 10), (2, 520))]
        self.events = iter((None, 1, 2, 1, 2))
        self.machine.run.side_effect = self.answer
        self.enterContext(mock.patch.object(handles.time, "sleep"))
        self.enterContext(mock.patch.object(handles, "wait_for_windows"))
        self.enterContext(mock.patch.object(handles, "share_the_screen"))
        self.enterContext(mock.patch.object(test_vm, "first_desktop"))

    def answer(self, command):
        """Give each question its corresponding desktop or event snapshot."""
        if command == handles.OUTPUTS:
            return json.dumps({"Virtual-1": {"logical": {"width": 1000, "height": 500}}})
        if command == handles.WINDOWS:
            return json.dumps(self.windows)
        if "EventStream" in command:
            window = next(self.events)
            return json.dumps({"BeonuxPillChanged": {"pill": {"window": window} if window else None}})
        return ""

    def test_both_inputs_select_each_window(self):
        """Mouse first, then a newly connected touchscreen down and up for each window."""
        test_vm.case_handles(self.machine, None)
        self.assertIn("pcie-root-port,id=glass-port,chassis=1", self.machine.more)
        self.assertEqual(self.machine.click.call_args_list, [mock.call(212, 130), mock.call(722, 130)])
        calls = self.machine.ask.call_args_list
        self.assertEqual(calls[0], mock.call("device_add", driver="virtio-multitouch-pci", id="glass", bus="glass-port"))
        self.assertEqual(len(calls), 5)
        for index, across in ((1, 212), (3, 722)):
            pressed, released = [call.kwargs["events"] for call in calls[index:index + 2]]
            self.assertEqual(pressed[0], {"type": "btn", "data": {"button": "touch", "down": True}})
            self.assertEqual([event["data"]["value"] for event in pressed[2:]], [across * 32767 // 1000, 130 * 32767 // 1000])
            self.assertEqual((released[0]["data"]["down"], released[1]["data"]["tracking-id"]), (False, -1))
        report = json.loads((self.machine.results / "handles.json").read_text())
        self.assertEqual(set(report), {"handle-mouse-1", "handle-mouse-2", "handle-touch-1", "handle-touch-2"})
        self.assertTrue(all(row["target"] == row["observed"]["window"] for row in report.values()))

    def test_a_wrong_menu_is_recorded(self):
        """Seeing the neighbouring window's menu cannot pass the trial."""
        self.events = iter((2,))
        with mock.patch.object(handles.time, "monotonic", side_effect=[0, 10000]), self.assertRaisesRegex(handles.Failure, "opened"):
            handles.expect_handles(self.machine)
        report = json.loads((self.machine.results / "handles.json").read_text())
        self.assertEqual(report["handle-mouse-1"]["observed"]["window"], 2)

    def test_only_an_existing_visible_window_can_be_pressed(self):
        """Wrong app IDs and offscreen coordinates fail before sending any pointer input."""
        self.windows[0]["layout"]["tile_pos_in_workspace_view"][0] = -900
        with self.assertRaisesRegex(handles.Failure, "outside"):
            handles.expect_handles(self.machine)
        self.windows.pop(0)
        with self.assertRaisesRegex(handles.Failure, "Missing Terminal"):
            handles.expect_handles(self.machine)
        self.machine.click.assert_not_called()


if __name__ == "__main__":
    unittest.main()
