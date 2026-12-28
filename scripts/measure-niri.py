#!/usr/bin/env python3
"""Time what a person sees of the window manager, and read its memory.

Run as root in the image, with nothing else running, after mounting tracefs:
measure-niri.py USER > result.json

A picture is a flush of the virtual graphics card, written down by the kernel on
the same clock as the action. Each time runs from just before the action to the
first flush after it. The values are those of every run, not averages.
"""
import glob
import json
import os
import pwd
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

TRACE = Path("/sys/kernel/tracing")
# The command that shows a finished picture: VIRTIO_GPU_CMD_RESOURCE_FLUSH.
FLUSH = re.compile(r" (\d+\.\d+): virtio_gpu_cmd_queue: .*type=0x104 ")
TEST_WINDOW = ("kitty", "--single-instance", "-o", "cursor_blink_interval=0", "-o", "confirm_os_window_close=0")
MEMORY = {"": "Rss", "_written": "Private_Dirty"}
SETTLE, WATCH = 0.7, 0.9


def flushes(trace, after):
    """Return the times of the pictures in a trace, those after a moment."""
    return [at for at in map(float, FLUSH.findall(trace)) if at > after]


def megabytes(smaps, name):
    """Return one value of a smaps_rollup file."""
    return round(int(re.search(rf"^{name}:\s+(\d+)", smaps, re.MULTILINE)[1]) / 1024, 1)


def cpu_ticks(stat):
    """Return the time a program has used. Its name may hold spaces and brackets."""
    return sum(map(int, stat.rsplit(")", 1)[1].split()[11:13]))


def now():
    """Return the time on the clock of the trace."""
    return time.clock_gettime(time.CLOCK_MONOTONIC)


class Session:
    """The desktop of one person who is signed in."""

    def __init__(self, name):
        """Find the session of this person."""
        self.user = pwd.getpwnam(name)
        self.run = f"/run/user/{self.user.pw_uid}"
        found = subprocess.run(["pgrep", "-u", name, "-x", "makiniri"], capture_output=True, text=True, check=True)
        self.proc = Path("/proc") / found.stdout.split()[0]

    def ask(self, request):
        """Send one request to niri and return its answer."""
        with socket.socket(socket.AF_UNIX) as line:
            line.connect(glob.glob(f"{self.run}/niri.*.sock")[0])
            line.sendall((json.dumps(request) + "\n").encode())
            return json.loads(line.makefile().readline())

    def act(self, name, **arguments):
        """Let niri do something."""
        self.ask({"Action": {name: arguments}})

    def windows(self):
        """Return the windows that are open."""
        return self.ask("Windows")["Ok"]["Windows"]

    def start_window(self):
        """Open one more test window, as the person would."""
        display = min(glob.glob(f"{self.run}/wayland-[0-9]"))
        env = {"XDG_RUNTIME_DIR": self.run, "HOME": self.user.pw_dir, "USER": self.user.pw_name, "PATH": "/usr/bin",
               "LANG": "C.UTF-8", "DBUS_SESSION_BUS_ADDRESS": f"unix:path={self.run}/bus",
               "WAYLAND_DISPLAY": os.path.basename(display)}
        subprocess.Popen(TEST_WINDOW, env=env, user=self.user.pw_uid, group=self.user.pw_gid, cwd=self.user.pw_dir,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

    def open_window(self):
        """Return the milliseconds until niri knows one more window."""
        have, start = len(self.windows()), now()
        self.start_window()
        while len(self.windows()) == have:
            if now() - start > 5:
                raise SystemExit(f"Window {have + 1} did not open")
            time.sleep(0.002)
        return round((now() - start) * 1000, 2)

    def open_until(self, count):
        """Open test windows until there are this many."""
        while len(self.windows()) < count:
            self.open_window()
        time.sleep(3)

    def close_all(self):
        """Close every window."""
        for window in self.windows():
            self.act("CloseWindow", id=window["id"])
        time.sleep(1.5)

    def picture(self, name, **arguments):
        """Return the milliseconds from an action to the first picture after it, or nothing."""
        time.sleep(SETTLE)
        (TRACE / "trace").write_text("")
        start = now()
        self.act(name, **arguments)
        time.sleep(WATCH)
        found = flushes((TRACE / "trace").read_text(), start)
        return round((found[0] - start) * 1000, 2) if found else None


def measure_memory(session, name):
    """Read the memory three times."""
    values = {f"{name}{ending}": [] for ending in MEMORY}
    for _ in range(3):
        smaps = (session.proc / "smaps_rollup").read_text()
        for ending, kind in MEMORY.items():
            values[f"{name}{ending}"].append(megabytes(smaps, kind))
        time.sleep(2)
    return values


def measure_rest(session, seconds=20):
    """Measure a desktop that nobody touches."""
    values = measure_memory(session, "memory_rest")
    (TRACE / "trace").write_text("")
    start, before = now(), cpu_ticks((session.proc / "stat").read_text())
    time.sleep(seconds)
    used = cpu_ticks((session.proc / "stat").read_text()) - before
    values["cpu_rest_percent"] = [round(used / os.sysconf("SC_CLK_TCK") / seconds * 100, 2)]
    values["pictures_per_second_at_rest"] = [len(flushes((TRACE / "trace").read_text(), start)) / seconds]
    return values


def measure_resize(session, runs):
    """Make a column wider and narrower in turn."""
    return [session.picture("SetColumnWidth", change={"AdjustProportion": 5.0 if run % 2 == 0 else -5.0})
            for run in range(runs)]


def measure_actions(session, runs):
    """Time what people do with a few windows."""
    session.open_until(1)
    values = {"open_window": [], "overview_open": []}
    for _ in range(runs):
        values["open_window"].append(session.open_window())
        time.sleep(0.8)
    session.close_all()
    session.open_until(3)
    for _ in range(runs):
        values["overview_open"].append(session.picture("OpenOverview"))
        session.act("CloseOverview")
        time.sleep(0.6)
    values["resize_step"] = measure_resize(session, runs)
    values["focus_step"] = [session.picture(("FocusColumnLeft", "FocusColumnRight")[run % 2]) for run in range(runs)]
    return values


def main(name, runs=10):
    """Measure everything and print it."""
    (TRACE / "trace_clock").write_text("mono")
    (TRACE / "events/virtio_gpu/virtio_gpu_cmd_queue/enable").write_text("1")
    session = Session(name)
    session.close_all()
    values = measure_rest(session) | measure_actions(session, runs)
    for count in (10, 50):
        session.open_until(count)
        values |= measure_memory(session, f"memory_{count}_windows")
        values[f"resize_step_{count}_windows"] = measure_resize(session, runs)
    session.close_all()
    values |= measure_memory(session, "memory_after_closing")
    print(json.dumps({"runs": runs, "unit": "ms or MB", "results": values}))


if __name__ == "__main__":
    main(*sys.argv[1:])
