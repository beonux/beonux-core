"""The list of apps for the store, which is fetched once after the first sign-in."""

import configparser
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "mkosi.extra/usr/libexec/beonux-store-list"
UNIT = ROOT / "mkosi.extra/usr/lib/systemd/user/beonux-store-list.service"
# Each stand-in writes down that it was called. The files beside them say what this computer is like.
PROGRAMS = {
    "gsettings": 'echo "gsettings $1" >>said\nif [ "$1" = get ]; then echo "int64 $(cat time)"; else echo "$4" >time; fi',
    "pgrep": "test -e open",
    "ip": 'if [ "$1" = -6 ]; then exit 0; fi\ncat network',
    # A network comes while the script waits for it.
    "sleep": 'echo "sleep $1" >>said\nif [ "$1" = 30 ]; then echo "default via 10.0.0.1" >network; fi',
    "bazaar": 'echo "bazaar $1" >>said\nif [ -e writes ]; then echo 5 >time; fi\ntest "$(grep -c ^bazaar said)" -gt "$(cat fails)"',
}


class StoreListTests(unittest.TestCase):
    """What the script does on different computers."""

    def run_on(self, **files):
        """Run it on a computer that differs from a new one with a network in these files. Returns what was called, and the time."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name, text in PROGRAMS.items():
            (folder / name).write_text(f"#!/bin/sh\ncd '{folder}'\n{text}\n", encoding="utf-8")
            (folder / name).chmod(0o755)
        for name, text in ({"time": "0", "network": "default via 10.0.0.1\n", "fails": "0", "said": ""} | files).items():
            (folder / name).write_text(text, encoding="utf-8")
        done = subprocess.run(["bash", SCRIPT], env={"PATH": f"{folder}:{os.environ['PATH']}"}, capture_output=True, text=True, check=True)
        self.words = done.stdout
        called = (folder / "said").read_text(encoding="utf-8").splitlines()
        return [line for line in called if line != "gsettings get"], int((folder / "time").read_text(encoding="utf-8"))

    def test_a_new_account_gets_the_list_and_its_time(self):
        """After a minute, and without the time the store would fetch everything again."""
        called, time = self.run_on()
        self.assertEqual(called, ["sleep 60", "bazaar --run-refresh-worker", "gsettings set"])
        self.assertGreater(time, 1_700_000_000)
        self.assertIn("has its list", self.words)

    def test_an_account_with_a_list_fetches_nothing(self):
        """As at every later sign-in: it ends at once."""
        self.assertEqual(self.run_on(time="1798824061"), ([], 1798824061))

    def test_an_open_store_is_left_alone(self):
        """It fetches the list itself."""
        self.assertEqual(self.run_on(open=""), (["sleep 60"], 0))

    def test_a_computer_without_a_network_waits_for_one(self):
        """A person joins the Wi-Fi after the sign-in."""
        called, time = self.run_on(network="")
        self.assertEqual(called, ["sleep 60", "sleep 30", "bazaar --run-refresh-worker", "gsettings set"])
        self.assertGreater(time, 0)

    def test_the_time_of_the_store_itself_stays(self):
        """Somebody opened the store while the worker ran."""
        self.assertEqual(self.run_on(writes=""), (["sleep 60", "bazaar --run-refresh-worker"], 5))

    def test_a_lost_network_is_tried_again(self):
        """No time is written before the list is whole."""
        called, time = self.run_on(fails="2")
        self.assertEqual(called.count("bazaar --run-refresh-worker"), 3)
        self.assertGreater(time, 0)

    def test_three_failures_are_told_and_end_it(self):
        """The next sign-in begins again, as the time is still that of a new account."""
        called, time = self.run_on(fails="9")
        self.assertEqual((called.count("bazaar --run-refresh-worker"), called.count("gsettings set"), time), (3, 0, 0))
        self.assertIn("did not get its list", self.words)

    def test_the_service_runs_on_an_installed_system_only(self):
        """A stick or a disc would lose its space or its memory. Nobody waits for the service, and it takes what others leave."""
        unit = configparser.ConfigParser(interpolation=None, strict=False)
        unit.optionxform = str
        unit.read(UNIT)
        service = unit["Service"]
        self.assertEqual((service["Type"], service["ExecStart"]), ("exec", "/usr/libexec/beonux-store-list"))
        self.assertEqual((service["Nice"], service["CPUSchedulingPolicy"], service["IOSchedulingClass"]), ("19", "idle", "idle"))
        condition = service["ExecCondition"].partition("bash -c ")[2].strip("'").replace("$$", "$")
        for source, wanted in (("/dev/mapper/root", 0), ("/dev/vda8", 1), ("overlay", 1), ("", 1)):
            with self.subTest(source=source):
                asked = f"findmnt() {{ echo '{source}'; }}; {condition}"
                self.assertEqual(subprocess.run(["bash", "-c", asked], check=False).returncode, wanted)

    def test_the_image_switches_it_on(self):
        """In the list of the image and in the presets, which come last."""
        self.assertIn(" beonux-store-list.service ", (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))
        presets = (ROOT / "mkosi.extra/usr/lib/systemd/user-preset/10-beonux.preset").read_text(encoding="utf-8")
        self.assertIn("\nenable beonux-store-list.service\n", presets)
        self.assertIn("\ndisable io.github.kolunmi.Bazaar.service\n", presets)


if __name__ == "__main__":
    unittest.main()
