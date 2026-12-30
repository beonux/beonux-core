"""The image test of Audio Player: a song that is heard, and nothing left behind."""

import re
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import SCRIPTS, Clock, load

vm_music = load("vm_music")
ROOT = Path(SCRIPTS).parent


class Computer(Guest):
    """A system with the player."""

    def model(self):
        """Opening a song opens its window."""
        return ((r"gio open", lambda _: self.windows.append(self.window(9, vm_music.APP))), *super().model())


class MusicTests(unittest.TestCase):
    """One song."""

    def computer(self, broken=None):
        """A computer on which these commands fail."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(mock.patch.multiple(vm_machine, time=Clock(), PATIENCE=1))
        guest = Computer(None, folder, folder)
        guest.broken = broken or {}
        return guest

    def test_each_command_for_a_song_must_work(self):
        """A system on which the song is silent, or on which the app stays behind, is refused."""
        guest = self.computer()
        vm_music.expect_music(guest)
        self.assertEqual((set(guest.shots), guest.keys[-2:]), ({"music"}, [["audioplay"], ["ctrl", "w"]]))
        for command in dict.fromkeys(guest.asked):
            with self.subTest(command=command[:90]), self.assertRaises(vm_machine.Failure):
                vm_music.expect_music(self.computer({command: (1, "broken")}))

    def test_a_song_is_held_before_its_picture_is_taken(self):
        """A picture waits for a still screen. While a song plays, its clock moves, so the song would end first."""
        guest = self.computer()
        with mock.patch.object(vm_music, "hold", side_effect=vm_machine.Failure("not held")), self.assertRaises(vm_machine.Failure):
            vm_music.expect_music(guest)
        self.assertEqual(guest.shots, [])

    def test_the_song_is_half_a_minute_of_sound(self):
        """The line that makes it on the computer makes it here too."""
        song = Path(self.enterContext(tempfile.TemporaryDirectory()), "song.wav")
        subprocess.run([sys.executable, "-c", vm_music.MAKE.format(song)], check=True)
        with wave.open(str(song)) as made:
            self.assertEqual((made.getnframes() / made.getframerate(), made.getnchannels()), (30, 1))
            self.assertGreater(len(set(made.readframes(480))), 50)

    def test_files_open_songs_in_the_player(self):
        """Every kind of song that the player names, and its package is one fixed commit."""
        opens = (ROOT / "mkosi.extra/usr/share/applications/mimeapps.list").read_text(encoding="utf-8")
        for kind in ("mpeg", "flac", "x-flac", "ogg", "x-vorbis+ogg", "x-opus+ogg", "aac", "mp4", "x-m4a", "wav", "x-wav",
                     "vnd.wave", "aiff", "x-aiff"):
            self.assertRegex(opens, rf"(?m)^audio/{re.escape(kind)}=org\.beonux\.Music\.desktop;")
        self.assertIn("\n    beonux-music\n", (ROOT / "mkosi.conf").read_text(encoding="utf-8"))
        self.assertRegex((ROOT / "packages/beonux-music/PKGBUILD").read_text(encoding="utf-8"), r"(?m)^_music=[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
