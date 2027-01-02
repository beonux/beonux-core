"""The Secure Boot trial, on a made-up start partition and a computer that says what a firmware would say."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_start_partition import SYSTEM, Tools
from stand_in_vm import Clock, load

trial = load("vm_secure_boot")
Failure = vm_machine.Failure


class SecureBootTests(unittest.TestCase):
    """One computer whose firmware takes the keys."""

    def setUp(self):
        """The stand-ins, and a folder with a firmware."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.tools = Tools()
        self.enterContext(mock.patch.object(trial, "tool", self.tools.run))
        self.enterContext(mock.patch.object(sys.modules["sign_image"], "tool", self.tools.run))
        self.enterContext(mock.patch.multiple(trial, time=Clock(), PATIENCE=1))
        # test_vm_sign.py looks at this part.
        self.signing = self.enterContext(mock.patch.object(trial, "expect_release_signing"))
        self.enterContext(mock.patch.object(vm_machine, "time", Clock()))
        self.enterContext(mock.patch.multiple(sys.modules["vm_install"], time=Clock(), PATIENCE=1))
        code = self.folder / "firmware.fd"
        code.touch()
        self.enterContext(mock.patch.object(trial, "FIRMWARE", ("/nowhere", str(code))))
        self.guest = Guest(None, self.folder, self.folder)
        self.guest.write_disk()
        self.guest.process = mock.Mock()
        self.guest.answers.insert(0, (trial.re.compile("bootctl status"), "  Secure Boot: enabled (user)"))
        self.guest.power_on = self.power_on
        self.says = "Error loading EFI binary: Access denied"

    def power_on(self):
        """The firmware writes a line for each start."""
        self.guest.starts += 1
        self.guest.process = mock.Mock()
        (self.folder / f"serial-{self.guest.starts}.log").write_text(self.says, encoding="utf-8")

    def test_a_signed_image_starts_and_a_changed_one_does_not(self):
        """Every program is signed, the keys wait for the start menu, and one bit differs at the end."""
        trial.secure_boot(self.guest, None)
        self.assertTrue((self.guest.results / "installed-recovery.log").is_file())
        files = self.tools.files
        self.assertEqual(files["::/EFI/BOOT/BOOTX64.EFI"], b"menu signed")
        self.assertEqual({name: files[f"::/loader/keys/auto/{name}.auth"] for name in ("PK", "KEK", "db")},
                         {"PK": b"PK", "KEK": b"KEK", "db": b"db"})
        self.assertIn(b"secure-boot-enroll force", files["::/loader/loader.conf"])
        signed, changed = b"system signed", files[SYSTEM]
        self.assertEqual([one ^ other for one, other in zip(signed, changed, strict=True) if one != other], [1])
        self.assertEqual(self.guest.guard, trial.GUARD)
        self.assertIn("changed-system", self.guest.shots)
        self.signing.assert_called_once()
        self.assertIn('test "$(systemctl is-enabled systemd-boot-update.service)" != enabled', self.guest.asked)

    def test_a_service_that_replaces_the_signed_start_menu_fails_the_trial(self):
        """The one of systemd brings a start menu that nobody signed, and the next start would be refused."""
        self.guest.broken = {"is-enabled systemd-boot-update": (1, "")}
        with self.assertRaisesRegex(Failure, "systemd-boot-update"):
            trial.secure_boot(self.guest, None)

    def test_a_firmware_that_lets_the_changed_system_start_fails_the_trial(self):
        """Nothing on the serial line says no."""
        self.says = "Linux version 6"
        with self.assertRaisesRegex(Failure, "Nothing says that the changed system was refused"):
            trial.secure_boot(self.guest, None)

    def test_a_start_without_secure_boot_fails_the_trial(self):
        """The firmware did not take the keys."""
        self.guest.answers.insert(0, (trial.re.compile("bootctl status"), "  Secure Boot: disabled (setup)"))
        with self.assertRaisesRegex(Failure, "should be on: .*disabled"):
            trial.secure_boot(self.guest, None)

    def test_a_disk_that_starts_without_protection_fails_the_trial(self):
        """The installer left a start menu there that nobody signed."""
        said = iter(["enabled (user)", "disabled"])
        self.guest.answers.insert(0, (trial.re.compile("bootctl status"), lambda _: next(said)))
        with self.assertRaisesRegex(Failure, "should be on: disabled"):
            trial.secure_boot(self.guest, None)
        self.assertEqual((self.guest.disk.name, self.guest.disks), ("target.raw", []))

    def test_two_systems_or_no_firmware_fail_the_trial(self):
        """The trial says what is missing."""
        self.tools.files["::/EFI/Linux/other.efi"] = b"other"
        with self.assertRaisesRegex(Failure, "One system and its start menu"):
            trial.secure_boot(self.guest, None)
        with mock.patch.object(trial, "FIRMWARE", ("/nowhere",)), self.assertRaisesRegex(Failure, "Install OVMF"):
            (self.folder / "keys").rename(self.folder / "old-keys")
            trial.secure_boot(self.guest, None)

    def test_the_repaired_disk_still_needs_secure_boot(self):
        """A working signed stick and first disk boot cannot hide disabled firmware protection after repair."""
        states = iter(["enabled (user)"] * 3 + ["disabled"])
        self.guest.answers.insert(0, (trial.re.compile("bootctl status"), lambda _: next(states)))
        with self.assertRaisesRegex(Failure, "should be on: disabled"):
            trial.secure_boot(self.guest, None)
        self.assertTrue((self.guest.results / "installed-recovery.log").is_file())
        self.assertEqual((self.guest.disk.name, self.guest.usb), ("target.raw", False))

    def test_a_folder_that_the_image_has_is_not_made_again(self):
        """The image has the one for keys, and mmd fails for a folder that is there."""
        for name in ("PK", "KEK", "db"):
            (self.folder / f"{name}.auth").write_text(name, encoding="utf-8")
        trial.offer_keys(trial.StartPartition("disk"), self.folder)
        self.assertEqual([words[-1] for words in self.tools.asked if words[0] == "mmd"], ["::/loader/keys/auto"])
