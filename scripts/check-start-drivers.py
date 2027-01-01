#!/usr/bin/env python3
"""Check that the start system can hear a keyboard and open the disk, and that each driver has the others it needs.

The start file (.efi) holds the drivers in an archive that is not packed as a
whole. Lists in that archive name every driver of the kernel, so only the names
of its files count. One of the lists, modules.dep, says which other drivers each
of them needs: a driver without them is there and does not work.
"""
import argparse
import re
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


def missing(there):
    """What the start file cannot do, one line for each driver."""
    names = {name.rsplit(b"/", 1)[-1].split(b".ko")[0].decode(errors="replace") for name in there if b".ko" in name}
    return [f"{part}: {name}" for part, wanted in NEEDED.items() for name in wanted if name not in names]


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
    start = args.start.read_bytes()
    there = files(start)
    # The names above are those of PCs and of Macs with a processor from Intel.
    gaps = (missing(there) if args.processor == "x86-64" else []) + lonely(start, there)
    if gaps:
        sys.exit("The start system lacks drivers:\n" + "\n".join(gaps))


if __name__ == "__main__":
    main()
