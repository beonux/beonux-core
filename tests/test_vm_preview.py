"""The image test of Preview: how it reads a picture of the screen, and what it does not let pass."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import Clock, load

vm_preview = load("vm_preview")
Failure = vm_machine.Failure


class PreviewTests(unittest.TestCase):
    """A small system that does what it should, and then one thing that it should not."""

    def setUp(self):
        """No waiting, and an empty folder for the pictures."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        clock = Clock()
        for module in (vm_preview, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=clock, PATIENCE=1))

    def guest(self, **broken):
        """A system of its own, whose answers to some commands are others."""
        guest = Guest(None, self.folder, self.folder)
        guest.broken = broken
        return guest

    def test_a_photo_and_a_pdf_open_and_leave_nothing_behind(self):
        """Both are shown, one is about to be printed, and both files are gone afterwards."""
        guest = self.guest()
        vm_preview.expect_preview(guest)
        self.assertEqual(list(dict.fromkeys(guest.shots)), ["preview-heic", "preview-about", "preview-pdf", "preview-print"])
        self.assertEqual([window["app_id"] for window in guest.windows], ["welcome"])
        self.assertEqual((self.folder / "preview-memory").read_text(encoding="utf-8"), "80 MB for the window and the reader\n")
        self.assertEqual([command for command in guest.asked if command.startswith("rm ")],
                         ["rm /home/beonux/phone.heic", "rm /home/beonux/colours.pdf"])

    def test_each_command_must_work(self):
        """A system on which one of them fails is refused."""
        guest = self.guest()
        vm_preview.expect_preview(guest)
        for command in dict.fromkeys(guest.asked):
            with self.subTest(command=command[:90]), self.assertRaises(Failure):
                vm_preview.expect_preview(self.guest(**{command: (1, "broken")}))

    def test_a_window_without_the_picture_is_seen(self):
        """The window is there, and the file is not in it."""
        guest = self.guest()
        with mock.patch.object(guest, "drawn", lambda *_: Guest.drawn(self.guest(), b"grey")), \
                self.assertRaisesRegex(Failure, "does not show phone.heic: red on 0 points, green on 0"):
            vm_preview.expect_preview(guest)

    def test_printing_must_open_a_window(self):
        """The desktop may refuse, or say nothing."""
        guest = self.guest()
        with mock.patch.object(guest, "open_once", side_effect=lambda app: app == "print" or Guest.open_once(guest, app)), \
                self.assertRaisesRegex(Failure, "The window for printing: there are 2 windows and not 3"):
            vm_preview.expect_preview(guest)

    def test_a_png_is_read_however_it_was_packed(self):
        """Each of the five ways to pack a row gives the same colours back."""
        above = bytearray([9, 200, 30, 40, 250, 60])
        plain = bytearray([10, 20, 30, 45, 50, 255])
        around = [(plain[at - 3] if at > 2 else 0, above[at], above[at - 3] if at > 2 else 0) for at in range(6)]
        guess = [lambda *_: 0, lambda left, *_: left, lambda _, up, __: up, lambda left, up, _: (left + up) // 2,
                 lambda left, up, corner: min((left, up, corner), key=lambda one: abs(left + up - corner - one))]
        for way, wanted in enumerate(guess):
            packed = bytes((value - wanted(*near)) % 256 for value, near in zip(plain, around))
            self.assertEqual(vm_preview.unfilter(way, packed, above, 3), plain, way)

    def test_a_picture_with_cover_is_read_too(self):
        """Four bytes for each point."""
        shown = vm_preview.zlib.compress(b"\0" + b"\xff\0\0\xff" * 4000)
        head = (4000).to_bytes(4) + (1).to_bytes(4) + bytes([8, 6, 0, 0, 0])
        picture = b"\x89PNG\r\n\x1a\n" + b"".join(len(part).to_bytes(4) + name + part + bytes(4)
                                                  for name, part in ((b"IHDR", head), (b"IDAT", shown)))
        self.assertEqual(vm_preview.missing(picture), [f"{name} on 0 points" for name in ("green", "blue", "yellow")])

    @unittest.skipUnless(shutil.which("pdftoppm"), "needs poppler")
    def test_the_pdf_has_the_four_colours(self):
        """poppler, which Preview uses, draws the page as it is meant."""
        (self.folder / "page.pdf").write_bytes(vm_preview.page())
        subprocess.run(["pdftoppm", "-png", "-r", "72", "-singlefile", "page.pdf", "page"], cwd=self.folder, check=True)
        self.assertEqual(vm_preview.missing((self.folder / "page.png").read_bytes()), [])

    def test_files_know_which_app_opens_them(self):
        """A person who opens a photo or a PDF gets Preview, and no second app for PDF files is in the image."""
        root = Path(__file__).resolve().parent.parent
        opens = (root / "mkosi.extra/usr/share/applications/mimeapps.list").read_text(encoding="utf-8")
        for kind in ("application/pdf", "image/avif", "image/heic", "image/heif", "image/jpeg", "image/png", "image/tiff"):
            self.assertRegex(opens, rf"(?m)^{kind}=org\.beonux\.Preview\.desktop;")
        parts = (root / "mkosi.conf").read_text(encoding="utf-8")
        for part in ("beonux-preview", "libheif", "poppler-glib"):
            self.assertIn(f"\n    {part}\n", parts)
        self.assertNotIn("\n    papers\n", parts)
        self.assertRegex((root / "packages/beonux-preview/PKGBUILD").read_text(encoding="utf-8"), r"(?m)^_preview=[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
