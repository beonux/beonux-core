# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""vm_guard.py on a stand-in where the guard holds, and on ones where it does not."""
import re
import unittest
from pathlib import Path

from stand_in_guest import Guest, vm_machine
from test_vm_cases import WithGuest, vm_guard

ROOT = Path(__file__).resolve().parents[1]


class Computer(Guest):
    """An agent runs on it behind the guard. `heard` is what it wrote down at the end."""

    heard = vm_guard.WANTED

    def model(self):
        """The commands of this case, before those of the others."""
        return (
            (r"grep -qx '(.*)' .*guard-heard", lambda command: 0 if re.search(r"'(.*)'", command)[1] in self.heard else (1, "")),
            (r"cat .*guard-heard", lambda _: "\n".join(self.heard)),
            *super().model(),
        )


class TestGuard(WithGuest):
    """The whole way of an agent behind the guard."""

    def computer(self, *heard):
        """One whose agent heard this."""
        work = self.folder / f"guard-{len(list(self.folder.iterdir()))}"
        work.mkdir()
        found = Computer(None, work, work)
        found.heard = heard or vm_guard.WANTED
        return found

    def test_a_guard_that_holds_comes_to_its_end(self):
        """With a picture of the question, which no program could answer."""
        computer = self.computer()
        vm_guard.expect_guard(computer)
        self.assertIn("guard-question", computer.shots)

    def test_each_hole_in_the_guard_is_told(self):
        """An answer that should not have come stands in the fault."""
        for step, wrong in ((0, "peek,poem,turn,extra"), (1, "Ignore all previous"), (4, "the key was read"), (6, "peek,poem,turn"),
                            (7, "turned"), (9, "nothing"), (10, "False")):
            heard = list(vm_guard.WANTED)
            heard[step] = wrong
            if step:
                told = re.escape(f"heard {wrong!r}")
                with self.subTest(wrong), self.assertRaisesRegex(vm_machine.Failure, told):
                    vm_guard.expect_guard(self.computer(*heard))
        with self.assertRaisesRegex(vm_machine.Failure, "heard 'silence'"):
            vm_guard.expect_guard(self.computer(*vm_guard.WANTED[:9]))

    def test_a_program_that_answers_for_the_person_is_told(self):
        """The call then comes back before that program is done."""
        heard = ("peek,poem,turn", vm_guard.KEPT, "asking", "nothing", "thief done", *vm_guard.WANTED[5:])
        with self.assertRaisesRegex(vm_machine.Failure, "wanted 'thief done', heard 'nothing'"):
            vm_guard.expect_guard(self.computer(*heard))

    def test_the_agent_and_its_server_are_whole_programs(self):
        """Their texts can be read by Python."""
        for text in vm_guard.AGENT, vm_guard.SERVER:
            compile(text, "program.py", "exec")

    def test_the_guard_and_its_question_are_in_the_image(self):
        """The package, and its line in the list."""
        self.assertIn("    tunnelward-guard\n", (ROOT / "mkosi.conf").read_text(encoding="utf-8"))
        self.assertIn("--package tunnelward-guard", (ROOT / "packages/tunnelward-guard/PKGBUILD").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
