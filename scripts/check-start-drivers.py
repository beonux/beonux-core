#!/usr/bin/env python3
"""Check that the start system can hear a keyboard and open the disk, and that each driver has the others it needs.

The start file (.efi) holds the drivers in an archive that is not packed as a
whole. Lists in that archive name every driver of the kernel, so only the names
of its files count. One of the lists, modules.dep, says which other drivers each
of them needs: a driver without them is there and does not work.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

# Drivers that the kernel does not have built in, by the file name of the module.
NEEDED = {
    "keyboards that Apple makes": ("hid-apple",),
    "the keyboard of a Mac with a T2 chip": ("t2bce_dma", "t2bce_core", "t2bce_vhci"),
    "the keyboard of a MacBook from 2015 to 2017": ("applespi", "spi-pxa2xx-platform", "intel-lpss-pci"),
    "wireless keyboards of Logitech": ("hid-logitech-dj",),
    "keyboards on the I2C bus": ("i2c-hid-acpi",),
    "the disk": ("dm-crypt", "nvme", "uas"),
    "a disc": ("sr_mod", "loop", "overlay"),
}

APPLE = {
    "Apple internal storage": ("apple-dart", "nvme-apple"),
    "Apple SPI keyboard": ("spi-apple", "spi-hid-apple", "spi-hid-apple-of", "hid-apple"),
}


def efi_table(start, processor):
    """Locate the section table in a 64-bit EFI application for the requested processor."""
    pe = int.from_bytes(start[60:64], "little")
    if start[:2] != b"MZ" or start[pe:pe + 4] != b"PE\0\0" or pe + 24 > len(start):
        sys.exit("The start file has no PE header")
    machine, count = struct.unpack_from("<HH", start, pe + 4)
    expected = {"x86-64": 0x8664, "arm64": 0xaa64}[processor]
    if machine != expected:
        sys.exit(f"Expected {processor} EFI machine {expected:#06x}, found {machine:#06x}")
    optional = pe + 24
    size = int.from_bytes(start[pe + 20:pe + 22], "little")
    table = optional + size
    if size < 70 or table + count * 40 > len(start):
        sys.exit("The EFI section table is incomplete")
    if start[optional:optional + 2] != b"\x0b\x02" or start[optional + 68:optional + 70] != b"\x0a\x00":
        sys.exit("Expected a 64-bit EFI application")
    return table, count


def initrd(start, processor):
    """Read the initial filesystem from the unified kernel, excluding the other sections and padding."""
    table, count = efi_table(start, processor)
    required = {b".linux", b".initrd", b".osrel"}
    found = {}
    for index in range(count):
        name, used, _, stored, at = struct.unpack_from("<8sIIII", start, table + index * 40)
        name = name.rstrip(b"\0")
        if name in required:
            if name in found or not 0 < used <= stored or at < table + count * 40 or at + stored > len(start):
                sys.exit(f"Invalid EFI section {name.decode()}")
            found[name] = (at, at + used)
    if found.keys() != required:
        sys.exit("Missing EFI sections: " + ", ".join(sorted(name.decode() for name in required - found.keys())))
    begin, end = found[b".initrd"]
    return start[begin:end]


def files(start):
    """The files in the cpio archives of the start file: the name of each, and where its content begins and ends."""
    found = {}
    # A header is 110 letters, in numbers of eight hexadecimal digits. The seventh is the length of the content, and the
    # twelfth that of the name, which follows with a zero byte at its end. Both are filled up to a multiple of four.
    for head in re.finditer(rb"070701([0-9A-Fa-f]{104})", start):
        length, size = int(head[1][48:56], 16), int(head[1][88:96], 16)
        begin = head.end() + size + -(110 + size) % 4
        found[start[head.end():head.end() + size - 1]] = (begin, begin + length)
    return found


def available(start, there, processor):
    """Read module files and the Apple kernel's list of built-in drivers."""
    names = {name.rsplit(b"/", 1)[-1].split(b".ko")[0].decode(errors="replace") for name in there if b".ko" in name}
    if processor == "arm64":
        for name, (begin, end) in there.items():
            if name.endswith(b"/modules.builtin"):
                names.update(Path(line.decode()).stem for line in start[begin:end].splitlines())
    return names


def missing(start, there, processor):
    """Name each missing early storage or input driver for the chosen computer."""
    names = available(start, there, processor)
    required = APPLE if processor == "arm64" else NEEDED
    return [f"{part}: {name}" for part, wanted in required.items() for name in wanted if name not in names]


def needs(start, there):
    """For each driver that is there, the others it needs, by their whole names."""
    for name, (begin, end) in there.items():
        if name.endswith(b"/modules.dep"):
            folder = name[: -len(b"modules.dep")]
            for line in start[begin:end].splitlines():
                driver, _, others = line.partition(b":")
                if folder + driver in there:
                    yield driver, [folder + other for other in others.split()]


def lonely(start, there):
    """Each driver that is not there although one that is there needs it."""
    if not any(name.endswith(b"/modules.dep") for name in there):
        return ["the list of what each driver needs, modules.dep"]
    gaps = {other: driver for driver, others in needs(start, there) for other in others if other not in there}
    return [f"{other.decode()}, which {driver.decode()} needs" for other, driver in sorted(gaps.items())]


def main():
    """Fail with every gap."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("start", type=Path, help="the .efi file of the image")
    parser.add_argument("--processor", choices=("x86-64", "arm64"), default="x86-64", help="which computers it is for")
    args = parser.parse_args()
    start = initrd(args.start.read_bytes(), args.processor)
    there = files(start)
    gaps = missing(start, there, args.processor) + lonely(start, there)
    if gaps:
        sys.exit("The start system lacks drivers:\n" + "\n".join(gaps))


if __name__ == "__main__":
    main()
