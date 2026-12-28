#!/usr/bin/env python3
"""Check that the start system can hear a keyboard, before it asks for the passphrase of the disk.

The start file (.efi) holds the drivers in an archive that is not packed as a
whole, so their names can be read in it.
"""
import argparse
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


def missing(start):
    """What the start file cannot do, one line for each driver."""
    return [f"{part}: {name}" for part, names in NEEDED.items() for name in names
            if f"/{name}.ko".encode() not in start]


def main():
    """Fail with every gap."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("start", type=Path, help="the .efi file of the image")
    gaps = missing(parser.parse_args().start.read_bytes())
    if gaps:
        sys.exit("The start system lacks drivers:\n" + "\n".join(gaps))


if __name__ == "__main__":
    main()
