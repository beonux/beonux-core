"""The base-memory sample belongs to a fresh boot with both graphical sessions gone."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_vm import load

test_vm = load("test-vm")


class BaseMemoryTests(unittest.TestCase):
    """Use the normal image startup, then explicitly check the state at the sample."""

    def test_the_base_has_no_desktop_process(self):
        """The sample follows the last graphical process and includes the installed cache comparison."""
        with tempfile.TemporaryDirectory() as folder:
            pc = mock.Mock(results=Path(folder))
            pc.run.return_value = "guest output"
            pc.try_run.return_value = (0, "guest output")
            test_vm.CASES["base"](pc, None)
            pc.start.assert_called_once_with()
            checks = [call.args[1] for call in pc.wait_for.call_args_list]
            self.assertIn("pgrep -u greeter", checks[0])
            self.assertIn("pgrep -x makiniri", checks[-1])
            self.assertIn("guest output", (pc.results / "base-memory.log").read_text())
            self.assertIn("guest output", (pc.results / "library-cache.log").read_text())

    def test_a_failed_cache_check_retains_its_output(self):
        """A missing or unreadable image cache is visible in the artifact."""
        with tempfile.TemporaryDirectory() as folder:
            pc = mock.Mock(results=Path(folder))
            pc.run.return_value = "memory"
            pc.try_run.return_value = (1, "cannot read the installed cache")
            with self.assertRaisesRegex(test_vm.Failure, "cannot read the installed cache"):
                test_vm.CASES["base"](pc, None)
            self.assertIn("cannot read", (pc.results / "library-cache.log").read_text())


if __name__ == "__main__":
    unittest.main()
