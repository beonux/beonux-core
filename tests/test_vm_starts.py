"""The table of five starts, taken on a system that answers at once."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import Clock, load

vm_starts = load("vm_starts")
vm_times = load("vm_times")
vm_offline = sys.modules["vm_offline"]
Failure = vm_machine.Failure


class StartTests(unittest.TestCase):
    """One computer that is started five times."""

    def setUp(self):
        """No waiting, and an empty folder for the table."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        clock = Clock()
        for module in (vm_starts, vm_machine, vm_offline):
            self.enterContext(mock.patch.multiple(module, time=clock, PATIENCE=1))
        for name in ("restart", "sign_in"):
            self.enterContext(mock.patch.object(vm_starts, name, getattr(vm_times, name)))
        for name in ("until", "sign_in", "open_app"):
            self.enterContext(mock.patch.object(vm_offline, name, getattr(vm_times, name)))
        self.enterContext(mock.patch.object(vm_times, "time", clock))
        self.said = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.said))

    def guest(self, **broken):
        """A computer that forgets the terminal when it is off."""
        work = Path(self.enterContext(tempfile.TemporaryDirectory(dir=self.folder)))
        guest = Guest(None, work, work)
        guest.write_disk()
        guest.broken = broken
        return guest

    def test_five_starts_make_a_table(self):
        """The first start has no restart before it. Every line ends with the time in the middle."""
        guest = self.guest()
        vm_starts.five_starts(guest, None)
        rows = [line.split("\t") for line in (guest.results / "starts.tsv").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(rows[0], ["seconds", *(f"start {number}" for number in range(1, 6)), "median"])
        named = {row[0]: row[1:] for row in rows[1:]}
        self.assertEqual(named["systemd: userspace"], ["63.00"] * 6)
        self.assertEqual(named["systemd: loader"], ["0.51"] * 6)
        self.assertEqual(named["Preview, opened again"], ["0.25"] * 6)
        self.assertEqual(named["from the restart to the sign-in screen"][0], "")
        self.assertEqual((guest.starts, guest.network), (6, False), "five with a network and one without")
        for file in ("first-start", "last-start"):
            self.assertEqual((guest.results / file).read_text(encoding="utf-8"), "3.012s ldconfig.service\n")
        self.assertEqual(named["Launcher, again: from Return to the program"], ["0.10"] * 6)
        self.assertEqual(named["Launcher, first: from Return to the window"], ["0.35"] * 6)
        self.assertIn("Launcher, first", self.said.getvalue())

    def test_wifi_failure_keeps_the_radio_log(self):
        """Keep the signed-in user's failure even when the access point started."""
        guest = self.guest(**{"modprobe mac80211_hwsim": (1, "The station did not join the test network")})
        with self.assertRaisesRegex(Failure, "did not join"):
            vm_offline.join_test_network(guest)
        self.assertIn("did not join", (guest.results / "wifi-join.log").read_text())

    def test_the_clock_is_a_program(self):
        """It runs as a text on the other computer, so nothing else reads it before."""
        compile(vm_starts.CLOCK, "clock.py", "exec")

    def test_a_failed_command_leaves_no_table(self):
        """A system on which one of them fails gives no table."""
        guest = self.guest()
        vm_starts.five_starts(guest, None)
        for command in dict.fromkeys(guest.asked):
            with self.subTest(command=command[:90]), self.assertRaises(Failure):
                vm_starts.five_starts(self.guest(**{command: (1, "broken")}), None)

    def test_a_start_without_a_network_has_no_card_and_no_fault(self):
        """A card that is still there would prove nothing, and a part that fails is named."""
        for command, said, why in ((vm_offline.CARDS, "/sys/class/net/ens3/device", "should have no network card, and has .*ens3"),
                                   ("systemctl --failed", "online.service loaded failed failed", "Failed without a network: online.service")):
            with self.subTest(command=command), self.assertRaisesRegex(Failure, why):
                guest = self.guest(**{command: (0, said)})
                guest.start()
                vm_offline.start_without_a_network(guest, "secret")

    def test_a_virtual_computer_may_have_no_firmware_time(self):
        """systemd leaves out what it does not know."""
        parts = vm_starts.parts_of("Startup finished in 800ms (kernel) + 1s (initrd) + 1.5s (userspace) = 3.3s")
        self.assertEqual((parts["systemd: firmware"], parts["systemd: kernel"], parts["systemd: userspace"]), (0.0, 0.8, 1.5))

    def test_a_part_that_systemd_does_not_name_is_a_fault(self):
        """It counted as no time at all, and the limit for the start held."""
        for said, missing in (("", "initrd, kernel, userspace"),
                              ("Startup finished in 800ms (kernel) + 1.5s (userspace) = 2.3s", "initrd")):
            with self.subTest(said=said), self.assertRaisesRegex(Failure, f"how long this took: {missing}\n"):
                vm_starts.parts_of(said)


if __name__ == "__main__":
    unittest.main()
