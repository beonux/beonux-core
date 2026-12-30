"""Five starts in a row, and how long each part of them takes. A table, without a limit: nothing here stops a build."""
import base64
import re
import statistics
import time

from vm_machine import PATIENCE, Failure
from vm_split import split
from vm_times import SESSION, drawn, restart, sign_in, until

STARTS = 5
PASSWORD = "correcthorse"
# What systemd says about the time before the sign-in screen.
PARTS = ("firmware", "loader", "kernel", "initrd", "userspace")
# A virtual computer may not tell these two.
MAY_BE_UNKNOWN = {"firmware", "loader"}
APPS = {
    "Settings": ("beonux-system-settings", "org.beonux.Settings"),
    "Preview": ("beonux-preview", "org.beonux.Preview"),
    "Files": ("nautilus --new-window", "org.gnome.Nautilus"),
    "Terminal": ("kitty", "kitty"),
}
WAITS = "Terminal, while one waits unseen"
# A new window of the program that waits already.
ANOTHER = ("kitty -1", "kitty")

# From the moment at which the kernel hears Return to the start of the program, and to its window, in milliseconds.
# Nothing of the test runs in between: this program sleeps until the key comes, and then until the window manager speaks.
CLOCK = """
import glob, json, os, select, socket, struct, time
way = socket.socket(socket.AF_UNIX)
way.connect(glob.glob("/run/user/1000/makiniri.*.sock")[0])
way.sendall(b'"EventStream"\\n')
said, known, pressed = way.makefile(), None, None
keys = [os.open(path, os.O_RDONLY) for path in glob.glob("/dev/input/event*")]
def windows():
    for line in said:
        event = json.loads(line)
        yield from event.get("WindowsChanged", {}).get("windows", [])
        if "WindowOpenedOrChanged" in event:
            yield event["WindowOpenedOrChanged"]["window"]
        if "WindowsChanged" in event:
            yield None
stream = windows()
known = {window["id"] for window in iter(lambda: next(stream), None)}
open("/run/beonux-clock-ready", "w").close()
while pressed is None:
    for key in select.select(keys, [], [])[0]:
        for second, micro, kind, code, value in struct.iter_unpack("llHHi", os.read(key, 24 * 64)):
            if (kind, code, value) == (1, 28, 1):
                pressed = second + micro / 1e6
window = next(window for window in stream if window and window["id"] not in known)
shown = time.time()
begun = int(open(f"/proc/{window['pid']}/stat").read().rpartition(")")[2].split()[19]) / os.sysconf("SC_CLK_TCK")
begun += time.time() - time.clock_gettime(time.CLOCK_BOOTTIME)
with open("/run/beonux-clock.new", "w") as file:
    print(round((begun - pressed) * 1000), round((shown - pressed) * 1000), file=file)
os.rename("/run/beonux-clock.new", "/run/beonux-clock")
"""


def seconds(text):
    """The seconds in words such as `1min 2.345s` or `512ms`."""
    units = {"min": 60, "s": 1, "ms": 0.001}
    return sum(float(number) * units[unit] for number, unit in re.findall(r"([\d.]+)(min|ms|s)", text))


def parts_of(said):
    """The parts of a start in the answer of systemd-analyze."""
    found = {name: seconds(time) for time, name in re.findall(r"((?:[\d.]+(?:min|ms|s) ?)+)\((\w+)\)", said)}
    if missing := set(PARTS) - MAY_BE_UNKNOWN - found.keys():
        raise Failure(f"systemd does not say how long this took: {', '.join(sorted(missing))}\n{said}")
    return {f"systemd: {name}": found.get(name, 0.0) for name in PARTS}


def app_time(machine, name):
    """How long an app takes from its command to its window, measured inside the system, and close it again."""
    command, window = ANOTHER if name == WAITS else APPS[name]
    look = f"niri msg --json windows | grep -q {window}"
    script = (f"begin=$(date +%s%N); {command} >/dev/null 2>&1 & until {look}; do sleep 0.01; done; "
              f"echo $(( ($(date +%s%N) - begin) / 1000000 )); niri msg action close-window; while {look}; do sleep 0.05; done")
    return int(machine.run(f"{SESSION} timeout 60 bash -c '{script}'", 70).split()[0]) / 1000


def launcher_time(machine, which):
    """What a person waits for after Return in the launcher: until the program starts, and until its window."""
    code = base64.b64encode(CLOCK.encode()).decode()
    machine.run("rm -f /run/beonux-clock /run/beonux-clock-ready")
    machine.run(f"systemd-run --quiet --collect python3 -c \"$(echo {code} | base64 -d)\"")
    machine.wait_for("the clock", "test -e /run/beonux-clock-ready", 10)
    machine.press("meta_l", "spc")
    time.sleep(2 * PATIENCE)
    machine.type("kitty")
    machine.wait_for("the window", "test -e /run/beonux-clock", 30)
    begun, shown = (int(number) / 1000 for number in machine.run("cat /run/beonux-clock").split())
    machine.run(f"{SESSION} niri msg action close-window")
    time.sleep(2 * PATIENCE)
    return {f"Launcher, {which}: from Return to the program": begun, f"Launcher, {which}: from Return to the window": shown}


def waiting(machine):
    """What a terminal costs that waits unseen, in MB, and how fast the next window opens from it."""
    machine.run(f"{SESSION} systemd-run --user --quiet --unit=beonux-waiting-terminal kitty -1 --start-as=hidden")
    time.sleep(5 * PATIENCE)
    group = f"$({SESSION} systemctl --user show -P ControlGroup beonux-waiting-terminal)"
    pids = f"cat /sys/fs/cgroup{group}/cgroup.procs"
    memory = machine.run(f"for p in $({pids}); do sed -n 's/^Pss: *//p' /proc/$p/smaps_rollup; done")
    cost = sum(int(line.split()[0]) for line in memory.splitlines()) / 1024
    return {"MB of a terminal that waits unseen": cost, f"{WAITS}, opened": app_time(machine, WAITS), f"{WAITS}, opened again": app_time(machine, WAITS)}


def one_start(machine, first):
    """The times of one start. The first one after switching on has no restart before it."""
    times = {} if first else {"from the restart to the sign-in screen": restart(machine, "a restart")}
    until(machine, drawn("greeter"))
    machine.wait_for("the end of the start", "systemctl is-system-running | grep -qE 'running|degraded'", 60)
    times |= parts_of(machine.run("systemd-analyze time"))
    times["from the password to the desktop"] = sign_in(machine, PASSWORD)
    # What starts with the desktop has had its turn, so that the apps are measured alone.
    time.sleep(10 * PATIENCE)
    times |= launcher_time(machine, "first") | launcher_time(machine, "again")
    for name in APPS:
        times[f"{name}, opened"] = app_time(machine, name)
        times[f"{name}, opened again"] = app_time(machine, name)
    return times | waiting(machine)


def table(starts):
    """One line for each time: every start, then the one in the middle."""
    names = dict.fromkeys(name for start in starts for name in start)
    lines = ["\t".join(["seconds", *(f"start {number}" for number in range(1, len(starts) + 1)), "median"])]
    for name in names:
        taken = [start.get(name) for start in starts]
        middle = statistics.median(value for value in taken if value is not None)
        lines.append("\t".join([name, *("" if value is None else f"{value:.2f}" for value in taken), f"{middle:.2f}"]))
    return "\n".join(lines)


def slowest(machine, file):
    """Which parts of this start took the longest, and the chain in which each one waited for the next."""
    said = machine.run("systemd-analyze blame --no-pager | grep -v '[.]device$' | sed -n 1,25p; systemd-analyze critical-chain --no-pager")
    (machine.results / file).write_text(said + "\n", encoding="utf-8")


def five_starts(machine, _release):
    """Five starts, each with a sign-in and four apps. The table is kept as starts.tsv."""
    machine.start()
    # The account is made during the first start, before this screen.
    machine.wait_for("the login screen", "systemctl is-active -q greetd")
    # Some work is done only after an installation or an update. It shows here and in no later start.
    machine.wait_for("the end of the first start", "systemctl is-system-running | grep -qE 'running|degraded'", 60)
    slowest(machine, "first-start")
    machine.run(f"echo beonux:{PASSWORD} | chpasswd")
    starts = [one_start(machine, number == 0) for number in range(STARTS)]
    slowest(machine, "last-start")
    said = table(starts)
    print(said)
    (machine.results / "starts.tsv").write_text(said + "\n", encoding="utf-8")
    split(machine)
