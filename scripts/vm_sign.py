"""sign_image.py with the real programs, on a small disk that is made like the one of a release.

Its own tests use stand-ins for sbsign, mtools and zstd. Here the start menu of the image stands for every program.
"""
import shutil
import subprocess
from pathlib import Path

from sign_image import CERTIFICATE, ESP, FOLDER, Refused, StartPartition, digest, sign, tool
from vm_machine import Failure

SECTORS = 131072
PROGRAMS = ("::/EFI/BOOT/BOOTX64.EFI", "::/EFI/systemd/systemd-bootx64.efi", "::/EFI/Linux/small_0.0.1.efi")


def make_disk(disk, menu, programs):
    """A disk with one start partition, and the start menu under each of these names."""
    with disk.open("wb") as file:
        file.truncate((SECTORS + 4096) * 512)
    table = f"label: gpt\nstart=2048, size={SECTORS}, type={ESP}\n"
    subprocess.run(["sfdisk", "--quiet", str(disk)], input=table, text=True, check=True, capture_output=True)
    partition = StartPartition(disk)
    tool("mformat", "-i", partition.place, "-F", "-T", SECTORS, "-h", 64, "-s", 32, "::")
    for folder in sorted({str(Path(name).parent) for name in ("::/EFI/none", *programs)}):
        tool("mmd", "-i", partition.place, folder)
    for name in programs:
        partition.put(menu, name)


def make_release(folder, menu, programs):
    """The files of a release: the packed disk, its start file, and the list."""
    folder.mkdir()
    disk = folder.with_suffix(".raw")
    make_disk(disk, menu, programs)
    tool("xz", "-q", disk)
    disk.with_suffix(".raw.xz").replace(folder / "small_0.0.1.raw.xz")
    shutil.copy(folder / "small_0.0.1.raw.xz", folder / "small_0.0.1.iso.xz")
    shutil.copy(menu, folder / "small_0.0.1.efi")
    names = sorted(path.name for path in folder.iterdir())
    (folder / "SHA256SUMS").write_text("".join(f"{digest(folder / name)}  {name}\n" for name in names), encoding="utf-8")


def expect_signed(folder, cert):
    """Each program of the disk carries the signature, the certificate is there, and the list fits."""
    for line in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        number, name = line.split("  ", 1)
        if digest(folder / name) != number:
            raise Failure(f"The new list has another checksum for {name}")
    disk = folder.with_suffix(".signed.raw")
    shutil.copy(folder / "small_0.0.1.raw.xz", disk.with_suffix(".raw.xz"))
    tool("xz", "-q", "-d", disk.with_suffix(".raw.xz"))
    partition = StartPartition(disk)
    if sorted(partition.programs()) != sorted(PROGRAMS):
        raise Failure(f"The signed disk has other programs: {partition.programs()}")
    for name in PROGRAMS:
        partition.take(name, folder / "one.efi")
        tool("sbverify", "--cert", cert, folder / "one.efi")
    partition.take(f"::/{FOLDER}/{CERTIFICATE}", folder / "one.cer")
    if digest(folder / "one.cer") != digest(folder / CERTIFICATE):
        raise Failure("The start partition has another certificate")


def expect_release_signing(partition, folder, key, cert):
    """A release is signed whole, and one with a program in a strange place is refused."""
    menu = folder / "menu.efi"
    partition.take(PROGRAMS[0], menu)
    make_release(folder / "release", menu, PROGRAMS)
    sign(folder / "release", key, cert)
    expect_signed(folder / "release", cert)
    make_release(folder / "strange", menu, (*PROGRAMS, "::/tools/shell.efi"))
    try:
        sign(folder / "strange", key, cert)
    except Refused as why:
        print(f"Refused to sign: {why}")
    else:
        raise Failure("A program in a strange place was not refused")
