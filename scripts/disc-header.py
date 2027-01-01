#!/usr/bin/env python3
"""Let a disk image also start as a disc, as an .iso does.

usage: disc-header.py <image>

It writes seven sectors of a disc into the free space between the partition table and the first partition: an empty
file system by ECMA-119, and a boot catalog by El Torito that names the start partition (ESP). Nothing else of the
image changes, so it goes on working as the image of a stick. A computer that starts it from a disc drive finds the
partitions all the same, as systemd 261 and later reads them through a loop device.

systemd-repart can do this too, from version 261. The computers that build Beonux have an older one.
"""
import struct
import sys
import uuid
from pathlib import Path

SECTOR, BLOCK = 2048, 512
# The first 16 sectors of a disc are free for others, here the partition table.
VOLUME, BOOT, END, CATALOG, TABLE, TABLE_BIG, FOLDER = range(16, 23)
ESP = uuid.UUID("c12a7328-f81f-11d2-ba4b-00a0c93ec93b").bytes_le


def both(size, number):
    """A number as a disc holds it: first the small end, and again the big end first."""
    return struct.pack(f"<{size}", number) + struct.pack(f">{size}", number)


def start_partition(image):
    """The first byte of the start partition, and the first byte that any partition may use."""
    image.seek(BLOCK)
    header = image.read(92)
    if header[:8] != b"EFI PART":
        raise SystemExit("disc-header: the image has no partition table")
    free, table, count, size = struct.unpack_from("<Q24xQII", header, 40)
    if table * BLOCK + count * size > VOLUME * SECTOR or free * BLOCK < (FOLDER + 1) * SECTOR:
        raise SystemExit("disc-header: there is no room between the partition table and the first partition")
    image.seek(table * BLOCK)
    entries = image.read(count * size)
    for at in range(0, len(entries), size):
        first = struct.unpack_from("<Q", entries, at + 32)[0]
        if entries[at:at + 16] == ESP and first * BLOCK % SECTOR == 0:
            return first * BLOCK
    raise SystemExit("disc-header: the image has no start partition that a disc can name")


def record(name):
    """One line of the only folder: itself, or the one above, which is itself too."""
    return struct.pack("BB", 34, 0) + both("I", FOLDER) + both("I", SECTOR) + bytes(7) + struct.pack("BBB", 2, 0, 0) + both("H", 1) + b"\1" + name


def volume(sectors):
    """What the disc says about itself."""
    text = b"\1CD001\1\0" + b"BEONUX".ljust(32) + b"BEONUX".ljust(32) + bytes(8) + both("I", sectors) + bytes(32)
    text += both("H", 1) * 2 + both("H", SECTOR) + both("I", 10) + struct.pack("<II", TABLE, 0) + struct.pack(">II", TABLE_BIG, 0)
    text += record(b"\0") + b" " * 623 + (b"0" * 16 + b"\0") * 4 + b"\1"
    return text


def catalog(first):
    """Where the firmware finds the start partition. A size of 0 lets it take all that follows."""
    check = bytearray(struct.pack("<BBH24sHBB", 1, 0xEF, 0, b"", 0, 0x55, 0xAA))
    struct.pack_into("<H", check, 28, -sum(struct.unpack("<16H", check)) % 65536)
    return bytes(check) + struct.pack("<BBHBBHI20x", 0x88, 0, 0, 0, 0, 0, first // SECTOR) + struct.pack("<BBH28x", 0x91, 0xEF, 0)


def sectors_of(first, size):
    """The seven sectors, by their place."""
    return {
        VOLUME: volume(size // SECTOR),
        BOOT: b"\0CD001\1" + b"EL TORITO SPECIFICATION".ljust(64, b"\0") + struct.pack("<I", CATALOG),
        END: b"\xffCD001\1",
        CATALOG: catalog(first),
        TABLE: struct.pack("<BBIHH", 1, 0, FOLDER, 1, 0),
        TABLE_BIG: struct.pack(">BBIHH", 1, 0, FOLDER, 1, 0),
        FOLDER: record(b"\0") + record(b"\1"),
    }


def main(path):
    """Write the sectors into the image."""
    with path.open("r+b") as image:
        first = start_partition(image)
        for place, text in sectors_of(first, path.stat().st_size).items():
            image.seek(place * SECTOR)
            image.write(text.ljust(SECTOR, b"\0"))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
