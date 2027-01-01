"""scripts/disc-header.py: an image for a stick also starts as a disc, and nothing else in it changes."""

import runpy
import struct
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest import mock

from stand_in_vm import load

header = load("disc-header")
OTHER = uuid.UUID("4f68bce3-e8cd-4db1-96e7-fbcaf984b709").bytes_le
SIZE = 8 << 20


class DiscHeaderTests(unittest.TestCase):
    """A small image with a partition table."""

    def setUp(self):
        """Where the image lies."""
        self.image = Path(self.enterContext(tempfile.TemporaryDirectory())) / "disk.raw"

    def write(self, *parts, free=2048, mark=b"EFI PART"):
        """An image whose every byte outside the table is known, with parts of a type and a first block."""
        data = bytearray(b"\xa5" * SIZE)
        data[512:604] = mark + bytes(32) + struct.pack("<Q24xQII", free, 2, 128, 128) + bytes(4)
        table = b"".join((kind + bytes(16) + struct.pack("<Q", first)).ljust(128, b"\0") for kind, first in parts)
        data[1024:1024 + 128 * 128] = table.ljust(128 * 128, b"\0")
        self.image.write_bytes(data)
        return bytes(data)

    def run_it(self):
        """The program, and the image after it."""
        with mock.patch.object(sys, "argv", ["disc-header.py", str(self.image)]):
            runpy.run_path(header.__file__, run_name="__main__")
        return self.image.read_bytes()

    def test_only_the_seven_sectors_of_a_disc_change(self):
        """The partition table in front of them and everything behind them stay."""
        before = self.write((OTHER, 4096), (header.ESP, 2048))
        after = self.run_it()
        begin, end = header.VOLUME * 2048, (header.FOLDER + 1) * 2048
        self.assertEqual((after[:begin], after[end:], len(after)), (before[:begin], before[end:], len(before)))
        self.assertEqual(self.run_it(), after, "a second time changes nothing")

    def test_the_catalog_names_the_start_partition(self):
        """The firmware counts in sectors of a disc, and adds up the first line to zero."""
        self.write((OTHER, 2048), (header.ESP, 6144))
        disc = self.run_it()
        boot = disc[header.BOOT * 2048:][:2048]
        self.assertEqual(boot[:7] + boot[7:30], b"\0CD001\1" + b"EL TORITO SPECIFICATION")
        catalog = disc[struct.unpack_from("<I", boot, 71)[0] * 2048:][:2048]
        self.assertEqual(sum(struct.unpack("<16H", catalog[:32])) % 65536, 0)
        self.assertEqual((catalog[0], catalog[1], catalog[30:32], catalog[32]), (1, 0xEF, b"\x55\xaa", 0x88))
        self.assertEqual(struct.unpack_from("<I", catalog, 40)[0] * 2048, 6144 * 512)

    def test_the_disc_says_its_name_and_its_size(self):
        """Both ends of each number say the same."""
        self.write((header.ESP, 2048))
        said = self.run_it()[header.VOLUME * 2048:][:2048]
        self.assertEqual((said[:7], said[40:72].rstrip()), (b"\1CD001\1", b"BEONUX"))
        self.assertEqual((struct.unpack_from("<I", said, 80)[0], struct.unpack_from(">I", said, 84)[0]), (SIZE // 2048,) * 2)
        self.assertEqual((said[881], len(said.rstrip(b"\0"))), (1, 882))

    def refuses(self, words):
        """It says why, and the image is as it was."""
        before = self.image.read_bytes()
        with self.assertRaisesRegex(SystemExit, words):
            self.run_it()
        self.assertEqual(self.image.read_bytes(), before)

    def test_an_image_that_cannot_be_a_disc_is_refused(self):
        """No table, no room, no start partition, and one that a disc cannot name."""
        for words, parts, given in (
            ("no partition table", [(header.ESP, 2048)], {"mark": b"NOT PART"}),
            ("no room", [(header.ESP, 2048)], {"free": 34}),
            ("no start partition", [(OTHER, 2048)], {}),
            ("no start partition", [(header.ESP, 2049)], {}),
        ):
            with self.subTest(words=words, parts=parts):
                self.write(*parts, **given)
                self.refuses(words)


if __name__ == "__main__":
    unittest.main()
