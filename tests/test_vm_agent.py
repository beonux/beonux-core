"""vm_agent.py on a stand-in with an agent, and with the faults that it has to tell."""
import base64
import unittest

from stand_in_guest import Guest, vm_machine
from test_vm_cases import WithGuest, vm_agent

Failure = vm_machine.Failure
# What the agent hears once these keys are pressed.
AFTER = {("ret",): "sees", ("shift",): "paused", ("meta_l", "alt", "esc"): "stopped"}


class Computer(Guest):
    """It takes pictures with its own tool alone, and an agent runs on it."""

    # The programs that get a picture, and a word that the agent never hears.
    looks, deaf, heard = ("ours",), "", ""
    bridge = '{"serverInfo": {"name": "beonux-agent"}}\nSystem Settings, on the page Privacy & security'

    def model(self):
        """The commands of this case, before those of the others."""
        return (
            (r"ls /tmp/(\w+)\.png", lambda command: command.split("/")[2] if command.split("/")[2].split(".")[0] in self.looks else ""),
            (r"unit=test-agent", lambda _: self.start()),
            (r"beonux-agent$", lambda _: self.bridge),
            (r"agents .ask", lambda _: setattr(self, "allowed", True)),
            (r"grep -qx (\w+)", self.last_word),
            (r"base64 -w0", base64.b64encode(b"a picture").decode()),
            *super().model(),
        )

    allowed = False

    def start(self):
        """Nobody may ask yet, or the person has just pressed Stop, or the question is on the screen."""
        self.hear("refused" if "agent-gone" in self.shots else "asking" if self.allowed else "off")

    def last_word(self, command):
        """Whether this is what the agent heard. The silence after a stop ends once it was noticed."""
        heard = command.endswith(f" {self.heard}")
        if heard and self.heard in ("refused", "terminal_typed"):
            self.hear("asking")
        return 0 if heard else (1, "")

    def hear(self, word):
        """The last word that the agent wrote down."""
        self.heard = "" if word == self.deaf else word

    def press(self, *keys, **_):
        """The answers of the person."""
        later = "wrote" if "agent-question-terminal" in self.shots else "terminal_typed"
        words = AFTER | ({("ret",): later} if "agent-gone" in self.shots else {})
        self.hear(words.get(keys, self.heard))


class TestAgent(WithGuest):
    """The whole way of an agent."""

    def computer(self, **traits):
        """One with these traits."""
        work = self.folder / f"agent-{len(list(self.folder.iterdir()))}"
        work.mkdir()
        found = Computer(None, work, work)
        for name, value in traits.items():
            setattr(found, name, value)
        return found

    def test_an_agent_comes_to_its_end(self):
        """With a picture of each step, and what the agent saw."""
        computer = self.computer()
        vm_agent.expect_agent(computer)
        self.assertLessEqual({"agent-question", "agent-sees", "agent-waits", "agent-gone", "agent-question-use", "agent-typed", "agent-question-terminal", "agent-terminal"}, set(computer.shots))
        self.assertEqual((computer.results / "agent-saw.png").read_bytes(), b"a picture")

    def test_each_fault_of_an_agent_is_told(self):
        """With the step that did not come."""
        for word, told in (("off", "may not ask"), ("asking", "waits for an answer"), ("sees", "sees the desktop"),
                           ("paused", "waits after a key"), ("stopped", "end of the agent"), ("refused", "silence after a stop"), ("terminal_typed", "not in a terminal"), ("wrote", "terminal it was allowed")):
            with self.subTest(word), self.assertRaisesRegex(Failure, told):
                vm_agent.expect_agent(self.computer(deaf=word))

    def test_a_picture_in_wrong_hands_is_told(self):
        """And none in the right ones."""
        for looks, told in ((), "the screenshot tool: .* should be there"), (("ours", "script"), "a script .* should not be there"):
            with self.subTest(told), self.assertRaisesRegex(Failure, told):
                vm_agent.expect_agent(self.computer(looks=looks))

    def test_a_bridge_that_leads_nowhere_is_told(self):
        """It has to answer, and to name the page with the switch."""
        for bridge in "", '{"serverInfo": {"name": "beonux-agent"}}', "Privacy & security":
            with self.subTest(bridge), self.assertRaisesRegex(Failure, "does not say where agents are let in"):
                vm_agent.expect_agent(self.computer(bridge=bridge))

    def test_the_agent_is_a_whole_program(self):
        """Its text can be read by Python, and so can the one that writes."""
        for text in vm_agent.AGENT, vm_agent.HAND:
            compile(text, "agent.py", "exec")


if __name__ == "__main__":
    unittest.main()
