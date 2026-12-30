"""measure-niri.py on a made-up desktop: a small niri on a socket, and a clock that does not wait."""

import contextlib
import importlib.util
import io
import json
import os
import socketserver
import subprocess
import sys
import tempfile
import threading
import types
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/measure-niri.py"
SPEC = importlib.util.spec_from_file_location("measure_niri_session", SCRIPT)
measure = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(measure)

FLUSH = "  niri-900  [001] d..1.  {:.6f}: virtio_gpu_cmd_queue: vdev=3 name=control type=0x104 flags=0x1\n"
DRAWN = {"SetColumnWidth", "OpenOverview", "FocusColumnLeft", "FocusColumnRight"}
# The script asks every 2 ms, so it sees a window that opens after 49 ms at 50.
OPENS_AFTER, DRAWS_AFTER = 0.049, 0.016


class Desktop:
    """The person's desktop: windows, the kernel's trace and /proc, all moved by one clock."""

    def __init__(self, folder):
        """Two windows are open, as after a sign-in."""
        self.clock, self.actions, self.opening = 100.0, [], []
        self.windows, self.last = [1, 2], 2
        self.draws, self.starts = True, []
        self.trace, self.proc, self.run = folder / "tracing", folder / "proc/900", folder / "run"
        (self.trace / "events/virtio_gpu/virtio_gpu_cmd_queue").mkdir(parents=True)
        self.proc.mkdir(parents=True)
        self.run.mkdir()
        (self.run / "wayland-1").touch()
        (self.trace / "trace").touch()
        self.write_process_files()

    def write_process_files(self):
        """Each window takes 10 MB, 1 of them its own. The program uses 2 ticks each second."""
        used = 1024 * 10 * (5 + len(self.windows))
        (self.proc / "smaps_rollup").write_text(f"Rss: {used} kB\nPrivate_Dirty: {used // 10} kB\n")
        (self.proc / "stat").write_text(f"900 (makiniri) S {'0 ' * 10}{round(self.clock * 2)} 0 0\n")

    def sleep(self, seconds):
        """Let time pass at once."""
        self.clock += seconds
        while self.opening and self.opening[0] <= self.clock:
            self.opening.pop(0)
            self.last += 1
            self.windows.append(self.last)
        self.write_process_files()

    def start(self, command, **given):
        """A window that was asked for comes a moment later."""
        self.starts.append((command, given))
        self.opening.append(self.clock + OPENS_AFTER)

    def answer(self, request):
        """What niri answers to a request."""
        if request == "Windows":
            return {"Ok": {"Windows": [{"id": number} for number in self.windows]}}
        ((name, given),) = request["Action"].items()
        self.actions.append((name, given))
        if name == "CloseWindow":
            self.windows.remove(given["id"])
        if name in DRAWN and self.draws:
            with (self.trace / "trace").open("a") as trace:
                trace.write(FLUSH.format(self.clock - 1) + FLUSH.format(self.clock + DRAWS_AFTER))
        return {"Ok": "Handled"}


class Handler(socketserver.StreamRequestHandler):
    """One request on niri's socket."""

    # Name asked for by socketserver.
    def handle(self):
        """Read a line and answer with a line."""
        self.wfile.write((json.dumps(self.server.desktop.answer(json.loads(self.rfile.readline()))) + "\n").encode())


class TestSession(unittest.TestCase):
    """What the script measures is what the made-up desktop does."""

    def setUp(self):
        """Start the small niri, and put its clock and folders in the place of the real ones."""
        self.desktop = Desktop(Path(self.enterContext(tempfile.TemporaryDirectory())))
        server = socketserver.UnixStreamServer(str(self.desktop.run / "niri.1.sock"), Handler)
        server.desktop = self.desktop
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
        clock = types.SimpleNamespace(sleep=self.desktop.sleep, clock_gettime=lambda _: self.desktop.clock, CLOCK_MONOTONIC=1)
        self.enterContext(mock.patch.object(measure, "time", clock))
        self.enterContext(mock.patch.object(measure, "TRACE", self.desktop.trace))
        self.enterContext(mock.patch.object(measure.subprocess, "Popen", self.desktop.start))
        person = types.SimpleNamespace(pw_uid=1000, pw_gid=1001, pw_dir="/home/ada", pw_name="ada")
        self.enterContext(mock.patch.object(measure.pwd, "getpwnam", {"ada": person}.__getitem__))
        self.pgrep = self.enterContext(mock.patch.object(measure.subprocess, "run"))
        self.pgrep.return_value.stdout = "900\n901\n"

    def session(self):
        """A session as the script finds it, with the folders of the test."""
        session = measure.Session("ada")
        self.assertEqual((session.run, str(session.proc)), ("/run/user/1000", "/proc/900"))
        self.assertEqual(self.pgrep.call_args.args[0], ["pgrep", "-u", "ada", "-x", "makiniri"])
        session.run, session.proc = str(self.desktop.run), self.desktop.proc
        return session

    def test_a_window_is_started_as_the_person(self):
        """With that person's rights and folders, on their screen."""
        self.assertEqual(self.session().open_window(), 50.0)
        ((command, given),) = self.desktop.starts
        self.assertEqual(command[0], "beonux-terminal")
        self.assertEqual((given["user"], given["group"], given["cwd"]), (1000, 1001, "/home/ada"))
        self.assertEqual(given["env"]["WAYLAND_DISPLAY"], "wayland-1")
        self.assertEqual(given["env"]["DBUS_SESSION_BUS_ADDRESS"], f"unix:path={self.desktop.run}/bus")

    def test_a_window_that_never_opens_stops_the_measurement(self):
        """After five seconds, with its number."""
        with (mock.patch.object(measure.subprocess, "Popen"), self.assertRaisesRegex(SystemExit, "Window 3 did not open")):
            self.session().open_window()
        self.assertAlmostEqual(self.desktop.clock, 105, places=1)

    def test_a_picture_is_timed_from_the_action(self):
        """Pictures from before do not count, and without a new one there is no time."""
        session = self.session()
        self.assertEqual(session.picture("OpenOverview"), 16.0)
        self.desktop.draws = False
        self.assertIsNone(session.picture("OpenOverview"))

    def test_a_column_goes_wider_and_back(self):
        """So it has its first width at the end."""
        self.assertEqual(measure.measure_resize(self.session(), 4), [16.0] * 4)
        steps = [given["change"]["AdjustProportion"] for _, given in self.desktop.actions]
        self.assertEqual(steps, [5.0, -5.0, 5.0, -5.0])

    def test_the_rest_counts_time_and_pictures(self):
        """Two ticks in each second are two percent, and nothing is drawn."""
        values = measure.measure_rest(self.session())
        ticks = os.sysconf("SC_CLK_TCK")
        self.assertEqual(values, {"memory_rest": [70.0] * 3, "memory_rest_written": [7.0] * 3,
                                  "cpu_rest_percent": [round(2 / ticks * 100, 2)], "pictures_per_second_at_rest": [0.0]})

    def test_everything_is_measured_and_printed(self):
        """Each time of each run is there, and every window is closed at the end."""
        said = io.StringIO()
        with mock.patch.object(measure, "Session", return_value=self.session()), contextlib.redirect_stdout(said):
            measure.main("ada", runs=2)
        found = json.loads(said.getvalue())
        self.assertEqual((found["runs"], found["unit"]), (2, "ms or MB"))
        results = found["results"]
        self.assertEqual(results["open_window"], [50.0, 50.0])
        for name in ("overview_open", "resize_step", "focus_step", "resize_step_10_windows", "resize_step_50_windows"):
            self.assertEqual(results[name], [16.0, 16.0], name)
        memory = {"memory_rest": 50.0, "memory_10_windows": 150.0, "memory_50_windows": 550.0, "memory_after_closing": 50.0}
        self.assertEqual({name: results[name][0] for name in memory}, memory)
        self.assertEqual(self.desktop.windows, [])
        self.assertEqual((self.desktop.trace / "trace_clock").read_text(), "mono")
        self.assertEqual((self.desktop.trace / "events/virtio_gpu/virtio_gpu_cmd_queue/enable").read_text(), "1")


class TestProgram(unittest.TestCase):
    """The program itself, without a desktop."""

    def test_the_program_needs_the_name_of_a_person(self):
        """Without one it stops before it touches the kernel's trace."""
        done = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True, check=False)
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("name", done.stderr)


if __name__ == "__main__":
    unittest.main()
