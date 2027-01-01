"""The image test of Video Player: which screen it lets pass, and which not."""

import base64
import re
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import SCRIPTS, Clock, load

vm_video = load("vm_video")
Failure = vm_machine.Failure
ROOT = Path(SCRIPTS).parent


class Computer(Guest):
    """A system with the player. Its screen has 640 by 400 points."""

    size, black = [640, 360], 0

    def model(self):
        """Opening a film opens its window."""
        return ((r"gio open", lambda _: self.windows.append(self.window(9, vm_video.APP) | {"layout": {"window_size": self.size}})), *super().model())

    def drawn(self, *_):
        """The three bands with black above and below them."""
        band = b"".join(bytes(colour) * 213 for colour in vm_video.BANDS.values()) + b"\0\0\0"
        shown = [bytes(1920)] * (20 + self.black) + [band] * (360 - 2 * self.black) + [bytes(1920)] * (20 + self.black)
        head = (640).to_bytes(4) + (400).to_bytes(4) + bytes([8, 2, 0, 0, 0])
        parts = ((b"IHDR", head), (b"IDAT", zlib.compress(b"".join(b"\0" + row for row in shown))))
        return b"\x89PNG\r\n\x1a\n" + b"".join(len(part).to_bytes(4) + name + part + bytes(4) for name, part in parts)

    def press(self, *keys):
        """Control and W close the player."""
        self.windows = [window for window in self.windows if window["app_id"] != vm_video.APP]


class VideoTests(unittest.TestCase):
    """Two films, one after the other."""

    def setUp(self):
        """No waiting, and an empty folder for the pictures."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for module in (vm_video, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=Clock(), PATIENCE=1))

    def computer(self, **changed):
        """A computer whose player does something else."""
        found = Computer(None, self.folder, self.folder)
        for name, value in changed.items():
            setattr(found, name, value)
        return found

    def test_both_films_fill_their_window(self):
        """Each film arrives whole, although one command cannot carry it."""
        computer = self.computer()
        vm_video.expect_video(computer)
        self.assertEqual(computer.shots, ["video-mp4", "video-webm"])
        for name in vm_video.FILMS:
            pieces = [found[1] for command in computer.asked if (found := re.match(rf"echo (\S+) \| base64 -d >> /home/beonux/{name}$", command))]
            self.assertGreater(len(pieces), 1)
            self.assertLess(max(map(len, pieces)), 128 * 1024)
            self.assertEqual(b"".join(map(base64.b64decode, pieces)), (SCRIPTS / name).read_bytes())

    def test_a_film_with_black_bars_is_seen(self):
        """The window has the right size, and the film does not reach its edges."""
        with self.assertRaisesRegex(Failure, r"vm_stripes.mp4 does not fill its window.*'red': 340"):
            vm_video.expect_video(self.computer(black=10))

    def test_a_player_that_shows_nothing_is_seen(self):
        """No colour is on the screen."""
        with self.assertRaisesRegex(Failure, "'red': 0, 'green': 0, 'blue': 0"):
            vm_video.expect_video(self.computer(black=180))

    def test_a_window_of_another_shape_is_seen(self):
        """As it was before the window followed the film."""
        with self.assertRaisesRegex(Failure, r"has \[960, 720\] and not the shape of the film"):
            vm_video.expect_video(self.computer(size=[960, 720]))

    def test_each_command_for_a_film_must_work(self):
        """A system on which one of them fails is refused."""
        guest = self.computer()
        vm_video.expect_video(guest)
        for command in dict.fromkeys(guest.asked):
            with self.subTest(command=command[:90]), self.assertRaises(Failure):
                vm_video.expect_video(self.computer(broken={command: (1, "broken")}))

    def test_files_open_films_in_the_player(self):
        """Every kind of film that the player names, and its parts are in the image."""
        opens = (ROOT / "mkosi.extra/usr/share/applications/mimeapps.list").read_text(encoding="utf-8")
        for kind in ("mp4", "x-m4v", "quicktime", "x-matroska", "webm", "ogg", "mpeg", "mp2t", "x-msvideo"):
            self.assertRegex(opens, rf"(?m)^video/{kind}=org\.beonux\.Video\.desktop;")
        parts = (ROOT / "mkosi.conf").read_text(encoding="utf-8")
        for part in ("beonux-video", "gstreamer", "gst-plugins-base", "gst-plugins-good", "gst-libav", "gst-plugin-va", "gst-plugin-dav1d"):
            self.assertIn(f"\n    {part}\n", parts)
        self.assertRegex((ROOT / "packages/beonux-video/PKGBUILD").read_text(encoding="utf-8"), r"(?m)^_video=[0-9a-f]{40}$")

    def test_films_as_letters_stay_out(self):
        """Two parts of gst-plugins-good draw a film as letters. Their libraries need pcre, which nobody maintains since 2021."""
        recipe = (ROOT / "packages/beonux-video/PKGBUILD").read_text(encoding="utf-8")
        self.assertIn("\nprovides=('aalib' 'libcaca')\n", recipe)
        mkosi = (ROOT / "mkosi.conf").read_text(encoding="utf-8")
        for plugin in ("libgstaasink.so", "libgstcacasink.so"):
            self.assertIn(f"\n    /usr/lib/gstreamer-1.0/{plugin}\n", mkosi)


if __name__ == "__main__":
    unittest.main()
