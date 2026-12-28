#!/usr/bin/env python3
"""Check that the start system can hear a keyboard, before it asks for the passphrase of the disk.

The start file (.efi) holds the drivers in an archive that is not packed as a
whole. Lists in that archive name every driver of the kernel, so only the names
of its files count.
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
}


def files(start):
    """The names of all files in the cpio archives of the start file."""
    found = set()
    # A header is 110 letters. Its twelfth number, of eight hexadecimal digits, is the length of the name that
    # follows, with the zero byte at its end.
    for head in re.finditer(rb"070701([0-9A-Fa-f]{104})", start):
        size = int(head[1][88:96], 16)
        found.add(start[head.end():head.end() + size - 1])
    return found


def missing(start):
    """What the start file cannot do, one line for each driver."""
    there = {name.rsplit(b"/", 1)[-1].split(b".ko")[0].decode(errors="replace") for name in files(start)
             if b".ko" in name}
    return [f"{part}: {name}" for part, names in NEEDED.items() for name in names if name not in there]


def main():
    """Fail with every gap."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("start", type=Path, help="the .efi file of the image")
    gaps = missing(parser.parse_args().start.read_bytes())
    if gaps:
        sys.exit("The start system lacks drivers:\n" + "\n".join(gaps))


if __name__ == "__main__":
    main()
