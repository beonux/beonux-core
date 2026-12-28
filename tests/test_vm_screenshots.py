"""capture-vm-screenshots.py against a made-up control socket and a made-up screen."""

import contextlib
import importlib.util
import io
import runpy
import struct
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from stand_in_vm import SCRIPTS, Clock, Monitor, Screen, load, update, whole

capture = load("capture-vm-screenshots")
measure_desktop = load("measure-desktop")
FRAMES = ["01-boot-plymouth", "02-greeter", "03-desktop-dusk", "04-launcher", "05-control-centre", "06-notifications",
          "07-overview", "08-terminal-kitty", "09-files-yazi", "10-power-menu"]


def picture(path):
    """The size of a PNG file and its first colour, read by the script that measures the desktop."""
    found = measure_desktop.Picture(Path(path))
    return (found.width, found.height), tuple(found.rows[0][:3])


class Tour(unittest.TestCase):
    """A folder for the sockets and pictures, and a clock that does not wait."""

    def setUp(self):
        """Nothing listens yet."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.clock = self.enterContext(mock.patch.object(capture, "time", Clock()))
        self.errors = []

    def monitor(self):
        """A control socket whose pictures have 2 by 1 points. It first gives the errors that a test wants."""
        def answer(name, given):
            """Save a picture, or return an error."""
            if name == "screendump":
                if self.errors:
                    return self.errors.pop(0)
                Path(given["filename"]).write_bytes(b"P6\n2 1\n255\n" + bytes((9, 8, 7, 6, 5, 4)))
            return None

        found = Monitor(self.folder / "qmp", answer)
        self.addCleanup(found.end)
        return found

    def screen(self, *messages, **given):
        """A screen over VNC."""
        found = Screen(self.folder / "vnc", *messages, **given)
        self.addCleanup(found.end)
        return found


class TestControlSocket(Tour):
    """What is typed, and pictures through QEMU itself."""

    def client(self):
        """Connect to the made-up socket."""
        self.server = self.monitor()
        client = capture.QmpClient(str(self.folder / "qmp"))
        self.addCleanup(client.sock.close)
        return client

    def test_text_becomes_keys(self):
        """Capitals and the underscore need Shift, and Enter comes last unless it is not wanted."""
        client = self.client()
        client.type_text("Ab -_.")
        client.type_text("c", press_enter=False)
        self.assertEqual(self.server.keys(), [["shift", "a"], ["b"], ["spc"], ["minus"], ["shift", "minus"], ["dot"],
                                              ["ret"], ["c"]])
        self.assertEqual(self.server.given[0], ("qmp_capabilities", {}))

    def test_a_picture_becomes_a_png_file(self):
        """The colours stay, and QEMU's own file is removed. Early on there is no screen, so it asks again."""
        self.errors = ["no surface"] * 2
        target = self.folder / "shot.png"
        self.assertEqual(self.client().screendump(str(target)), str(target))
        self.assertEqual(picture(target), ((2, 1), (9, 8, 7)))
        self.assertEqual(self.clock.slept, [0.5, 0.5])
        self.assertEqual(sorted(path.name for path in self.folder.iterdir()), ["qmp", "shot.png"])

    def test_an_error_is_told(self):
        """One that does not pass, and a screen that never comes."""
        client = self.client()
        self.errors = ["no such device"]
        with self.assertRaisesRegex(RuntimeError, "QMP error on screendump: .*no such device"):
            client.screendump(str(self.folder / "shot.png"))
        self.errors = ["no surface"] * 9
        with self.assertRaisesRegex(RuntimeError, "no surface"):
            client.screendump(str(self.folder / "shot"), retries=3)
        self.assertEqual(len(self.errors), 6)

    def test_a_socket_that_ends_is_told(self):
        """QEMU was closed while it was asked."""
        client = self.client()
        with mock.patch.object(self.server, "answer", side_effect=EOFError), self.assertRaisesRegex(RuntimeError, "QMP socket closed"):
            client.cmd("stop")


class TestScreen(Tour):
    """Pictures and clicks over VNC."""

    def client(self, *messages, **given):
        """Connect to a screen that sends these messages."""
        self.server = self.screen(*messages, **given)
        client = capture.VncClient(str(self.folder / "vnc"))
        self.addCleanup(client.close)
        return client

    def test_the_whole_screen_becomes_a_png_file(self):
        """Red and blue keep their places."""
        target = self.folder / "shot.png"
        self.assertEqual(self.client(whole(4, 3, (200, 100, 50))).screendump(str(target)), str(target))
        self.assertEqual(picture(target), ((4, 3), (200, 100, 50)))
        self.assertFalse(target.with_suffix(".ppm").exists())

    def test_other_messages_and_parts_of_the_screen_are_passed_over(self):
        """A bell, a clipboard text, a colour table, a part and a new size all come before the whole picture."""
        bell, text = b"\x02", struct.pack(">B3xI", 3, 5) + b"hello"
        table = struct.pack(">BxHH", 1, 0, 2) + bytes(12)
        part = update((0, 0, 1, 1, 0, bytes(4)))
        client = self.client(bell + text + table + part, update((0, 0, 6, 2, -223, b"")), whole(6, 2))
        target = client.screendump(str(self.folder / "shot"))
        self.assertEqual(picture(target)[0], (6, 2))
        self.assertEqual(self.server.asked, [(4, 3), (4, 3), (6, 2)])

    def test_a_screen_that_is_never_whole_is_told(self):
        """After ten times."""
        with self.assertRaisesRegex(RuntimeError, "Timed out waiting for full VNC frame"):
            self.client(update()).screendump(str(self.folder / "shot.png"))
        self.assertEqual(len(self.server.asked), 10)

    def test_what_it_does_not_understand_is_told(self):
        """Another way to pack a picture, and a screen that wants a password."""
        with self.assertRaisesRegex(RuntimeError, "Unsupported VNC encoding: 7"):
            self.client(update((0, 0, 4, 3, 7, b""))).screendump(str(self.folder / "shot.png"))
        self.server.refused = 1
        with self.assertRaisesRegex(RuntimeError, "VNC authentication failed"):
            capture.VncClient(str(self.folder / "vnc"))

    def test_a_screen_that_ends_is_told(self):
        """QEMU was closed."""
        client = self.client()
        with mock.patch.object(client, "sock") as gone, self.assertRaisesRegex(RuntimeError, "VNC socket closed"):
            gone.recv.return_value = b""
            client.screendump(str(self.folder / "shot.png"))

    def test_a_click_is_down_and_up_in_one_place(self):
        """The pointer goes there first."""
        client = self.client()
        client.click(3, 2)
        client.screendump(str(self.folder / "shot.png"))
        self.assertEqual(self.server.pointer, [(0, 3, 2), (1, 3, 2), (0, 3, 2)])


class TestGif(Tour):
    """The moving picture for the README."""

    def frames(self, *names):
        """Files that stand for pictures."""
        for name in names:
            (self.folder / name).write_bytes(b"picture")
        return [str(self.folder / name) for name in names]

    def build(self, frames):
        """Make the GIF, and return what is said about it."""
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            capture.build_demo_gif(frames, str(self.folder / "out/demo.gif"))
        return said.getvalue()

    def without_pillow(self, *tools):
        """Only these programs are there, and Pillow is not. Each writes down how it was called."""
        for tool in tools:
            (self.folder / tool).write_text('#!/bin/sh\necho "$0 $*" > "$0.log"\n', encoding="utf-8")
            (self.folder / tool).chmod(0o755)
        self.enterContext(mock.patch.dict(sys.modules, {"PIL": None}))
        self.enterContext(mock.patch.dict("os.environ", {"PATH": str(self.folder)}))

    def test_pillow_makes_it_no_wider_than_asked(self):
        """A wide picture is made smaller, a small one stays, and a missing one is left out."""
        made, saved = [], mock.Mock()

        class Image:
            """As much of a Pillow picture as the script uses."""

            def __init__(self, width):
                """Twice as wide as high."""
                self.width, self.height = width, width // 2

            def __enter__(self):
                """Open it."""
                return self

            def __exit__(self, *_):
                """Close it."""

            def convert(self, _):
                """The same colours."""
                return self

            def resize(self, size, _):
                """Another size."""
                made.append(size)
                return self

            def quantize(self, **_):
                """The last step gives what is saved."""
                return saved

        widths = iter((2560, 640))
        pillow = types.SimpleNamespace(open=lambda _: Image(next(widths)), Resampling=mock.Mock(), Quantize=mock.Mock())
        with mock.patch.dict(sys.modules, {"PIL": types.SimpleNamespace(Image=pillow)}):
            said = self.build([*self.frames("a.png", "b.png"), str(self.folder / "gone.png")])
        self.assertIn("(2 frames)", said)
        self.assertEqual(made, [(1280, 640)])
        self.assertEqual(saved.save.call_args.args, (str(self.folder / "out/demo.gif"),))
        self.assertEqual((saved.save.call_args.kwargs["append_images"], saved.save.call_args.kwargs["loop"]), ([saved], 0))

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow is listed in .github/requirements-checks.txt")
    def test_the_real_pillow_agrees(self):
        """Two pictures of the made-up screen become a GIF with two frames."""
        from PIL import Image

        for name, colour in (("a", (1, 2, 3)), ("b", (200, 2, 3))):
            Image.new("RGB", (8, 4), colour).save(self.folder / f"{name}.png")
        capture.build_demo_gif([str(self.folder / "a.png"), str(self.folder / "b.png")], str(self.folder / "demo.gif"), width=4)
        with Image.open(self.folder / "demo.gif") as made:
            self.assertEqual((made.size, made.n_frames, made.info["duration"]), ((4, 2), 2, 1400))

    def test_imagemagick_is_the_second_choice(self):
        """Under its new or its old name."""
        self.without_pillow("convert")
        frame, = self.frames("a.png")
        self.assertIn("via convert", self.build([frame]))
        self.assertIn(f"-delay 140 -loop 0 {frame} -resize 1280x {self.folder}/out/demo.gif",
                      (self.folder / "convert.log").read_text(encoding="utf-8"))

    def test_without_either_the_pictures_are_enough(self):
        """It says so. Without pictures there is nothing to say."""
        self.without_pillow()
        self.assertIn("Neither Pillow nor ImageMagick available", self.build(self.frames("a.png")))
        self.assertEqual(self.build([str(self.folder / "gone.png")]), "")


class TestWholeTour(Tour):
    """The tour from the first start to the menu for switching off."""

    def tour(self):
        """Run it, and return its status and what it says."""
        said = io.StringIO()
        args = ["x", *(str(self.folder / name) for name in ("qmp", "shots", "demo.gif", "vnc"))]
        with (mock.patch.object(sys, "argv", args), mock.patch.object(capture, "build_demo_gif") as gif,
              contextlib.redirect_stdout(said), contextlib.redirect_stderr(said)):
            status = capture.main()
        self.gif = gif
        return status, said.getvalue()

    def check_frames(self, size):
        """Every picture is there, has this size and goes into the GIF in order."""
        paths = [str(self.folder / f"shots/{name}.png") for name in FRAMES]
        self.assertEqual([picture(path)[0] for path in paths], [size] * 10)
        self.gif.assert_called_once_with(paths, str(self.folder / "demo.gif"))

    def test_with_a_screen_it_clicks(self):
        """It signs in with the pointer, and opens the control centre with it."""
        qmp, vnc = self.monitor(), self.screen(whole(1280, 100), size=(1280, 100))
        status, said = self.tour()
        self.assertEqual(status, 0, said)
        self.check_frames((1280, 100))
        self.assertEqual([place for down, *place in vnc.pointer if down], [[640, 50], [600, 5], [976, 80], [1152, 22]])
        self.assertNotIn("screendump", [name for name, _ in qmp.given])

    def test_without_a_screen_the_keys_must_do(self):
        """QEMU itself takes the pictures. A file where the screen should be is no screen."""
        (self.folder / "vnc").write_text("", encoding="utf-8")
        qmp = self.monitor()
        status, said = self.tour()
        self.assertEqual(status, 0, said)
        self.check_frames((2, 1))
        typed = "".join(keys[-1] for keys in qmp.keys() if len(keys[-1]) == 1)
        self.assertEqual(typed, "beonuxdemobeonuxbeonuxbeonuxqie")
        for keys in (["meta_l", "spc"], ["meta_l", "tab"], ["ctrl", "alt", "delete"]):
            self.assertIn(keys, qmp.keys())

    def test_without_a_computer_it_gives_up(self):
        """After a minute."""
        (self.folder / "qmp").write_text("", encoding="utf-8")
        status, said = self.tour()
        self.assertEqual((status, said.splitlines()[-1]), (1, f"[screenshots] QMP socket not ready: {self.folder}/qmp"))
        self.assertEqual(sum(self.clock.slept), 60)

    def test_the_program_ends_with_its_status(self):
        """As the script that starts QEMU calls it, here without a QEMU."""
        args = ["x", str(self.folder / "none"), str(self.folder / "shots")]
        with (mock.patch("time.sleep") as waited, mock.patch.object(sys, "argv", args),
              contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as end):
            runpy.run_path(str(SCRIPTS / "capture-vm-screenshots.py"), run_name="__main__")
        self.assertEqual((end.exception.code, waited.call_count), (1, 120))


if __name__ == "__main__":
    unittest.main()
