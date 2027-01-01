"""A stand-in for a start partition and the programs that change it, for the tests of sign_image.py and vm_secure_boot.py."""

import json
import subprocess
from pathlib import Path

from stand_in_vm import load

sign_image = load("sign_image")
SYSTEM = "::/EFI/Linux/beonux_0.0.1.efi"


class Tools:
    """What sfdisk, mtools, openssl and sbsigntool do, with the start partition as a dictionary."""

    def __init__(self):
        """A start menu in both of its places, and one system."""
        self.files = {"::/EFI/BOOT/BOOTX64.EFI": b"menu", "::/EFI/systemd/systemd-bootx64.efi": b"menu", SYSTEM: b"system"}
        self.asked = []
        self.room = " Directory for ::/\n        3 files               1 234 bytes\n                          5 678 bytes free\n"

    def run(self, *command):
        """One program."""
        words = [str(word) for word in command]
        self.asked.append(words)
        return getattr(self, words[0])(words) or ""

    def sfdisk(self, _):
        """Two partitions, the second with the start menu."""
        return json.dumps({"partitiontable": {"partitions": [{"type": "0FC6", "start": 8}, {"type": sign_image.ESP.upper(), "start": 2048}]}})

    def mdir(self, words):
        """The names of all files, and two folders that every image has. Without -b, how much room is left."""
        if "-b" not in words:
            return self.room
        return "\n".join(["::/EFI/Linux/", "::/loader/keys/", *self.files])

    def mcopy(self, words):
        """A file out of the partition, or into it."""
        source, target = words[-2:]
        if source.startswith("::"):
            Path(target).write_bytes(self.files[source])
        else:
            self.files[target] = Path(source).read_bytes()

    def mdel(self, words):
        """One file less."""
        del self.files[words[-1]]

    def sbsign(self, words):
        """A signature at the end of the program."""
        Path(words[-2]).write_bytes(Path(words[-1]).read_bytes() + b" signed")

    def sbverify(self, words):
        """Whether this program was signed."""
        if not Path(words[-1]).read_bytes().endswith(b" signed"):
            raise subprocess.CalledProcessError(1, words, stderr="No signature")

    def sbvarsign(self, words):
        """The variable with this name."""
        Path(words[words.index("--output") + 1]).write_text(words[-2], encoding="utf-8")

    def openssl(self, words):
        """The certificate as the firmware reads it. Keys are nothing to look at later."""
        if words[1] == "x509":
            Path(words[-1]).write_text("certificate", encoding="utf-8")

    def mmd(self, _):
        """A folder."""

    sbsiglist = mmd
