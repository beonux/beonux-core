"""The Secure Boot trial, on a made-up start partition and a computer that says what a firmware would say."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import Clock, load

trial = load("vm_secure_boot")
Failure = vm_machine.Failure
SYSTEM = "::/EFI/Linux/beonux_0.0.1.efi"


class Tools:
    """What sfdisk, mtools, openssl and sbsigntool do, with the start partition as a dictionary."""

    def __init__(self):
        """A start menu in both of its places, and one system."""
        self.files = {"::/EFI/BOOT/BOOTX64.EFI": b"menu", "::/EFI/systemd/systemd-bootx64.efi": b"menu", SYSTEM: b"system"}
        self.asked = []

    def run(self, *command):
        """One program."""
        words = [str(word) for word in command]
        self.asked.append(words)
        return getattr(self, words[0])(words) or ""

    def sfdisk(self, _):
        """Two partitions, the second with the start menu."""
        return json.dumps({"partitiontable": {"partitions": [{"type": "0FC6", "start": 8}, {"type": trial.ESP.upper(), "start": 2048}]}})

    def mdir(self, _):
        """The names of all files, and two folders that every image has."""
        return "\n".join(["::/EFI/Linux/", "::/loader/keys/", *self.files])

    def mcopy(self, words):
        """A file out of the partition, or into it."""
        source, target = words[-2:]
        if source.startswith("::"):
            Path(target).write_bytes(self.files[source])
        else:
            self.files[target] = Path(source).read_bytes()

    def sbsign(self, words):
        """A signature at the end of the program."""
        Path(words[-2]).write_bytes(Path(words[-1]).read_bytes() + b" signed")

    def sbvarsign(self, words):
        """The variable with this name."""
        Path(words[words.index("--output") + 1]).write_text(words[-2], encoding="utf-8")

    def openssl(self, _):
        """Nothing to look at later."""

    mmd = sbsiglist = openssl


class SecureBootTests(unittest.TestCase):
    """One computer whose firmware takes the keys."""

    def setUp(self):
        """The stand-ins, and a folder with a firmware."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.tools = Tools()
        self.enterContext(mock.patch.object(trial, "tool", self.tools.run))
        self.enterContext(mock.patch.multiple(trial, time=Clock(), PATIENCE=1))
        self.enterContext(mock.patch.object(vm_machine, "time", Clock()))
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
        files = self.tools.files
        self.assertEqual(files["::/EFI/BOOT/BOOTX64.EFI"], b"menu signed")
        self.assertEqual({name: files[f"::/loader/keys/auto/{name}.auth"] for name in ("PK", "KEK", "db")},
                         {"PK": b"PK", "KEK": b"KEK", "db": b"db"})
        self.assertIn(b"secure-boot-enroll force", files["::/loader/loader.conf"])
        signed, changed = b"system signed", files[SYSTEM]
        self.assertEqual([one ^ other for one, other in zip(signed, changed, strict=True) if one != other], [1])
        self.assertEqual(self.guest.guard, trial.GUARD)
        self.assertIn("changed-system", self.guest.shots)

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

    def test_two_systems_or_no_firmware_fail_the_trial(self):
        """The trial says what is missing."""
        self.tools.files["::/EFI/Linux/other.efi"] = b"other"
        with self.assertRaisesRegex(Failure, "One system and its start menu"):
            trial.secure_boot(self.guest, None)
        with mock.patch.object(trial, "FIRMWARE", ("/nowhere",)), self.assertRaisesRegex(Failure, "Install OVMF"):
            (self.folder / "keys").rename(self.folder / "old-keys")
            trial.secure_boot(self.guest, None)

    def test_a_folder_that_the_image_has_is_not_made_again(self):
        """The image has the one for keys, and mmd fails for a folder that is there."""
        for name in ("PK", "KEK", "db"):
            (self.folder / f"{name}.auth").write_text(name, encoding="utf-8")
        trial.offer_keys(trial.StartPartition("disk"), self.folder)
        self.assertEqual([words[-1] for words in self.tools.asked if words[0] == "mmd"], ["::/loader/keys/auto"])


class ToolTests(unittest.TestCase):
    """The programs of the computer that runs the trial."""

    def test_a_tool_that_fails_ends_the_trial(self):
        """Its words come back when it works."""
        self.assertEqual(trial.tool("echo", Path("a")), "a\n")
        with self.assertRaises(subprocess.CalledProcessError):
            trial.tool("false")
