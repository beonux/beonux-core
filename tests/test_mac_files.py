"""The Wi-Fi files of a Mac: from macOS to the key, and from the key into Beonux."""

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
COPY = HERE / "scripts/mac-wifi.sh"
TAKE = HERE / "mkosi.extra/usr/libexec/beonux-mac-files"
SETTINGS = "# a word\n\n  boardtype = 0x7bf\nmacaddr=00:90:4c\nregs =a = b\n"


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

    def take(self, vendor="Apple Inc."):
        """Run the half for Beonux and give what is in its folder, or nothing."""
        root = self.home / "root"
        (root / "sys/class/dmi/id").mkdir(parents=True, exist_ok=True)
        (root / "sys/class/dmi/id/sys_vendor").write_text(vendor + "\n")
        done = subprocess.run(["bash", TAKE], env={**os.environ, "BEONUX_ROOT": str(root), "BEONUX_START": str(self.key)},
                              capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        folder = root / "var/lib/beonux/firmware/brcm"
        return {path.name for path in folder.iterdir()} if folder.exists() else None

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
