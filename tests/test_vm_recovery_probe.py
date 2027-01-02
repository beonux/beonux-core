"""The recovery VM can see the device nodes before udev publishes their partition properties."""
import subprocess
import unittest

from stand_in_vm import load

repair = load("vm_repair")

PROBE = r"""
set -euo pipefail
waits=0
sleep() { waits=$((waits + 1)); }
test() {
    if [[ $1 == -b ]]; then [[ $2 == /dev/test-esp || $2 == /dev/test-root ]]; else builtin test "$@"; fi
}
lsblk() {
    [[ ${!#} == /dev/test-disk ]] || exit 99
    case "$2" in
        PATH,PARTTYPE)
            if (( waits >= 1 )); then
                echo "/dev/test-esp c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
                if [[ $1 == -lnpo && $mode == duplicate ]]; then echo "/dev/extra c12a7328-f81f-11d2-ba4b-00a0c93ec93b"; fi
            fi ;;
        PATH,FSTYPE)
            if (( waits >= 2 )) && [[ $mode != missing ]]; then echo "/dev/test-root crypto_LUKS"; fi ;;
        *) echo 'reported target geometry' ;;
    esac
}
mode=$1
"""


class TestRecoveryDiscovery(unittest.TestCase):
    """The wait reads only the target. A missing or ambiguous result still fails."""

    def probe(self, mode):
        """Run the guest shell against the chosen sequence of device properties."""
        return subprocess.run(["bash", "-c", PROBE + repair.DISCOVER_INSTALLED + '\necho "read after $waits waits"', "test",
                               mode, "unused", "/dev/test-disk"], capture_output=True, text=True)

    def test_late_partition_properties_are_read_before_mounting(self):
        """Wait for the root signature even when the EFI partition is visible first."""
        result = self.probe("late")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("read after 2 waits", result.stdout)
        self.assertIn("/dev/test-esp", result.stdout)
        self.assertIn("/dev/test-root", result.stdout)

    def test_missing_and_ambiguous_targets_stop_with_the_disk_geometry(self):
        """A missing root or a duplicate EFI partition must identify the failing disk."""
        for mode in ("missing", "duplicate"):
            with self.subTest(mode=mode):
                result = self.probe(mode)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Expected one EFI partition and one encrypted root on /dev/test-disk", result.stderr)
                self.assertIn("reported target geometry", result.stderr)
