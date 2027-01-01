#!/usr/bin/env python3
"""Sign an image that was built and tested, so that it starts with Secure Boot on. The owner runs this on Linux.

usage: sign_image.py FOLDER KEY CERTIFICATE

FOLDER holds the files of one release, as release.yml made them, with their SHA256SUMS. Every
program on the start partition is signed, and nothing else in the image changes: /usr and its hash are the ones that the
tests saw. The certificate goes on the start partition too, because a person picks it there in the menu of the firmware.
The list then names the new files. sign-list.sh signs that list.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ESP = "c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
CERTIFICATE = "beonux.cer"
# Where a program may lie. One in another place would be new to us, and nobody would have looked at it.
PLACES = ("::/efi/boot/", "::/efi/systemd/", "::/efi/linux/")
# Alone in a folder: in a list of files the one above it was chosen by mistake, and the firmware says nothing.
FOLDER = "beonux-key"
LEVEL = 6  # as in release.yml


class Refused(Exception):
    """Why this image is not signed."""


def tool(*command):
    """Run one program of this computer, and return what it says."""
    return subprocess.run([str(word) for word in command], check=True, capture_output=True, text=True).stdout


class StartPartition:
    """The partition with the programs that start the system, in the file of a disk."""

    def __init__(self, disk):
        table = json.loads(tool("sfdisk", "--json", disk))["partitiontable"]
        start = next(part["start"] for part in table["partitions"] if part["type"].lower() == ESP)
        self.place = f"{disk}@@{start * table.get('sectorsize', 512)}"

    def programs(self):
        """Every EFI program: the start menu, twice, and the system."""
        said = tool("mdir", "-/", "-b", "-i", self.place, "::/")
        return [line.strip() for line in said.splitlines() if line.strip().lower().endswith(".efi")]

    def make_folder(self, above, name):
        """Make a folder, unless the image has it: mmd counts one that is there as a failure, whatever it was told."""
        if f"{above}/{name}/" not in tool("mdir", "-b", "-i", self.place, f"{above}/").split("\n"):
            tool("mmd", "-i", self.place, f"{above}/{name}")

    def take(self, name, to):
        """Copy a file out of it."""
        tool("mcopy", "-o", "-n", "-i", self.place, name, to)

    def put(self, file, name):
        """Copy a file into it, over the one that is there."""
        tool("mcopy", "-o", "-D", "o", "-i", self.place, file, name)

    def clear_free_space(self, folder):
        """Write zeros where no file is. The unsigned programs still lie there, and would make the download 173 MB larger."""
        free = re.search(r"([\d ]+) bytes free", tool("mdir", "-i", self.place, "::/"))
        if not free:
            raise Refused("The start partition does not say how much room it has")
        zeros = folder / "zeros"
        zeros.touch()
        os.truncate(zeros, int(free[1].replace(" ", "")))
        self.put(zeros, "::/zeros")
        tool("mdel", "-i", self.place, "::/zeros")


def sign_all(partition, folder, key, cert):
    """Sign every program that the firmware or the start menu loads, and return the name of the system's own.

    The system stays in the folder as it was, plain.efi, and as it is now, signed.efi.
    """
    names = partition.programs()
    systems = [name for name in names if "/EFI/Linux/" in name]
    if len(systems) != 1 or len(names) < 2:
        raise Refused(f"One system and its start menu should be there: {names}")
    if strange := [name for name in names if not name.lower().startswith(PLACES)]:
        raise Refused(f"Nobody expects a program here: {strange}")
    for name in sorted(names, key=lambda name: name in systems):
        partition.take(name, folder / "plain.efi")
        tool("sbsign", "--key", key, "--cert", cert, "--output", folder / "signed.efi", folder / "plain.efi")
        tool("sbverify", "--cert", cert, folder / "signed.efi")
        partition.put(folder / "signed.efi", name)
    tool("openssl", "x509", "-in", cert, "-outform", "DER", "-out", folder / CERTIFICATE)
    partition.make_folder("::", FOLDER)
    partition.put(folder / CERTIFICATE, f"::/{FOLDER}/{CERTIFICATE}")
    return systems[0]


def digest(path):
    """The SHA-256 of a file."""
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def one(names, end):
    """The only name with this ending that is no single partition."""
    found = [name for name in names if name.endswith(end) and ".usr" not in name]
    if len(found) != 1:
        raise Refused(f"Expected one file *{end} in the list, found {len(found)}")
    return found[0]


def to_sign(folder, listed):
    """The image, its second name as a disc, and its start file: the ones in the list, with no other image beside them."""
    image, disc, system = one(listed, ".raw.xz"), one(listed, ".iso.xz"), one(listed, ".efi")
    if listed[disc] != listed[image]:
        raise Refused(f"{disc} holds something else than {image}")
    if others := [name for name in listed if ".raw" in name and ".usr" not in name and name != image]:
        raise Refused(f"Another whole image would stay unsigned: {others}")
    for name in (image, disc, system):
        if digest(folder / name) != listed[name]:
            raise Refused(f"{name} is not the file in the list")
    return image, disc, system


def sign(folder, key, cert):
    """Replace the image under both names, its start file and the list in this folder, once all of them are ready."""
    lines = (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    listed = {name: number for number, name in (line.split("  ", 1) for line in lines)}
    image, disc, system = to_sign(folder, listed)
    with tempfile.TemporaryDirectory(dir=folder, prefix=".signing-") as made:
        work = Path(made)
        disk = work / "disk.raw"
        # xz takes the packed file away when it is done. This name is a second one, so the release keeps its own.
        os.link(folder / image, work / "disk.raw.xz")
        tool("xz", "-q", "-d", "-f", "-T0", work / "disk.raw.xz")
        partition = StartPartition(disk)
        sign_all(partition, work, key, cert)
        partition.clear_free_space(work)
        if digest(work / "plain.efi") != listed[system]:
            raise Refused(f"The system in the image is not {system}")
        tool("xz", "-q", "-T0", f"-{LEVEL}", disk)
        (work / "disk.raw.xz").replace(work / image)
        os.link(work / image, work / disc)
        (work / "signed.efi").replace(work / system)
        ready = {name: digest(work / name) for name in (image, disc, system, CERTIFICATE)}
        for name in ready:
            (work / name).replace(folder / name)
    everything = sorted((listed | ready).items())
    (folder / "SHA256SUMS").write_text("".join(f"{number}  {name}\n" for name, number in everything), encoding="utf-8")
    return list(ready)


def main():
    """Sign, and say what changed."""
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    folder, key, cert = map(Path, sys.argv[1:])
    try:
        changed = sign(folder, key, cert)
    except Refused as why:
        sys.exit(f"Nothing was signed. {why}.")
    except OSError as why:
        sys.exit(f"Nothing was signed. {why}.")
    except subprocess.CalledProcessError as failed:
        sys.exit(f"Nothing was signed. {failed.cmd[0]}: {failed.stderr.strip()}")
    print("Signed:", *changed, sep="\n  ")


if __name__ == "__main__":
    main()
