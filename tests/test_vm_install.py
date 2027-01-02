"""The case "install" of test-vm.py: our installer, an encrypted disk, and a start screen that asks."""

import errno
import json
import os
import shutil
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
vm_repair = sys.modules["vm_repair"]
Failure = vm_machine.Failure
# Asks what our installer asks, in its words. Its first argument is what it does wrong.
INSTALLER = r"""
import sys, termios
fault = sys.argv[1]
quiet = termios.tcgetattr(0)
quiet[3] &= ~termios.ECHO
termios.tcsetattr(0, termios.TCSANOW, quiet)
def ask(question):
    termios.tcflush(0, termios.TCIFLUSH)
    print(question, end=" ", flush=True)
    return input()
first, again = ask("Passphrase:"), ask("Again:")
assert first == again == "lazy blue river"
if fault == "stops":
    sys.exit("No disk is left.")
if fault == "tells":
    print(first)
assert ask("Type ERASE to go on:") == "ERASE"
print("Keep this window open: it shows the recovery key at the end.")
key = "abcdefgh-" * 7 + "abcdefgh"
print(f"\n  {key}\n")
assert ask("Type it to show that you have it:") == key
print("Take the USB stick out and start the computer again.", flush=True)
# A Mac forgets what a terminal has not read yet when its last program ends.
termios.tcdrain(1)
sys.exit(3 if fault == "fails" else 0)
"""

# A repair shell in the words of beonux-recovery. It answers as a disk would, or has one fault.
SHELL = r"""
import os, sys, termios, time
fault = sys.argv[1]
quiet = termios.tcgetattr(0)
quiet[3] &= ~termios.ECHO
termios.tcsetattr(0, termios.TCSANOW, quiet)
print("This disk is locked. Type your passphrase or your recovery key.")
# cryptsetup asks in the language of the system. Run 52811723880 waited in vain for the English words.
asks = "Enter passphrase for" if os.environ["LC_ALL"] == "C.UTF-8" else "Saisissez la phrase secrète pour"
print(asks, "/dev/vda5:", end=" ", flush=True)
if fault == "silent":
    time.sleep(20)
secret = input()
if fault == "stops":
    sys.exit("No key available with this passphrase.")
if fault == "tells":
    print(secret)
print("Entering the repair shell; type exit to leave it.", flush=True)
assert "only-on-the-key" in input()
if fault == "elsewhere":
    sys.exit(1)
print("disk-42 keep", flush=True)
assert "mended" in input()
if fault == "open":
    sys.exit(1)
print("whole-42", flush=True)
assert input() == "exit"
sys.exit(3 if fault == "fails" else 0)
"""


class TestInstallation(unittest.TestCase):
    """The case with a made-up system."""

    def setUp(self):
        """One folder, and a clock that does not wait."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for module in (test_vm, vm_install, vm_machine, test_vm.vm_times):
            self.enterContext(mock.patch.multiple(module, time=Clock(), PATIENCE=1))

    def guest(self, **broken):
        """A computer whose answers to some commands are others."""
        work = Path(tempfile.mkdtemp(dir=self.folder))
        found = Guest(None, work, work)
        found.broken = broken
        return found

    def test_both_restored_menus_must_match_the_stick(self):
        """Compare real files using only the checksum program available on the image."""
        tools = self.folder / "bin"
        tools.mkdir()
        (tools / "sha256sum").symlink_to(shutil.which("sha256sum"))
        stick, disk = (self.folder / name for name in ("stick", "disk"))
        menus = ["EFI/BOOT/BOOTX64.EFI", "EFI/systemd/systemd-bootx64.efi"]
        for name in menus:
            for folder in (stick, disk):
                (folder / name).parent.mkdir(parents=True)
                (folder / name).write_bytes(name.encode())
        env = dict(os.environ, PATH=str(tools), stick=str(stick), start=str(disk), menu=menus[0])

        def check():
            """Run precisely the comparison from the USB recovery trial."""
            return subprocess.run(["/bin/bash", "-eu", "-o", "pipefail", "-c", vm_repair.CHECK_MENUS],
                                  env=env, capture_output=True, text=True, check=False)

        same = check()
        self.assertEqual(same.returncode, 0, same.stderr)
        for name in menus:
            with self.subTest(name=name):
                (disk / name).write_bytes(b"wrong")
                self.assertNotEqual(check().returncode, 0)
                (disk / name).unlink()
                self.assertNotEqual(check().returncode, 0)
                (disk / name).write_bytes(name.encode())
        (stick / menus[0]).unlink()
        self.assertNotEqual(check().returncode, 0)

    def test_no_key_before_the_start_screen_is_there(self):
        """A key that comes while the start program loads opens its menu, and that waits for ever."""
        guest, shown, pressed = self.guest(), iter([b"black", b"menu", *[b"logo" * 2500] * 2, b"dot" * 4000]), []
        screen = {"now": b""}

        def picture(name):
            """The next picture of the start, and one more dot while a letter stands."""
            if not pressed or pressed[-1] == "x":
                screen["now"] = next(shown, screen["now"])
            else:
                screen["now"] = b"logo" * 2500
            (guest.results / f"{name}.png").write_bytes(screen["now"])

        def press(key):
            """Note the key, if one is allowed now."""
            self.assertGreater(len(screen["now"]), 5000, "a key before the start screen")
            pressed.append(key)

        with mock.patch.multiple(guest, screenshot=picture, press=press):
            vm_install.wait_for_question(guest, "start")
        self.assertEqual(pressed, ["x", "backspace"])

    def test_the_menu_of_the_start_program_is_left_again(self):
        """The firmware's logo looks like a start screen, and the key opened the menu."""
        guest, pressed = self.guest(), []
        logo, start = b"firmware" * 1500, b"start" * 2500

        def picture(name):
            """The logo until the first key, the menu until Enter, and then the start screen."""
            typed = pressed[-1:] == ["x"] and "ret" in pressed
            shown = b"dot" * 4000 if typed else start if "ret" in pressed else b"menu" if pressed else logo
            (guest.results / f"{name}.png").write_bytes(shown)

        with mock.patch.multiple(guest, screenshot=picture, press=pressed.append):
            vm_install.wait_for_question(guest, "start")
        self.assertEqual(pressed, ["x", "backspace", "ret", "x", "backspace"])

    def fails(self, words, guest):
        """The case ends with these words."""
        with self.assertRaisesRegex(Failure, words):
            test_vm.case_install(guest, None)

    def test_the_disk_opens_with_both_secrets_and_not_with_another(self):
        """The installer, once with each secret, the USB stick for the repair, and the mended disk, without a serial line."""
        for case, sector in (("install", 4096), ("install-512", 512)):
            with self.subTest(case=case):
                guest = self.guest()
                test_vm.CASES[case](guest, None)
                self.assertEqual((guest.starts, guest.wrong, guest.serial, guest.disks), (5, 3, False, []))
                self.assertEqual((guest.disk.name, guest.disk.stat().st_size), ("target.raw", vm_install.DISK))
                self.assertEqual(guest.sector, sector)
                self.assertIn(f'test "$(blockdev --getss /dev/vda)" = {sector}', guest.asked)
                for name in ("passphrase-1", "passphrase-4", "installed-desktop", "recovery-1", "mended-1"):
                    self.assertIn(name, guest.shots)
                self.assertFalse(guest.usb)
                self.assertTrue((guest.results / "installed-recovery.log").is_file())
                self.assertTrue((guest.results / "copied-disk-id.log").is_file())

    def test_an_install_with_a_next_build_unlocks_the_disk_for_the_update_trial(self):
        """The regular installation command passes its German-layout disk unlock to the two-version trial."""
        guest = self.guest()
        release = mock.Mock()
        def run_trial(machine, build, unlock):
            """Exercise the same disk and keyboard callback that the full trial uses."""
            self.assertIs(machine, guest)
            self.assertIs(build, release)
            with mock.patch.object(test_vm, "wait_for_question") as question, mock.patch.object(machine, "type") as keyboard:
                unlock("rolled-back")
                question.assert_called_once_with(machine, "rolled-back-1")
                keyboard.assert_called_once_with(vm_install.PASS.translate(vm_install.GERMAN))
        with mock.patch.object(test_vm, "check_installed_rollback", side_effect=run_trial) as trial:
            test_vm.case_install(guest, release)
        trial.assert_called_once()

    def test_a_failed_recovery_on_the_installed_disk_fails_the_trial(self):
        """The recovery command must finish before the disk is tried again."""
        guest = self.guest(**{"bash /run/check-installed-recovery": (1, "Recovery failed on the installed disk")})
        with self.assertRaisesRegex(Failure, "Recovery failed on the installed disk"):
            test_vm.case_install(guest, None)
        self.assertFalse((guest.results / "installed-recovery.log").exists())

    def test_recovery_keeps_secrets_out_of_its_report(self):
        """Redact command failures and refuse to save a guest transcript that contains a secret."""
        for result in ((1, RECOVERY), (0, vm_install.PASS)):
            with self.subTest(status=result[0]):
                guest = self.guest(**{"bash /run/check-installed-recovery": result})
                with self.assertRaises(Failure) as failure:
                    vm_repair.check_installed_recovery(guest, RECOVERY)
                self.assertNotIn(RECOVERY, str(failure.exception))
                self.assertNotIn(vm_install.PASS, str(failure.exception))
                self.assertFalse((guest.results / "installed-recovery.log").exists())

    def test_unlocking_the_installed_disk_is_not_enough_to_pass(self):
        """The fresh account must reach the desktop on the first disk-only boot."""
        guest = self.guest(**{"pgrep -u beonux -x makiniri": (1, "")})
        self.fails("desktop", guest)
        self.assertEqual((guest.disk.name, guest.usb, guest.disks), ("target.raw", False, []))
        self.assertNotIn("installed-desktop", guest.shots)

    def test_a_start_screen_that_asks_nothing_is_seen(self):
        """The keys may work all the same: what counts is what a person sees."""
        guest = self.guest()
        draw = guest.screenshot
        guest.screenshot = lambda name: draw(name) if not guest.asks else (guest.results / f"{name}.png").write_bytes(b"logo")
        self.fails("never showed that it wants the passphrase", guest)

    def test_the_empty_disk_ends_with_a_whole_block(self):
        """The installer stopped at once on a disk of 4096-byte blocks whose last one was cut off. No real disk is."""
        self.assertEqual(vm_install.DISK % 4096, 0)

    def test_what_the_installer_gets_wrong_is_seen(self):
        """No key, a file left behind, and a secret in the journal."""
        self.fails("gave no recovery key:\nnone", self.guest(**{"python3 /run/person.py": "none"}))
        self.fails("is-active beonux-writing", self.guest(**{"systemctl is-active beonux-writing": (3, "inactive")}))
        self.fails("test ! -e /run/beonux-install", self.guest(**{"test ! -e /run/beonux-install": (1, "")}))
        self.fails("journalctl", self.guest(**{"journalctl -b": (1, vm_install.PASS)}))

    def test_the_installer_owns_the_sleep_block_only_while_writing(self):
        """A desktop inhibitor, a delay or a block only on sleep cannot protect a closed lid."""
        original = ["sleep:handle-lid-switch", "Beonux", "Installing", "block", 0, 814]
        for index, value in ((0, "sleep"), (1, "Desktop"), (3, "delay"), (4, 1000)):
            row = original.copy()
            row[index] = value
            guest = self.guest(ListInhibitors=json.dumps({"data": [[row]]}))
            with self.subTest(value=value), self.assertRaisesRegex(Failure, "no block on both"):
                vm_install.check_install_inhibitor(guest, writing=True)
        guest = self.guest(ListInhibitors=json.dumps({"data": [[original]]}))
        with self.assertRaisesRegex(Failure, "still blocks sleep"):
            vm_install.check_install_inhibitor(guest, writing=False)
        self.assertEqual(json.loads((guest.results / "install-inhibitors.jsonl").read_text())["inhibitors"], [original])

    def test_a_disk_with_the_secrets_of_the_key_is_seen(self):
        """Every computer made from one key would have the same ones."""
        self.fails("with a secret of the USB stick", self.guest(**{"sha256sum": "1  random-seed"}))

    def test_a_file_that_came_along_from_the_stick_is_named(self):
        """The disk would start from it every time."""
        self.fails("put on the USB stick:\n./EFI/BOOT/other.efi", self.guest(**{"-iname '*other*'": "./EFI/BOOT/other.efi"}))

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
        with mock.patch.object(vm_install.os, "lseek", side_effect=[0, vm_install.PART, OSError(errno.ENXIO, "end of data")]):
            self.assertTrue(vm_install.holds(path, b"across"))
            self.assertFalse(vm_install.holds(path, b"nowhere"))

    def test_an_unreadable_disk_cannot_pass_the_search(self):
        """A failed seek before the end of the disk leaves the search incomplete."""
        path = self.folder / "disk"
        path.write_bytes(b"file on disk")
        with mock.patch.object(vm_install.os, "lseek", side_effect=OSError(errno.EIO, "disk read failed")):
            with self.assertRaisesRegex(OSError, "disk read failed"):
                vm_install.holds(path, b"file on disk")


class TestPerson(unittest.TestCase):
    """The answers at the terminal, given to a small installer that asks in the same words."""

    def answer(self, fault, window="stays"):
        """Run both in a terminal of their own. Returns the end and the output."""
        with tempfile.TemporaryDirectory() as folder:
            installer, person = Path(folder, "installer.py"), Path(folder, "person.py")
            installer.write_text(INSTALLER, encoding="utf-8")
            person.write_text(vm_install.PERSON, encoding="utf-8")
            done = subprocess.run([sys.executable, person, vm_install.PASS, window, sys.executable, installer, fault],
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30, check=False)
        return done.returncode, done.stdout.strip(), done.stderr

    def test_the_key_comes_back(self):
        """Only the key is printed."""
        self.assertEqual(self.answer("none")[:2], (0, RECOVERY))

    def test_a_person_can_close_the_window(self):
        """That is while the disk is written, before there is a key."""
        self.assertEqual(self.answer("none", "closes"), (0, "", ""))

    def mend(self, fault, secret="lazy blue river"):
        """Open a small repair shell that behaves like ours, or has one fault."""
        with tempfile.TemporaryDirectory() as folder:
            shell, person = Path(folder, "shell.py"), Path(folder, "person.py")
            shell.write_text(SHELL, encoding="utf-8")
            person.write_text(vm_repair.REPAIR.replace("60)[0]", "2)[0]"), encoding="utf-8")
            done = subprocess.run([sys.executable, person, secret, sys.executable, shell, fault],
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30, check=False)
        return done.returncode, done.stderr

    def test_a_person_mends_a_locked_disk(self):
        """The right secret, a file read, a file left, and a system that stays as it is."""
        self.assertEqual(self.mend("none"), (0, ""))

    def test_each_fault_of_a_repair_is_told(self):
        """No shell, silence, the wrong disk, a system that can be changed, a secret on the screen, and an exit status."""
        self.assertRegex(self.mend("silent")[1], "said nothing for 60 seconds. It should say: to leave it")
        self.assertRegex(self.mend("stops")[1], "ended before: to leave it")
        self.assertRegex(self.mend("elsewhere")[1], "ended before: disk-42 keep")
        self.assertRegex(self.mend("open")[1], "ended before: whole-42")
        self.assertIn("The secret was shown.", self.mend("tells")[1])
        self.assertEqual(self.mend("fails")[0], 3)

    def test_each_fault_of_an_install_is_told(self):
        """An early end, a passphrase on the screen, and an exit status."""
        status, _, said = self.answer("stops")
        self.assertEqual(status, 1)
        self.assertRegex(said, "(?s)No disk is left.*ended before: to go on:")
        self.assertIn("The passphrase was shown.", self.answer("tells")[2])
        self.assertEqual(self.answer("fails")[0], 3)


if __name__ == "__main__":
    unittest.main()
