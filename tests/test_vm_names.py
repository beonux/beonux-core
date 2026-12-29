"""The names that an image looks up are read from what its resolver tells."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("vm_names", ROOT / "scripts/vm_names.py")
vm_names = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vm_names)

# As systemd 261 tells them: one line for each question, and all that it remembers in one line.
ASKED = '{"state":"success","question":[{"class":1,"type":1,"name":"github.com"},{"class":1,"type":28,"name":"github.com"}]}\n'
LOST = '{"state":"rcode-failure","rcode":3,"question":[{"class":1,"type":1,"name":"nothere.example"}]}\n'
KEPT = '{"dump":[{"cache":[{"key":{"class":1,"type":1,"name":"time.cloudflare.com"},"rrs":[]}]}]}\n'


class Machine:
    """A computer that answers with what its resolver told."""

    def __init__(self, results, told):
        """Keep the answer, and what it was asked to do."""
        self.results, self.told, self.asked = Path(results), told, []

    def run(self, command):
        """Remember the command. Reading the files gives the answer."""
        self.asked.append(command)
        return self.told if command.startswith("cat ") else ""


class Names(unittest.TestCase):
    """What was looked up, once each and in order."""

    def test_every_name_is_written_down_once(self):
        """Those found, those that do not exist, and those from before anybody listened."""
        with tempfile.TemporaryDirectory() as folder:
            machine = Machine(folder, KEPT + ASKED + "\n" + LOST)
            vm_names.listen(machine)
            vm_names.write_names(machine)
            written = (Path(folder) / "names-asked").read_text(encoding="utf-8")
        self.assertEqual(written, "github.com\nnothere.example\ntime.cloudflare.com\n")
        self.assertIn("resolvectl monitor", machine.asked[1])
        self.assertEqual(machine.asked[2], "systemctl stop names-asked")

    def test_a_quiet_computer_asked_for_nothing(self):
        """No line is no name."""
        self.assertEqual(vm_names.names_in("\n"), [])


if __name__ == "__main__":
    unittest.main()
