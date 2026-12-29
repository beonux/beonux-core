"""Five starts in a row, and how long each part of them takes. A table, without a limit: nothing here stops a build."""
import re
import statistics
import time

from vm_machine import PATIENCE
from vm_times import SESSION, drawn, open_app, restart, sign_in, until

STARTS = 5
PASSWORD = "correcthorse"
# What systemd says about the time before the sign-in screen.
PARTS = ("firmware", "loader", "kernel", "initrd", "userspace")
APPS = {
    "Settings": ("beonux-system-settings", "org.beonux.Settings"),
    "Preview": ("beonux-preview", "org.beonux.Preview"),
    "Files": ("nautilus --new-window", "org.gnome.Nautilus"),
    "Terminal": ("kitty", "kitty"),
}
WAITS = "Terminal, while one waits unseen"
# A new window of the program that waits already.
ANOTHER = ("kitty -1", "kitty")


def seconds(text):
    """The seconds in words such as `1min 2.345s` or `512ms`."""
    units = {"min": 60, "s": 1, "ms": 0.001}
    return sum(float(number) * units[unit] for number, unit in re.findall(r"([\d.]+)(min|ms|s)", text))


def parts_of(said):
    """The parts of a start in the answer of systemd-analyze."""
    found = {name: seconds(time) for time, name in re.findall(r"((?:[\d.]+(?:min|ms|s) ?)+)\((\w+)\)", said)}
    return {f"systemd: {name}": found.get(name, 0.0) for name in PARTS}


def app_time(machine, name):
    """How long an app takes from its command to its window, measured inside the system, and close it again."""
    command, window = ANOTHER if name == WAITS else APPS[name]
    look = f"niri msg --json windows | grep -q {window}"
    script = (f"begin=$(date +%s%N); {command} >/dev/null 2>&1 & until {look}; do sleep 0.01; done; "
              f"echo $(( ($(date +%s%N) - begin) / 1000000 )); niri msg action close-window; while {look}; do sleep 0.05; done")
    return int(machine.run(f"{SESSION} timeout 60 bash -c '{script}'", 70).split()[0]) / 1000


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
    times["from Return in the launcher to the terminal"] = open_app(machine)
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


def five_starts(machine, _release):
    """Five starts, each with a sign-in and four apps. The table is kept as starts.tsv."""
    machine.start()
    # The account is made during the first start, before this screen.
    machine.wait_for("the login screen", "systemctl is-active -q greetd")
    machine.run(f"echo beonux:{PASSWORD} | chpasswd")
    starts = [one_start(machine, number == 0) for number in range(STARTS)]
    said = table(starts)
    print(said)
    (machine.results / "starts.tsv").write_text(said + "\n", encoding="utf-8")
