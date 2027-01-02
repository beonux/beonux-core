"""Run each VM promise again with one failed guest command at a time."""
import tempfile
from pathlib import Path

from test_vm_cases import Failure, WithGuest

# These commands are allowed to return an error.
ANY_ANSWER = ("niri msg action quit",)


class TestEveryPromise(WithGuest):
    """No command of a case may fail unnoticed."""

    def check(self, case):
        """Run the case once, then once for each of its commands with that one failing."""
        # The site has another port each time, so a command counts up to its address.
        asked = dict.fromkeys(command.partition("10.0.2.2")[0] for command in self.run_case(case).asked)
        silent = []
        for command in asked:
            if any(part in command for part in ANY_ANSWER) or command == "pgrep -u beonux":
                continue
            # Each injected failure makes its own disk and screenshots. Release them before the next trial.
            with tempfile.TemporaryDirectory(dir=self.folder) as trial:
                try:
                    self.run_case(case, str(Path(trial) / "guest"), {command: (1, "broken")})
                except Failure:
                    continue
                silent.append(command)
        return asked, silent

    def test_the_sign_in_case_asks_and_stops_at_a_failure(self):
        """Every command that fails there stops the case."""
        asked, silent = self.check("signin")
        self.assertGreater(len(asked), 70)
        self.assertEqual(silent, [])

    def test_the_tamper_case_ends_with_a_refusal(self):
        """The last command there must fail, so it is not tried here."""
        _, silent = self.check("tamper")
        self.assertEqual(silent, [])

    def test_the_update_case_is_refused_once_and_then_works(self):
        """The first try must be refused, and the second must work."""
        _, silent = self.check("update")
        self.assertEqual(silent, [])

    def test_the_rollback_case_fails_only_on_the_new_version(self):
        """The check of the login screen fails there on purpose, on the new version only."""
        _, silent = self.check("rollback")
        self.assertEqual(silent, [])
