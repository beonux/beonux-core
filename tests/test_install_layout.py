#!/usr/bin/env python3
"""The disk that beonux-install makes is divided like the image that mkosi builds."""
import configparser
import io
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = "usr/share/beonux/install/files.tar.zst"


def partitions(folder):
    """What each file says of its partition, in the order that systemd-repart takes them."""
    found = []
    for path in sorted((ROOT / folder).glob("*.conf")):
        read = configparser.ConfigParser(strict=False, interpolation=None)
        read.optionxform = str
        read.read_string(path.read_text(encoding="utf-8"))
        found.append(dict(read["Partition"]))
    return found


class TestLayout(unittest.TestCase):
    """Updates find their place by the type, the size and the name of a partition."""

    def test_both_have_the_same_partitions(self):
        """Only where the content comes from is different, and how large the last one is."""
        built, installed = partitions("mkosi.repart"), partitions("mkosi.extra/usr/share/beonux/install")
        self.assertEqual(len(built), 8)
        # systemd-repart knows the size of a signature that it makes, not of one that it copies.
        built[2]["SizeMaxBytes"] = "16K"
        same = ("Type", "Label", "SizeMaxBytes", "ReadOnly")
        for ours, theirs in zip(installed, built, strict=True):
            self.assertEqual({key: ours.get(key) for key in same}, {key: theirs.get(key) for key in same})
        copied = [part["Type"] for part in installed if part.get("CopyBlocks") == "auto"]
        self.assertEqual(copied, ["esp", "usr-verity", "usr-verity-sig", "usr"])
        self.assertNotIn("Format", installed[-1])

    @unittest.skipUnless(shutil.which("zstd") and "GNU" in subprocess.run(
        ["tar", "--version"], capture_output=True, text=True, check=True).stdout, "needs GNU tar and zstd")
    def test_the_first_files_are_those_outside_of_usr(self):
        """The folders for /usr and /boot stay, empty."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("etc/shadow", "usr/bin/ls", "boot/kernel", "efi/loader", "var/lib/x"):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(name)
            (root / FILES).parent.mkdir(parents=True)
            subprocess.run([ROOT / "mkosi.finalize"], env={"BUILDROOT": folder, "PATH": "/usr/bin:/bin"}, check=True)
            self.assertEqual((root / FILES).stat().st_mode & 0o777, 0o600)
            plain = subprocess.run(["zstd", "-dc", root / FILES], capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(plain)) as archive:
            names = archive.getnames()
        self.assertEqual(names, [".", "./boot", "./etc", "./etc/shadow", "./usr", "./var", "./var/lib", "./var/lib/x"])


if __name__ == "__main__":
    unittest.main()
