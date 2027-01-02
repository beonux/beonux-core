"""The viewer of vm_screen.py against a made-up screen."""
import socket
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_vm import Clock, Screen, load, update, whole

vm_screen = load("vm_screen")
measure_desktop = load("measure-desktop")


def picture(path):
    """The size of a PNG file and its first colour, read by the script that measures the desktop."""
    found = measure_desktop.Picture(Path(path))
    return (found.width, found.height), tuple(found.rows[0][:3])


class TestScreen(unittest.TestCase):
    """Pictures over VNC."""

    def setUp(self):
        """Nothing listens yet."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(mock.patch.object(vm_screen, "time", Clock()))

    def client(self, *messages, **given):
        """Connect to a screen that sends these messages."""
        self.server = Screen(self.folder / "vnc", *messages, **given)
        self.addCleanup(self.server.end)
        client = vm_screen.Viewer(str(self.folder / "vnc"))
        self.addCleanup(client.close)
        return client

    def test_the_whole_screen_becomes_a_png_file(self):
        """Red and blue keep their places."""
        target = self.folder / "shot.png"
        self.client(whole(4, 3, (200, 100, 50))).screendump(str(target))
        self.assertEqual(picture(target), ((4, 3), (200, 100, 50)))

    def test_other_messages_and_parts_of_the_screen_are_passed_over(self):
        """A bell, a clipboard text, a colour table, a part and a new size all come before the whole picture."""
        bell, text = b"\x02", struct.pack(">B3xI", 3, 5) + b"hello"
        table = struct.pack(">BxHH", 1, 0, 2) + bytes(12)
        part = update((0, 0, 1, 1, 0, bytes(4)))
        client = self.client(bell + text + table + part, update((0, 0, 6, 2, -223, b"")), whole(6, 2))
        target = self.folder / "shot.png"
        client.screendump(str(target))
        self.assertEqual(picture(target)[0], (6, 2))
        self.assertEqual(self.server.asked, [(4, 3), (4, 3), (6, 2)])

    def test_a_screen_that_is_never_whole_is_told(self):
        """After ten times."""
        with self.assertRaisesRegex(RuntimeError, "Timed out waiting for full VNC frame"):
            self.client(update()).screendump(str(self.folder / "shot.png"))
        self.assertEqual(len(self.server.asked), 10)

    def test_what_it_does_not_understand_is_told(self):
        """Another way to pack a picture, an unknown message, and a screen that wants a password."""
        client = self.client(update((0, 0, 4, 3, 7, b"")), b"\x09")
        with self.assertRaisesRegex(RuntimeError, "Unsupported VNC encoding: 7"):
            client.screendump(str(self.folder / "shot.png"))
        with self.assertRaisesRegex(RuntimeError, "Unknown VNC message: 9"):
            client.screendump(str(self.folder / "shot.png"))
        self.server.refused = 1
        with socket.socket(socket.AF_UNIX) as connection, mock.patch.object(vm_screen, "socket", wraps=socket) as sockets:
            sockets.socket.return_value = connection
            with self.assertRaisesRegex(RuntimeError, "VNC authentication failed"):
                vm_screen.Viewer(str(self.folder / "vnc"))
            self.assertEqual(connection.fileno(), -1)

    def test_a_screen_that_ends_is_told(self):
        """QEMU was closed."""
        client = self.client()
        with mock.patch.object(client, "sock") as gone, self.assertRaisesRegex(RuntimeError, "VNC socket closed"):
            gone.recv.return_value = b""
            client.screendump(str(self.folder / "shot.png"))


if __name__ == "__main__":
    unittest.main()
