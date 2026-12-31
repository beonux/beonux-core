"""The image test of the store: what it lets pass, and what not."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import Clock, load

vm_store = load("vm_store")
vm_times = load("vm_times")


class Computer(Guest):
    """A system with a store, unless `shops` says something else."""

    shops = "flathub https://dl.flathub.org/repo/ system"

    def model(self):
        """It says which shops it has."""
        return ((r"flatpak remotes", lambda _: self.shops), *super().model())


class StoreTests(unittest.TestCase):
    """One app from Flathub."""

    def setUp(self):
        """No waiting, and nothing on the screen of the person who runs the tests."""
        clock = Clock()
        for module in (vm_store, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=clock, PATIENCE=1))
        self.enterContext(mock.patch.object(vm_times, "time", clock))
        for name in ("note", "sign_in"):
            self.enterContext(mock.patch.object(vm_store, name, getattr(vm_times, name)))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def guest(self, broken=None, **changed):
        """A computer on which these commands fail."""
        work = Path(self.enterContext(tempfile.TemporaryDirectory()))
        guest = Computer(None, work, work)
        guest.write_disk()
        guest.broken = broken or {}
        for name, value in changed.items():
            setattr(guest, name, value)
        return guest

    def test_each_command_of_the_store_must_work(self):
        """The pictures show the store, the app, and the app in the launcher."""
        guest = self.guest()
        vm_store.store(guest, None)
        self.assertEqual(list(dict.fromkeys(guest.shots)), ["sign-in", "store", "store-app", "store-launcher", "store-page", "store-page-done"])
        self.assertEqual(guest.clicks, [vm_store.INSTALL])
        self.assertIn("flathub", (guest.results / "store-remotes").read_text(encoding="utf-8"))
        for command in dict.fromkeys(guest.asked):
            with self.subTest(command=command[:90]), self.assertRaises(vm_machine.Failure):
                vm_store.store(self.guest({command: (1, "broken")}), None)

    def test_the_password_waits_for_the_drawn_field(self):
        """Letters typed before the sign-in screen is drawn are lost, and then the password is wrong."""
        guest = self.guest()
        shots = []
        with mock.patch.object(guest, "type", side_effect=lambda text: shots.append(list(guest.shots))):
            vm_times.sign_in(guest, "correcthorse")
        self.assertIn("sign-in", shots[0])

    def test_a_store_without_a_shop_is_told(self):
        """An image without Flathub shows an empty store."""
        with self.assertRaisesRegex(vm_machine.Failure, "Flathub is not set up"):
            vm_store.store(self.guest(shops=""), None)


if __name__ == "__main__":
    unittest.main()
