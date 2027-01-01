"""The trial of sign_image.py on a small disk, with stand-ins for the programs that change it."""

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_start_partition import Tools
from stand_in_vm import load

trial = load("vm_sign")
MENU = b"menu"


class Disks(Tools):
    """The same programs, for several disks that are packed and unpacked: what a disk holds goes with its file."""

    def __init__(self):
        """No disk yet."""
        super().__init__()
        self.disks, self.packed = {}, {}

    def run(self, *command):
        """One program, on the disk that it names."""
        words = [str(word) for word in command]
        if "-i" in words:
            self.files = self.disks.setdefault(words[words.index("-i") + 1].split("@@")[0], {})
        return super().run(*command)

    def xz(self, words):
        """A packed disk is a few bytes that say what is on it."""
        source = words[-1]
        if "-d" in words:
            disk = Path(source).with_suffix("")
            self.disks[str(disk)] = dict(self.packed[Path(source).read_bytes()])
            disk.touch()
            Path(source).unlink()
        else:
            data = repr(sorted(self.disks[source].items())).encode()
            self.packed[data] = dict(self.disks[source])
            Path(f"{source}.xz").write_bytes(data)

    def mformat(self, _):
        """An empty partition."""
        self.files.clear()


class SigningTrialTests(unittest.TestCase):
    """One folder, and a start partition to take the start menu from."""

    def setUp(self):
        """The stand-ins."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.tools = Disks()
        self.tools.disks["image"] = {trial.PROGRAMS[0]: MENU}
        for module in (trial, sys.modules["sign_image"]):
            self.enterContext(mock.patch.object(module, "tool", self.tools.run))
        self.enterContext(mock.patch.object(subprocess, "run"))

    def try_it(self):
        """The whole trial, and what it says."""
        with contextlib.redirect_stdout(io.StringIO()) as said:
            trial.expect_release_signing(trial.StartPartition("image"), self.folder, "my.key", "my.crt")
        return said.getvalue()

    def test_a_release_is_signed_and_a_strange_program_is_refused(self):
        """Every program carries the signature, and the certificate lies beside the image."""
        self.assertIn("Refused to sign: Nobody expects a program here", self.try_it())
        self.assertEqual((self.folder / "release/small_0.0.1.efi").read_bytes(), b"menu signed")

    def test_a_trial_that_refuses_nothing_fails(self):
        """The signing let a strange program pass."""
        with mock.patch.object(sys.modules["sign_image"], "PLACES", ("::/",)), \
                self.assertRaisesRegex(trial.Failure, "strange place was not refused"):
            self.try_it()

    def test_a_signing_that_leaves_something_out_fails_the_trial(self):
        """A wrong list, a lost program, one without a signature, and another certificate."""
        def spoil(change):
            """The signing, and then a change to what it left."""
            real = trial.sign

            def signs(folder, key, cert):
                """Sign, then change."""
                real(folder, key, cert)
                change(folder)
            return mock.patch.object(trial, "sign", signs)

        def lose(folder, name=trial.PROGRAMS[1], data=None):
            """Another disk inside the packed file."""
            files = self.tools.packed[(folder / "small_0.0.1.raw.xz").read_bytes()]
            files.pop(name) if data is None else files.update({name: data})

        for number, (words, change) in enumerate((
            ("another checksum for", lambda folder: (folder / "small_0.0.1.efi").write_bytes(b"other")),
            ("has other programs", lose),
            ("another certificate", lambda folder: lose(folder, "::/beonux-key/beonux.cer", b"other")),
        )):
            with self.subTest(words=words), spoil(change), self.assertRaisesRegex(trial.Failure, words):
                self.folder = self.folder / str(number)
                self.folder.mkdir()
                self.try_it()
        with spoil(lambda folder: lose(folder, trial.PROGRAMS[2], b"menu")), self.assertRaises(subprocess.CalledProcessError):
            self.folder = self.folder / "last"
            self.folder.mkdir()
            self.try_it()


if __name__ == "__main__":
    unittest.main()
