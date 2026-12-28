"""The case "install" of test-vm.py: our installer, an encrypted disk, and a start screen that asks."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import RECOVERY, Guest, vm_machine
from stand_in_vm import Clock, load

test_vm = load("test-vm")
vm_install = sys.modules["vm_install"]
Failure = vm_machine.Failure
# Asks what our installer asks, in its words. Its first argument is what it does wrong.
INSTALLER = r"""
import sys, termios
fault = sys.argv[1]
quiet = termios.tcgetattr(0)
quiet[3] &= ~termios.ECHO
termios.tcsetattr(0, termios.TCSANOW, quiet)
def ask(question):
    print(question, end=" ", flush=True)
    return input()
first, again = ask("Passphrase:"), ask("Again:")
assert first == again == "blue river stone"
if fault == "stops":
    sys.exit("No disk is left.")
if fault == "tells":
    print(first)
assert ask("Type ERASE to go on:") == "ERASE"
key = "abcdefgh-" * 7 + "abcdefgh"
print(f"\n  {key}\n")
assert ask("Type it to show that you have it:") == key
print("Take the USB key out and start the computer again.")
sys.exit(3 if fault == "fails" else 0)
"""


class TestInstallation(unittest.TestCase):
    """The case with a made-up system, and tools that only write down what they were asked."""

    def setUp(self):
        """A packed image, one computer, and a clock that does not wait."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.packed = self.folder / "beonux-v3_0.0.1.raw.zst"
        self.packed.write_bytes(b"image")
        for module in (test_vm, vm_install, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=Clock(), PATIENCE=1))
        self.asked = []
        self.enterContext(mock.patch.object(vm_install.subprocess, "run", self.tool))
        self.enterContext(mock.patch.object(vm_install.subprocess, "check_output", self.tool))

    def tool(self, command, **_):
        """Stands in for gpg and mkfs.ext4."""
        self.asked.append(command)
        return b"a key"

    def guest(self, **broken):
        """A computer whose answers to some commands are others."""
        work = Path(tempfile.mkdtemp(dir=self.folder))
        found = Guest(None, work, work)
        found.broken = broken
        return found

    def fails(self, words, guest):
        """The case ends with these words."""
        with self.assertRaisesRegex(Failure, words):
            test_vm.case_install(guest, self.packed)

    def test_the_disk_opens_with_both_secrets_and_not_with_another(self):
        """Three starts: the installer, then once with each secret, without a serial line."""
        guest = self.guest()
        test_vm.case_install(guest, self.packed)
        self.assertEqual((guest.starts, guest.wrong, guest.serial, guest.disks), (3, 1, False, []))
        self.assertEqual((guest.disk.name, guest.disk.stat().st_size), ("target.raw", 40 * 1024**3))
        for name in ("passphrase-1", "passphrase-2", "recovery-1"):
            self.assertIn(name, guest.shots)
        medium = guest.work / "medium"
        self.assertEqual((medium / "SHA256SUMS").read_text(encoding="utf-8"),
                         "6105d6cc76af400325e94d588ce511be5bfdbb73b437dc51eca43917d7a43e3d  beonux-v3_0.0.1.raw.zst\n")
        self.assertEqual((medium / "key").read_bytes(), b"a key")
        self.assertEqual([command[0] for command in self.asked], ["gpg", "gpg", "gpg", "mkfs.ext4"])
        self.assertIn(f"{5 * 11 // 10 // 1024 + 65536}k", self.asked[-1])

    def test_a_start_screen_that_asks_nothing_is_seen(self):
        """The keys may work all the same: what counts is what a person sees."""
        guest = self.guest()
        draw = guest.screenshot
        guest.screenshot = lambda name: draw(name) if not guest.asks else (guest.results / f"{name}.png").write_bytes(b"logo")
        self.fails("never showed that it wants the passphrase", guest)

    def test_what_the_installer_gets_wrong_is_seen(self):
        """No key, a file left behind, and a secret in the journal."""
        self.fails("gave no recovery key:\nnone", self.guest(**{"python3 /run/person.py": "none"}))
        self.fails("test ! -e /run/beonux-install", self.guest(**{"test ! -e /run/beonux-install": (1, "")}))
        self.fails("journalctl", self.guest(**{"! journalctl": (1, vm_install.PASS)}))

    def test_a_disk_that_can_be_read_is_seen(self):
        """And so is a search that would find nothing on any disk."""
        guest = self.guest()

        def leak(command):
            """The person's file reaches the disk as it is."""
            guest.write_plain(command)
            with guest.disk.open("ab") as disk:
                disk.write(command.split()[1].encode())

        guest.broken = {"/home/beonux/secret": leak}
        self.fails("can be read without the passphrase", guest)
        self.fails("cannot find a word that is on the disk", self.guest(**{"/home/beonux/secret": ""}))

    def test_a_word_across_two_parts_is_found(self):
        """The disk is read in parts, which overlap."""
        path = self.folder / "disk"
        with path.open("wb") as disk:
            disk.seek(vm_install.PART - 3)
            disk.write(b"across")
        with mock.patch.object(vm_install.os, "lseek", side_effect=[0, vm_install.PART, OSError]):
            self.assertTrue(vm_install.holds(path, b"across"))
            self.assertFalse(vm_install.holds(path, b"nowhere"))


class TestPerson(unittest.TestCase):
    """The answers at the terminal, given to a small installer that asks in the same words."""

    def answer(self, fault):
        """Run both in a terminal of their own. Returns the end and the output."""
        with tempfile.TemporaryDirectory() as folder:
            installer, person = Path(folder, "installer.py"), Path(folder, "person.py")
            installer.write_text(INSTALLER, encoding="utf-8")
            person.write_text(vm_install.PERSON, encoding="utf-8")
            done = subprocess.run([sys.executable, person, vm_install.PASS, sys.executable, installer, fault],
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30, check=False)
        return done.returncode, done.stdout.strip(), done.stderr

    def test_the_key_comes_back(self):
        """Only the key is printed."""
        self.assertEqual(self.answer("none")[:2], (0, RECOVERY))

    def test_each_fault_is_told(self):
        """An early end, a passphrase on the screen, and an exit status."""
        status, _, said = self.answer("stops")
        self.assertEqual(status, 1)
        self.assertRegex(said, "(?s)No disk is left.*ended before: to go on:")
        self.assertIn("The passphrase was shown.", self.answer("tells")[2])
        self.assertEqual(self.answer("fails")[0], 3)


if __name__ == "__main__":
    unittest.main()
