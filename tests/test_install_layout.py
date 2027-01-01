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

    def test_the_start_partition_counts_in_the_sectors_of_a_stick(self):
        """macOS opens the start partition only then, and its Wi-Fi files go there."""
        read = configparser.ConfigParser(strict=False, interpolation=None, allow_no_value=True)
        read.read_string((ROOT / "mkosi.conf").read_text(encoding="utf-8"))
        self.assertEqual(read["Build"]["Environment"], '"SYSTEMD_REPART_MKFS_OPTIONS_VFAT=-S 512"')
        self.assertNotIn("SectorSize", read["Output"])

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
        self.assertEqual(copied, ["usr-verity", "usr-verity-sig", "usr"])
        self.assertNotIn("Format", installed[-1])
        # A copy of the start partition of the key does not open on a disk with sectors of 4096 bytes.
        self.assertEqual(installed[0]["Format"], "vfat")

    @unittest.skipUnless(shutil.which("zstd") and "GNU" in subprocess.run(
        ["tar", "--version"], capture_output=True, text=True, check=True).stdout, "needs GNU tar and zstd")
    def test_the_first_files_are_those_outside_of_usr(self):
        """The folders for /usr and /boot stay, empty."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("etc/shadow", "usr/bin/ls", "boot/kernel", "efi/loader", "var/lib/x"):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(name)
            package = root / "var/lib/pacman/local/a-1/desc"
            package.parent.mkdir(parents=True)
            package.write_text("%NAME%\na\n\n%INSTALLDATE%\n1799999999\n\n%SIZE%\n1799999999\n")
            (root / "var/cache/ldconfig").mkdir(parents=True)
            (root / "var/cache/ldconfig/aux-cache").write_text("the numbers of files on the disk that built it")
            (root / FILES).parent.mkdir(parents=True)
            subprocess.run([ROOT / "mkosi.finalize"], env={"BUILDROOT": folder, "PATH": "/usr/bin:/bin", "SOURCE_DATE_EPOCH": "17"}, check=True)
            self.assertEqual((root / FILES).stat().st_mode & 0o777, 0o600)
            plain = subprocess.run(["zstd", "-dc", root / FILES], capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(plain)) as archive:
            names = archive.getnames()
            said = archive.extractfile("./var/lib/pacman/local/a-1/desc").read()
            self.assertEqual({entry.mtime for entry in archive}, {17})
            # The moment at which the build wrote or read a file, which tar keeps as well unless told not to.
            self.assertEqual({key for entry in archive for key in entry.pax_headers if "time" in key}, set())
        # Two builds of one commit are the same, so nothing in it may say when or where it was built.
        self.assertEqual(said, b"%NAME%\na\n\n%INSTALLDATE%\n17\n\n%SIZE%\n1799999999\n")
        self.assertEqual(names, [".", "./boot", "./etc", "./etc/shadow", "./usr", "./var", "./var/cache", "./var/cache/ldconfig",
                                 "./var/lib", "./var/lib/pacman", "./var/lib/pacman/local", "./var/lib/pacman/local/a-1",
                                 "./var/lib/pacman/local/a-1/desc", "./var/lib/x"])


if __name__ == "__main__":
    unittest.main()
