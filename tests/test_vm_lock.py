"""The locked screen, on a stand-in and with faults."""
import unittest

from test_vm_cases import Failure, WithGuest, vm_lock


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


if __name__ == "__main__":
    unittest.main()
