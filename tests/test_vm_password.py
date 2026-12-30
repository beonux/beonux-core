"""Only a wrong password counts as one: the check itself, against images that count wrongly."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from stand_in_vm import load

vm_password = load("vm_password")


class Image:
    """An image that counts `closed` entries for closed questions and `mistake` for a wrong password."""

    def __init__(self, closed, mistake, said="[sudo] password for beonux:"):
        """What it counts and says."""
        self.counts, self.said, self.commands = [closed, mistake], said, []

    def run(self, command, _seconds=30):
        """Answer as the image would."""
        self.commands.append(command)
        if command == vm_password.ENTRIES:
            return f"{self.counts.pop(0)}\n"
        return self.said


class PasswordTests(unittest.TestCase):
    """Each way in which the count can be wrong."""

    def test_a_fair_count(self):
        """The count is empty before and after."""
        image = Image(0, 1)
        vm_password.expect_fair_count(image)
        self.assertIn("--reset", image.commands[0])
        self.assertIn("--reset", image.commands[-1])

    def test_an_answer_waits_for_its_question(self):
        """An answer that came too early was forgotten, and sudo waited for ever."""
        with tempfile.TemporaryDirectory() as folder:
            seen = Path(folder) / "asked"
            wait = vm_password.asked(2).replace(vm_password.SEEN, str(seen))
            seen.write_text("[sudo] password for beonux:\n")
            with subprocess.Popen(["bash", "-c", wait]) as waiting:
                with self.assertRaises(subprocess.TimeoutExpired):
                    waiting.wait(0.6)
                seen.write_text("[sudo] password for beonux:\nSorry, try again.\n[sudo] password for beonux:")
                self.assertEqual(waiting.wait(10), 0)
        for command in vm_password.CLOSED, vm_password.MISTAKE:
            self.assertLess(command.index(vm_password.asked(1)), command.index(vm_password.ASK))

    def test_an_unfair_count(self):
        """Closed questions count, a mistake does not, or nobody asked."""
        for image, words in ((Image(5, 1), "five closed"), (Image(0, 0), "one wrong"), (Image(0, 1, "no"), "Nobody")):
            with self.subTest(words), self.assertRaisesRegex(vm_password.Failure, words):
                vm_password.expect_fair_count(image)


if __name__ == "__main__":
    unittest.main()
