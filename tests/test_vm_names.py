"""The names that an image looks up are read from what its resolver tells."""

import importlib.util
import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location("vm_names", ROOT / "scripts/vm_names.py")
vm_names = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vm_names)

# As systemd 261 tells them: one line for each question.
ASKED = '{"state":"success","question":[{"class":1,"type":1,"name":"github.com"},{"class":1,"type":28,"name":"github.com"}]}\n'
LOST = '{"state":"rcode-failure","rcode":3,"question":[{"class":1,"type":1,"name":"nothere.example"}]}\n'
OWN = ('{"state":"rcode-failure","rcode":3,"question":[{"class":1,"type":1,"name":"listening.example.org"}],'
       '"answer":[{"rr":{"key":{"class":1,"type":6,"name":"example.org"},"mname":"ns.example.org"}}]}\n')
TIME = '{"state":"success","question":[{"class":1,"type":1,"name":"time.cloudflare.com"}],"answer":[{"rr":{"key":{"name":"time.cloudflare.com"}}}]}\n'


class Machine:
    """A computer that answers with what its resolver told."""

    def __init__(self, results, told):
        """Keep the answer, and what it was asked to do."""
        self.results, self.told, self.asked = Path(results), told, []

    def run(self, command, _seconds=30):
        """Remember the command. Reading the files gives the answer."""
        self.asked.append(command)
        return self.told if "cat " in command else ""


class Resolver(Machine):
    """Answers from resolved and the kernel for one controlled lookup."""

    def __init__(self, folder, endpoints, status=0):
        super().__init__(folder, "")
        self.endpoints, self.status = endpoints, status

    def run(self, command, _seconds=30):
        """Return the link configuration or the recorded packet destinations."""
        self.asked.append(command)
        if command.startswith("resolvectl --json"):
            return json.dumps([{"servers": None}, {"ifname": "eth0", "servers": [{"addressString": "10.0.2.3"}]}])
        if command.startswith("nft -j"):
            return json.dumps({"nftables": [{"set": {"elem": [{"concat": item} for item in self.endpoints]}}, {"set": {}}]})
        return ""

    def try_run(self, command, _seconds=30):
        """Report whether the uncached lookup succeeded."""
        self.asked.append(command)
        return self.status, ""


class Names(unittest.TestCase):
    """What was looked up, once each and in order."""

    def test_every_name_is_written_down_once(self):
        """Those found and those that do not exist."""
        with tempfile.TemporaryDirectory() as folder:
            machine = Machine(folder, TIME + ASKED + "\n" + LOST + OWN)
            vm_names.write_names(machine)
            written = (Path(folder) / "names-asked").read_text(encoding="utf-8")
        self.assertEqual(written, "github.com\nnothere.example\ntime.cloudflare.com\n")
        self.assertIn("resolvectl query listening.example.org", machine.asked[0])

    def test_a_sign_in_screen_that_asks_for_anything_is_told(self):
        """Image 201 showed the weather of London there, although the weather is off. The time is allowed."""
        with tempfile.TemporaryDirectory() as folder:
            vm_names.expect_quiet_screen(Machine(folder, TIME + OWN))
            with self.assertRaisesRegex(vm_names.Failure, "Before anyone signs in, the computer asks for: github.com"):
                vm_names.expect_quiet_screen(Machine(folder, TIME + ASKED + OWN))
            self.assertEqual((Path(folder) / "names-before-sign-in").read_text(encoding="utf-8"), "github.com\ntime.cloudflare.com\n")

    def test_a_list_that_nobody_wrote_is_no_proof(self):
        """The test asks for a name of its own. Without it nobody listened, and the list says nothing."""
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(vm_names.Failure, "Nobody heard"):
                vm_names.write_names(Machine(folder, ASKED))
            self.assertFalse((Path(folder) / "names-asked").exists())

    def test_the_weather_waits_for_a_person(self):
        """The shell asked for it at once, while the privacy text says that it is off until somebody turns it on."""
        weather = f'{{"question":[{{"class":1,"type":1,"name":"{vm_names.WEATHER}"}}]}}\n'
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(vm_names.Failure, "nobody turned the weather on"):
            vm_names.expect_private_weather(Machine(folder, ASKED + weather + OWN))

    def test_nobody_may_ask_where_the_computer_is(self):
        """A service that turns an address into a place was asked."""
        place = '{"question":[{"class":1,"type":1,"name":"ipinfo.io"}]}\n'
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(vm_names.Failure, "where this computer is: ipinfo.io"):
            vm_names.write_names(Machine(folder, ASKED + place + OWN))

    def test_a_new_terminal_asks_for_no_tool(self):
        """Image b0b6dd3 asked the servers of Node, Rust and Zig, because our own list wanted the newest of each."""
        tool = '{"question":[{"class":1,"type":1,"name":"nodejs.org"}]}\n'
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(vm_names.Failure, "nobody asked for: nodejs.org"):
            vm_names.write_names(Machine(folder, ASKED + tool + OWN))
        wanted = tomllib.loads((ROOT / "mkosi.extra/usr/share/beonux/mise/config.toml").read_text(encoding="utf-8"))
        self.assertNotIn("tools", wanted)

    def test_the_time_servers_are_those_of_the_image(self):
        """The one exception is read from the file that the image has."""
        text = (ROOT / "mkosi.extra/etc/ntpd-rs/ntp.toml").read_text(encoding="utf-8")
        self.assertEqual({source["address"] for source in tomllib.loads(text)["source"]}, vm_names.TIME)

    def test_private_dns_observes_the_resolver_sockets(self):
        """A successful lookup alone would also pass with the switch off."""
        with tempfile.TemporaryDirectory() as folder:
            machine = Resolver(folder, [("2606:4700:4700::1111", 6, 853)])
            vm_names.check_lookup_route(machine, "private")
            saved = json.loads((Path(folder) / "dns-private.json").read_text())
        self.assertEqual(saved["endpoints"], [{"address": "2606:4700:4700::1111", "transport": "tcp", "port": 853}])
        self.assertEqual(saved["query_exit_status"], 0)
        self.assertIn("delete table", machine.asked[-1])

    def test_a_connection_attempt_does_not_count_as_an_answer(self):
        """A network can discard encrypted queries even with the correct destination."""
        with tempfile.TemporaryDirectory() as folder:
            machine = Resolver(folder, [("1.1.1.1", 6, 853)], status=124)
            with self.assertRaisesRegex(vm_names.Failure, "lookup exited 124"):
                vm_names.check_lookup_route(machine, "private")
            saved = json.loads((Path(folder) / "dns-private.json").read_text())
        self.assertEqual(saved["query_exit_status"], 124)

    def test_network_dns_uses_only_an_address_from_the_network(self):
        """The JSON from resolved includes global and link-specific servers."""
        for phase in ("before", "after"):
            with self.subTest(phase=phase), tempfile.TemporaryDirectory() as folder:
                machine = Resolver(folder, [("10.0.2.3", 17, 53), ("10.0.2.3", 6, 53)])
                vm_names.check_lookup_route(machine, phase)

    def test_wrong_and_missing_destinations_leave_evidence(self):
        """A second destination in the clear, the wrong provider and an empty recording all fail."""
        for phase, endpoints in (("private", [("1.1.1.1", 6, 853), ("10.0.2.3", 17, 53)]),
                                 ("private", []), ("private", [("1.1.1.1", 17, 853)]),
                                 ("after", [("1.1.1.1", 6, 853)]), ("before", [("9.9.9.9", 17, 53)])):
            with self.subTest(phase=phase, endpoints=endpoints), tempfile.TemporaryDirectory() as folder:
                machine = Resolver(folder, endpoints)
                with self.assertRaisesRegex(vm_names.Failure, "DNS destinations"):
                    vm_names.check_lookup_route(machine, phase)
                self.assertTrue((Path(folder) / f"dns-{phase}.json").exists())
                self.assertIn("delete table", machine.asked[-1])

    def test_a_quiet_computer_asked_for_nothing(self):
        """No line is no name."""
        self.assertEqual(vm_names.names_in("\n"), [])


if __name__ == "__main__":
    unittest.main()
