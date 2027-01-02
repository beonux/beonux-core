"""The locked screen, on a stand-in and with faults."""
import itertools
import unittest
from unittest import mock

from test_vm_cases import Failure, WithGuest, test_vm, vm_lock


class LockTests(WithGuest):
    """A person locks the screen, types a wrong password and then the right one."""

    def test_only_the_password_opens_the_locked_screen(self):
        """Each step has its picture."""
        guest = self.guest()
        vm_lock.expect_lock(guest, "batterystaple")
        self.assertEqual(list(dict.fromkeys(guest.shots)), ["locked", "locked-wrong", "unlocked"])

    def test_a_lock_that_opens_for_any_password_is_refused(self):
        """The screen must still be locked after the wrong one."""
        guest = self.guest()
        guest.take_password = lambda keys: setattr(guest, "password", None)
        with self.assertRaises(Failure):
            vm_lock.expect_lock(guest, "batterystaple")

    def test_a_lock_that_stays_shut_or_never_shuts_is_refused(self):
        """The right password must open it, and the keys must lock it."""
        shut = self.guest()
        with self.assertRaisesRegex(Failure, "behind the lock"):
            vm_lock.expect_lock(shut, "another")
        with self.assertRaisesRegex(Failure, "locked screen"):
            vm_lock.expect_lock(self.guest("never", **{vm_lock.LOCKED: (1, "")}), "batterystaple")


    def sleeping_pc(self, *, supported=True, states=("running", "suspended", "running"), boots=("same", "same")):
        """Only the QEMU run state and guest boot ID change across suspend."""
        pc = mock.Mock(results=self.folder, more=())
        observed = itertools.chain(states, itertools.repeat(states[-1]))
        ids = iter(boots)

        def monitor(command):
            """Answer QEMU capability and sleep-state queries and acknowledge the wake signal."""
            if command == "query-current-machine":
                return {"wakeup-suspend-support": supported}
            if command == "query-status":
                return {"status": next(observed)}
            self.assertEqual(command, "system_wakeup")
            return {}

        pc.ask.side_effect = monitor
        pc.run.side_effect = lambda command: next(ids) if command == vm_lock.BOOT_ID else "ok"
        return pc

    def test_the_pc_wakes_to_a_locked_session_on_the_same_boot(self):
        """Pictures from the virtual display bracket the lock and password check."""
        pc = self.sleeping_pc()
        with mock.patch.object(test_vm, "first_desktop") as start:
            test_vm.case_wake(pc, None)
        start.assert_called_once_with(pc)
        self.assertIn("ICH9-LPC.disable_s3=0", pc.more)
        pc.run.assert_any_call(vm_lock.SUSPEND)
        pc.ask.assert_any_call("system_wakeup")
        self.assertEqual(pc.screenshot.call_args_list, [mock.call(f"wake-{n}") for n in (1, 3, 5)])
        self.assertEqual(pc.picture.call_args_list, [mock.call(n) for n in ("before-sleep", "wake-locked", "wake-unlocked")])
        pc.type.assert_called_once_with("correcthorse")
        self.assertEqual([c.args[1] for c in pc.wait_for.call_args_list], [f"timeout 5 {vm_lock.LOCKED}", vm_lock.OPEN])
        pc.reconnect_shell.assert_called_once_with()
        pc.wait_for_shell.assert_called_once_with(30)
        pc.run.assert_any_call(vm_lock.POWER_TRACE)
        pc.press.assert_called_once_with("shift")
        self.assertIn("after wake request: running", (self.folder / "wake-states.log").read_text())
        self.assertIn("After wake: same", (self.folder / "wake.log").read_text())

    def test_standard_vga_runs_the_same_wake_and_unlock_checks(self):
        """The independent control changes only the graphics device."""
        pc = self.sleeping_pc()
        with mock.patch.object(test_vm, "first_desktop"), mock.patch.object(test_vm, "expect_wake") as wake:
            test_vm.CASES["wake-vga"](pc, None)
        self.assertTrue(pc.standard_vga)
        wake.assert_called_once_with(pc, "correcthorse")

    def test_a_dark_locked_screen_keeps_its_original_failure(self):
        """Collect the seat-reactivation result without approving a display that did not wake."""
        pc = self.sleeping_pc()
        pc.picture.side_effect = [None, Failure("The locked screen stayed dark")]
        pc.try_run.return_value = (0, "seat reactivated")
        with self.assertRaisesRegex(Failure, "locked screen stayed dark"):
            vm_lock.expect_wake(pc, "correcthorse")
        self.assertIn("seat reactivated", (self.folder / "wake-display.log").read_text())
        pc.screenshot.assert_any_call("wake-after-seat")
        pc.type.assert_not_called()

    def test_a_deaf_display_diagnostic_writes_its_own_error(self):
        """Failure of the optional observation leaves a trace without replacing the wake error."""
        pc = self.sleeping_pc()
        pc.try_run.side_effect = Failure("the guest stopped answering")
        vm_lock.diagnose_wake_display(pc)
        self.assertIn("guest stopped answering", (self.folder / "wake-display.log").read_text())

    def test_missing_sleep_support_a_timeout_and_a_reboot_each_fail(self):
        """A passing trial requires observed S3 and the original boot."""
        for reason, pc in (("does not support", self.sleeping_pc(supported=False)),
                           ("did not enter", self.sleeping_pc(states=("running",))),
                           ("new boot", self.sleeping_pc(boots=("first", "second")))):
            with self.subTest(reason=reason), self.assertRaisesRegex(Failure, reason):
                vm_lock.expect_wake(pc, "correcthorse")
            pc.type.assert_not_called()


if __name__ == "__main__":
    unittest.main()
