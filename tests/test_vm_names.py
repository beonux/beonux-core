"""The names that an image looks up are read from what its resolver tells."""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location("vm_names", ROOT / "scripts/vm_names.py")
vm_names = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vm_names)

# As systemd 261 tells them: one line for each question, and all that it remembers in one line.
ASKED = '{"state":"success","question":[{"class":1,"type":1,"name":"github.com"},{"class":1,"type":28,"name":"github.com"}]}\n'
LOST = '{"state":"rcode-failure","rcode":3,"question":[{"class":1,"type":1,"name":"nothere.example"}]}\n'
OWN = '{"state":"rcode-failure","rcode":3,"question":[{"class":1,"type":1,"name":"listening.example.org"}]}\n'
KEPT = '{"dump":[{"cache":[{"key":{"class":1,"type":1,"name":"time.cloudflare.com"},"rrs":[]}]}]}\n'


class Machine:
    """A computer that answers with what its resolver told."""

    def __init__(self, results, told):
        """Keep the answer, and what it was asked to do."""
        self.results, self.told, self.asked = Path(results), told, []

    def run(self, command, _seconds=30):
        """Remember the command. Reading the files gives the answer."""
        self.asked.append(command)
        return self.told if command.startswith("cat ") or command.endswith("--json=short") else ""


class Names(unittest.TestCase):
    """What was looked up, once each and in order."""

    def test_every_name_is_written_down_once(self):
        """Those found, those that do not exist, and those from before anybody listened."""
        with tempfile.TemporaryDirectory() as folder:
            machine = Machine(folder, KEPT + ASKED + "\n" + LOST + OWN)
            vm_names.listen(machine)
            vm_names.write_names(machine)
            written = (Path(folder) / "names-asked").read_text(encoding="utf-8")
        self.assertEqual(written, "github.com\nnothere.example\ntime.cloudflare.com\n")
        self.assertIn("resolvectl monitor", machine.asked[1])
        self.assertIn("resolvectl query listening.example.org", machine.asked[2])
        self.assertIn("systemctl stop names-asked", machine.asked[3])

    def test_a_sign_in_screen_that_asks_for_the_weather_is_told(self):
        """Image 201 showed the weather of London there, although the weather is off."""
        with tempfile.TemporaryDirectory() as folder:
            vm_names.expect_quiet_screen(Machine(folder, KEPT))
            with self.assertRaisesRegex(vm_names.Failure, "before anyone signs in: api.open-meteo.com"):
                vm_names.expect_quiet_screen(Machine(folder, KEPT.replace("time.cloudflare.com", vm_names.WEATHER)))

    def test_a_list_that_nobody_wrote_is_no_proof(self):
        """The test asks for a name of its own. Without it nobody listened, and the list says nothing."""
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(vm_names.Failure, "Nobody heard"):
                vm_names.write_names(Machine(folder, ASKED))
            self.assertFalse((Path(folder) / "names-asked").exists())

    def test_nobody_may_ask_where_the_computer_is(self):
        """A service that turns an address into a place was asked."""
        place = '{"question":[{"class":1,"type":1,"name":"ipinfo.io"}]}\n'
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(vm_names.Failure, "where this computer is: ipinfo.io"):
            vm_names.write_names(Machine(folder, ASKED + place + OWN))

    def test_a_quiet_computer_asked_for_nothing(self):
        """No line is no name."""
        self.assertEqual(vm_names.names_in("\n"), [])


if __name__ == "__main__":
    unittest.main()
