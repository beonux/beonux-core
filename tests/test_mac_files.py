"""The Wi-Fi files of a Mac: from macOS to the key, and from the key into Beonux."""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
COPY = HERE / "scripts/mac-wifi.sh"
TAKE = HERE / "mkosi.extra/usr/libexec/beonux-mac-files"
# Stands in for both programs of macOS: a folder is a stick, and a file beside it says what macOS does with it.
DISKUTIL = """#!/bin/bash
here=$(dirname "$0")/..
name=${*: -1}; name=${name%s1}
case "$1" in
  list) for stick in "$here"/disk*[0-9]; do echo "/dev/$(basename "$stick") (external, physical):"; done ;;
  mount)
    if [ -e "$here/$name.invalid" ]; then
      echo "Volume on ${name}s1 failed to mount"
      echo "Invalid file system" >&2
      exit 1
    fi
    [ ! -e "$here/$name.refused" ] && touch "$here/$name.open" ;;
  info) [ ! -e "$here/$name.open" ] || echo "   Mount Point:              $here/$name" ;;
  unmount) [ ! -e "$here/$name.busy" ] && rm "$here/$name.open" ;;
esac
"""
SETTINGS = "# a word\n\n  boardtype = 0x7bf\nmacaddr=00:90:4c\nregs =a = b\n"

EXCHANGE = """#!/usr/bin/env python3
import ctypes, os, sys
libc = ctypes.CDLL(None, use_errno=True)
left, right = map(os.fsencode, sys.argv[1:])
if sys.platform == "darwin":
    result = libc.renamex_np(left, right, 2)
else:
    result = libc.renameat2(-100, left, -100, right, 2)
if result:
    raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))
"""


def asked(chip, board, module, vendor, version, antenna):
    """Give the names that Linux tries, in its order (brcmf_pcie_prepare_fw_request)."""
    names = [f"{board}-{module}-{vendor}-{version}-{antenna}", f"{board}-{module}-{vendor}-{version}",
             f"{board}-{module}-{vendor}", f"{board}-{module}", f"{board}-{antenna}", board]
    return [f"brcmfmac{chip}-pcie.apple,{name}" for name in names]


class MacFilesTests(unittest.TestCase):
    """Both scripts, with a macOS and a key that are only folders."""

    def setUp(self):
        """Make a small macOS: one Mac's chip, one that is not for Intel, and Bluetooth."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.mac, self.key = self.home / "firmware", self.home / "key"
        chip = self.mac / "wifi/C-4355__s-C1"
        for path in (chip, self.mac / "wifi/C-4387__s-C2", self.mac / "bluetooth"):
            path.mkdir(parents=True)
        (self.mac / "wifi/C-4387__s-C2/kyushu.trx").write_text("Apple processor")
        for name, text in {"hawaii.trx": "code", "hawaii.clmb": "land", "hawaii.txcb": "power", "hawaii.sig": "s",
                           "hawaii-X2.trx": "other code", "hawaii_gen1.trx": "?", "readme.pdf": "?",
                           "P-hawaii-X3_M-YSBC_V-m__m-2.3.txt": SETTINGS, "P-odd.txt": "?"}.items():
            (chip / name).write_text(text)
        (chip / "hawaii-X3.trx").symlink_to("hawaii.trx")
        (chip / "hawaii-X0.trx").symlink_to("hawaii-X2.trx")
        for name in ("97.93.153_PCIE_Formosa_MFG_GEN_20230208_DEV.signed.bin", "_PCIE_Formosa_MFG_GEN__DEVK_R_.ptb",
                     "97.93.153_PCIE_Formosa_MFG_GEN_20230208_PROD.signed.bin", "_PCIE_Formosa_MFG_GEN__PRODK_R_.ptb"):
            (self.mac / "bluetooth" / f"BCM4377B3_{name}").write_text(name)

    def copy(self, shell="bash"):
        """Run the half for macOS and give what it wrote."""
        to = self.key / "beonux/mac-files"
        done = subprocess.run([shell, COPY, to], env={**os.environ, "BEONUX_MAC_FIRMWARE": str(self.mac)},
                              capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        return {path.name: path.read_text() for path in to.iterdir()}

    def sticks(self, **sticks):
        """Plug in sticks, each with what macOS does with it, and run the half for macOS as a person does."""
        programs = self.home / "programs"
        programs.mkdir(exist_ok=True)
        for name, text in (("diskutil", DISKUTIL), ("sudo", '#!/bin/bash\nexec "$@"\n')):
            (programs / name).write_text(text)
            (programs / name).chmod(0o755)
        for name, (kind, state) in sticks.items():
            (self.home / name / "EFI/Linux").mkdir(parents=True, exist_ok=True)
            if kind == "beonux":
                (self.home / name / "EFI/Linux/beonux_0.0.1.efi").touch()
            if state:
                (self.home / f"{name}.{state}").touch()
        return subprocess.run(["/bin/bash", COPY], capture_output=True, text=True, check=False, env={
            **os.environ, "BEONUX_MAC_FIRMWARE": str(self.mac), "PATH": f"{programs}:{os.environ['PATH']}"})

    def on(self, name):
        """The files that lie on this stick for Beonux, and whether it is still open."""
        folder = self.home / name / "beonux"
        found = sorted(str(path.relative_to(folder)) for path in folder.rglob("*.*")) if folder.exists() else []
        return len(found), (self.home / f"{name}.open").exists()

    def test_the_stick_gets_all_files_and_is_closed(self):
        """A second run puts the same files there. Half a copy of before is gone."""
        half = self.home / "disk4/beonux/mac-files.new/brcmfmac-old.bin"
        half.parent.mkdir(parents=True)
        half.touch()
        for _ in range(2):
            done = self.sticks(disk4=("beonux", ""), disk5=("other", ""))
            self.assertIn("9 files are on the stick.\nTake the stick out.", done.stdout, done.stderr)
            self.assertEqual((self.on("disk4"), self.on("disk5")), ((9, False), (0, False)))

    def test_half_a_copy_is_never_taken(self):
        """Beonux takes the files once, so it looks only for the name that all of them together get."""
        self.copy()
        (self.key / "beonux/mac-files").rename(self.key / "beonux/mac-files.new")
        self.assertIsNone(self.take())

    def test_a_failed_replacement_keeps_the_previous_files(self):
        """A write error after staging a replacement leaves the old complete set usable."""
        self.assertEqual(self.sticks(disk4=("beonux", "")).returncode, 0)
        files = self.home / "disk4/beonux/mac-files"
        expected = {p.name: p.read_bytes() for p in files.iterdir()}
        (self.mac / "wifi/C-4355__s-C1/hawaii.trx").write_text("replacement")
        move = self.home / "programs/mv"
        move.write_text('#!/bin/bash\ncase "$1" in *.new) exit 1;; esac\nexec /bin/mv "$@"\n')
        move.chmod(0o755)
        self.assertNotEqual(self.sticks(disk4=("beonux", "")).returncode, 0)
        self.assertEqual({p.name: p.read_bytes() for p in files.iterdir()}, expected)
        move.unlink()
        self.assertEqual(self.sticks(disk4=("beonux", "")).returncode, 0)
        self.assertEqual((files / "brcmfmac4355c1-pcie.apple,hawaii.bin").read_text(), "replacement")

    def test_an_interrupted_refresh_uses_the_last_complete_set(self):
        """A stick unplugged between renames has one complete set beside the new staging folder."""
        expected = set(self.copy())
        files = self.key / "beonux/mac-files"
        files.rename(files.with_suffix(".previous"))
        files.with_suffix(".new").mkdir()
        (files.with_suffix(".new") / "brcmfmac4355c1-pcie.apple,partial.bin").write_text("new")
        self.assertEqual(self.take(), expected)

    def test_a_stick_that_was_open_before_stays_open(self):
        """Somebody may be using it."""
        self.sticks(disk4=("beonux", ""), disk5=("other", "open"))
        self.assertEqual(self.on("disk5"), (0, True))

    def test_two_beonux_sticks_get_nothing(self):
        """Nobody could tell which one has the files."""
        done = self.sticks(disk4=("beonux", ""), disk5=("beonux", ""))
        self.assertIn("two Beonux sticks", done.stderr)
        self.assertEqual((done.returncode, self.on("disk4"), self.on("disk5")), (1, (0, False), (0, False)))

    def test_no_stick_and_a_closed_stick_are_told_apart(self):
        """In the second case the person can do something about it."""
        self.assertIn("no Beonux stick is plugged in", self.sticks(disk5=("other", "")).stderr)
        self.assertIn("did not let this script read", self.sticks(disk4=("beonux", "refused")).stderr)

    def test_a_partition_that_will_not_mount_keeps_the_words_of_macos(self):
        """diskutil can print the reason on either output."""
        done = self.sticks(disk4=("beonux", "invalid"))
        self.assertEqual(done.returncode, 1)
        self.assertIn("Volume on disk4s1 failed to mount", done.stderr)
        self.assertIn("Invalid file system", done.stderr)
        self.assertNotIn("choose Allow", done.stderr)
        other = self.sticks(disk4=("other", "invalid"), disk5=("beonux", ""))
        self.assertEqual(other.returncode, 0, other.stderr)
        self.assertNotIn("failed to mount", other.stderr)

    def test_a_stick_that_cannot_be_closed_has_its_files(self):
        """The person ejects it in Finder."""
        done = self.sticks(disk4=("beonux", "busy"))
        self.assertEqual((done.returncode, self.on("disk4")), (0, (9, True)))
        self.assertIn("Eject the stick in Finder", done.stdout)

    def test_a_macos_without_the_main_wifi_file_says_so(self):
        """The other files do nothing without it."""
        for path in (self.mac / "wifi/C-4355__s-C1").glob("*.trx"):
            path.unlink()
        done = self.sticks(disk4=("beonux", ""))
        self.assertIn("lacks the main file for the Wi-Fi", done.stderr)
        self.assertEqual((done.returncode, self.on("disk4")), (1, (0, False)))

    def run_import(self, vendor, *options):
        """Run the Linux importer against the fixture root and start partition."""
        root = self.home / "root"
        (root / "sys/class/dmi/id").mkdir(parents=True, exist_ok=True)
        (root / "sys/class/dmi/id/sys_vendor").write_text(vendor + "\n")
        programs = self.home / "import-programs"
        programs.mkdir(exist_ok=True)
        return subprocess.run(["bash", TAKE, *options],
                              env={**os.environ, "BEONUX_ROOT": str(root), "BEONUX_START": str(self.key),
                                   "PATH": f"{programs}:{os.environ['PATH']}"},
                              capture_output=True, text=True, check=False)

    def take(self, vendor="Apple Inc."):
        """Return the set installed by an ordinary boot, if any."""
        done = self.run_import(vendor)
        self.assertEqual(done.returncode, 0, done.stderr)
        folder = self.home / "root/var/lib/beonux/firmware/brcm"
        return {path.name for path in folder.iterdir()} if folder.exists() else None

    def test_a_refresh_keeps_working_firmware_if_the_replacement_is_incomplete(self):
        """Both an incomplete stick and a failed exchange leave the original bytes available."""
        self.copy()
        self.take()
        name = "brcmfmac4355c1-pcie.apple,hawaii.bin"
        source = self.key / "beonux/mac-files" / name
        local = self.home / "root/var/lib/beonux/firmware/brcm" / name
        previous = local.read_bytes()
        source.unlink()
        refused = self.run_import("Apple Inc.", "--refresh")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn(name, refused.stderr)
        self.assertEqual(local.read_bytes(), previous)
        source.write_bytes(b"new firmware")
        exchange = self.home / "import-programs/exch"
        exchange.write_text("#!/bin/sh\nexit 1\n")
        exchange.chmod(0o755)
        self.assertNotEqual(self.run_import("Apple Inc.", "--refresh").returncode, 0)
        self.assertEqual(local.read_bytes(), previous)
        exchange.unlink()
        if not shutil.which("exch"):
            # The image ships util-linux exch. Use the host filesystem's atomic exchange in this fixture.
            exchange.write_text(EXCHANGE)
            exchange.chmod(0o755)
        done = self.run_import("Apple Inc.", "--refresh")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(local.read_bytes(), b"new firmware")
        self.assertEqual(list(local.parents[2].glob("firmware.new.*")), [])

    def test_a_refresh_requires_an_intel_mac_and_a_main_firmware_file(self):
        """Explicit refresh gives a failure the person can act on; an ordinary boot can continue."""
        self.assertIn("Usage:", self.run_import("Apple Inc.", "--unknown").stderr)
        self.assertIn("Intel Mac", self.run_import("Dell Inc.", "--refresh").stderr)
        self.assertIn("no Mac firmware", self.run_import("Apple Inc.", "--refresh").stderr)
        folder = self.key / "beonux/mac-files"
        folder.mkdir(parents=True)
        (folder / "brcmfmac4355c1-pcie.apple,hawaii.bin").touch()
        self.assertIn("no main Wi-Fi", self.run_import("Apple Inc.", "--refresh").stderr)
        self.assertIsNone(self.take())

    def test_linux_finds_each_file_under_a_name_it_asks_for(self):
        """The first name that is there must hold the right file."""
        files = self.copy()

        def found(kind, antenna):
            """Give the first of the files that Linux asks for."""
            names = asked("4355c1", "hawaii", "YSBC", "m", "2.3", antenna)
            return next((files[f"{name}.{kind}"] for name in names if f"{name}.{kind}" in files), None)

        self.assertEqual([found(kind, "X3") for kind in ("bin", "clm_blob", "txcap_blob", "sig")],
                         ["code", "land", "power", "s"])
        self.assertEqual([found("bin", "X2"), found("bin", "X0")], ["other code", "other code"])
        self.assertEqual(found("txt", "X3"), "# a word\nboardtype= 0x7bf\nmacaddr=00:90:4c\nregs=a = b\n")

    def test_bluetooth_is_the_one_for_people(self):
        """Apple has a second set for its own developers."""
        files = self.copy()
        self.assertIn("PROD.", files["brcmbt4377b3-apple,formosa.bin"])
        self.assertIn("PRODK", files["brcmbt4377b3-apple,formosa.ptb"])

    def test_nothing_else_is_copied(self):
        """No file of a Mac with an Apple processor, and nothing unknown."""
        self.assertEqual(len(self.copy()), 9)

    @unittest.skipUnless(Path("/bin/bash").exists(), "macOS has bash 3.2 there")
    def test_the_bash_of_macos_is_enough(self):
        """On a Mac this is version 3.2."""
        self.assertEqual(len(self.copy("/bin/bash")), 9)

    def test_a_mac_without_the_files_says_so(self):
        """Nothing is written then."""
        for path in ("wifi/C-4355__s-C1", "bluetooth"):
            (self.mac / path).rename(self.home / path.split("/")[-1])
        done = subprocess.run(["bash", COPY, self.key], env={**os.environ, "BEONUX_MAC_FIRMWARE": str(self.mac)},
                              capture_output=True, text=True, check=False)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("no files for a Mac with a T2 chip", done.stderr)
        self.assertFalse(self.key.exists())

    def test_beonux_takes_all_of_them_once(self):
        """A key that changes later is not read again."""
        names = set(self.copy())
        self.assertEqual(self.take(), names)
        (self.key / "beonux/mac-files/brcmfmac4355c1-pcie.apple,new.bin").write_text("later")
        self.assertEqual(self.take(), names)

    def test_beonux_takes_nothing_strange(self):
        """The start partition is not signed, so anybody may have written to it."""
        folder = self.key / "beonux/mac-files"
        folder.mkdir(parents=True)
        good = "brcmfmac4355c1-pcie.apple,hawaii.bin"
        for name in (good, "._" + good, "iwlwifi-1.ucode", "brcmfmac4355c1-pcie.bin", good + ".sh"):
            (folder / name).write_text("x")
        (folder / "brcmfmac4355c1-pcie.apple,large.bin").write_bytes(b"x" * (4 * 1024 * 1024 + 1))
        (folder / "brcmfmac4355c1-pcie.apple,link.bin").symlink_to("/etc/hosts")
        (folder / "brcmfmac4355c1-pcie.apple,folder.bin").mkdir()
        self.assertEqual(self.take(), {good})

    def test_other_computers_and_empty_keys_take_nothing(self):
        """Nothing fails there either: a failed service would undo an update."""
        self.assertIsNone(self.take())
        (self.key / "beonux/mac-files").mkdir(parents=True)
        self.assertIsNone(self.take())
        self.copy()
        self.assertIsNone(self.take("Dell Inc."))

    def test_the_kernel_looks_where_the_files_are(self):
        """The folder is named in the words that the kernel starts with."""
        folder = re.search(r'^to="\$root(.*)"$', TAKE.read_text(), re.MULTILINE)[1]
        self.assertIn(f"    firmware_class.path={folder}\n", (HERE / "mkosi.conf").read_text())
        unit = (HERE / "mkosi.extra/usr/lib/systemd/system/beonux-mac-files.service").read_text()
        self.assertIn(f"ConditionPathExists=!{folder}\n", unit)


if __name__ == "__main__":
    unittest.main()
