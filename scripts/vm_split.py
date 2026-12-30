"""Where the time goes from the start of an app to its first picture on the screen.

Runs once on the test computer, as root. The steps, in ms from the start of the program:
connected (it is loaded and talks to the window manager), asked (its toolkit is ready and asks for a window),
first_buffer (the window is built and drawn), shown (the window manager has put it on the screen).
listed is the moment at which the window manager names the window, which is what the other table measures.
"""
import base64

SPLIT = r'''
import glob, json, os, pwd, re, signal, socket, subprocess, time
from pathlib import Path

APPS = {"terminal": ["beonux-terminal"], "settings": ["beonux-system-settings"], "preview": ["beonux-preview"],
        "files": ["nautilus", "--new-window"]}
PARTS = ("connected", "asked", "first_buffer", "shown")
HOUR = 3600 * 10**6


def parts(log, start):
    """Milliseconds from `start` (microseconds of the wall clock) to each step in a WAYLAND_DEBUG log.

    libwayland writes the time of the day, [04:36:01.010000]. Only the time within the hour is read, so a time zone does no harm.
    """
    found, surface, waiting, armed, buffer = {}, None, None, None, False
    for line in log.splitlines():
        at = re.match(r"\S*?\[\d\d:(\d\d):(\d\d)\.(\d{6})\]", line)
        if not at:
            continue
        now = (((int(at[1]) * 60 + int(at[2])) * 10**6 + int(at[3]) - start) % HOUR) / 1000
        found.setdefault("connected", now)
        if made := re.search(r"get_xdg_surface\(new id xdg_surface[#@]\d+, (wl_surface[#@]\d+)", line):
            surface = surface or made[1]
        if "get_toplevel(" in line:
            found.setdefault("asked", now)
        if not surface:
            continue
        if f"{surface}.attach(wl_buffer" in line:
            buffer = True
        if made := re.search(re.escape(surface) + r"\.frame\(new id (wl_callback[#@]\d+)", line):
            waiting = made[1]
        if f"{surface}.commit(" in line and buffer:
            found.setdefault("first_buffer", now)
            armed = armed or waiting
        if armed and "->" not in line and f"{armed}.done(" in line:
            found["shown"] = now
            break
    return [round(found[p], 1) if p in found else None for p in PARTS]


class Desk:
    """The session of the person who is signed in."""

    def __init__(self, name):
        self.user = pwd.getpwnam(name)
        self.run = f"/run/user/{self.user.pw_uid}"
        said = subprocess.run(["systemctl", "--user", f"--machine={name}@.host", "show-environment"],
                              capture_output=True, text=True, check=True).stdout
        self.env = dict(line.split("=", 1) for line in said.splitlines() if "=" in line and "=$'" not in line)

    def windows(self):
        """How many windows the window manager lists."""
        with socket.socket(socket.AF_UNIX) as line:
            line.connect(glob.glob(f"{self.run}/makiniri.*.sock")[0])
            line.sendall(b'"Windows"\n')
            return len(json.loads(line.makefile().readline())["Ok"]["Windows"])

    def until(self, count, seconds=10):
        """The moment at which there are this many windows, looked up every 2 ms."""
        end = time.monotonic() + seconds
        while self.windows() != count:
            if time.monotonic() > end:
                return None
            time.sleep(0.002)
        return time.monotonic()

    def open(self, words, **more):
        """Start one app, and return the time of each part in ms, then end it."""
        have, log = self.windows(), Path("/run/split.log")
        with log.open("wb") as errors:
            wall, start = time.clock_gettime_ns(time.CLOCK_REALTIME) // 1000, time.monotonic()
            app = subprocess.Popen(words, env=self.env | {"WAYLAND_DEBUG": "1"} | more, user=self.user.pw_uid,
                                   group=self.user.pw_gid, extra_groups=[], cwd=self.user.pw_dir,
                                   stdin=subprocess.DEVNULL, stdout=errors, stderr=errors, start_new_session=True)
        listed = self.until(have + 1)
        time.sleep(0.8)
        os.killpg(app.pid, signal.SIGTERM)
        app.wait(5)
        self.until(have)
        time.sleep(0.3)
        return [listed and round((listed - start) * 1000, 1), *parts(log.read_text(errors="replace"), wall)]


def apps(desk):
    """Each app once with nothing in the file cache, then twice with it. Settings also with two other renderers."""
    print("app", "how", "listed", *PARTS)
    for name, words in APPS.items():
        subprocess.run(["sync"], check=True)
        Path("/proc/sys/vm/drop_caches").write_text("3")
        for run in ("cold", "warm", "warm"):
            print(name, run, *desk.open(words), flush=True)
    for renderer in ("gl", "cairo"):
        for _ in range(2):
            print("settings", renderer, *desk.open(APPS["settings"], GSK_RENDERER=renderer), flush=True)


if __name__ == "__main__":
    apps(Desk("beonux"))
'''


def split(machine):
    """Keep the table as start-parts."""
    code = base64.b64encode(SPLIT.encode()).decode()
    said = machine.run(f"python3 -c \"$(echo {code} | base64 -d)\"", 150)
    (machine.results / "start-parts").write_text(said + "\n", encoding="utf-8")
