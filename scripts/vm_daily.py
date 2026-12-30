"""Test Calculator and Calendar on the running image, by keyboard as a person uses them."""
import json
import time

from vm_machine import PATIENCE, Failure, silent_on
from vm_preview import SESSION, WINDOWS

START = "systemd-run --quiet --collect --user --machine=beonux@.host"
# What the top bar asks for.
DAYS = f"{SESSION} beonux-calendar list $(date +%F) $(date +%F)"


def start(machine, name, app):
    """Open an app and wait for its window."""
    machine.run(f"{START} {name}")
    machine.wait_for(f"the window of {name}", f"{WINDOWS} | grep -q {app}", 30)


def leave(machine, name):
    """Close it by keyboard. Nothing of it stays behind."""
    machine.press("ctrl", "w")
    machine.wait_for(f"the end of {name}", f"! pgrep -f '[{name[0]}]{name[1:]}'", 15)


def expect_calculator(machine):
    """A sum is typed, and its answer can be taken into another app."""
    start(machine, "beonux-calculator", "org.beonux.Calculator")
    machine.picture("calculator-empty")
    machine.type("120-7")
    machine.picture("calculator")
    machine.press("ctrl", "shift", "c")
    machine.wait_for("the answer on the clipboard", f"{SESSION} wl-paste --no-newline | grep -qx 113", 10)
    leave(machine, "beonux-calculator")


def expect_calendar(machine):
    """A new event is written, seen, and told to the top bar. Only its owner can read the file."""
    start(machine, "beonux-calendar", "org.beonux.Calendar")
    machine.picture("calendar-empty")
    machine.press("ctrl", "n")
    machine.picture("calendar-new")
    machine.type("lunch")
    machine.wait_for("the event in the list", f"{DAYS} | grep -q lunch", 10)
    machine.picture("calendar")
    said = json.loads(machine.run(DAYS))
    if [event["title"] for event in said] != ["lunch"]:
        raise Failure(f"One lunch should be there: {said}")
    machine.run("test $(stat --format=%a /home/beonux/.local/share/beonux-calendar/calendar.ics) = 600")
    leave(machine, "beonux-calendar")
    # The panel under the clock has that day with its event, and a line for a sum.
    machine.run(f"{SESSION} dms ipc call dash open overview | grep -q SUCCESS")
    time.sleep(3 * PATIENCE)
    machine.picture("clock-panel")
    machine.run(f"{SESSION} dms ipc call dash close | grep -q SUCCESS")
    machine.run("rm -r /home/beonux/.local/share/beonux-calendar")


def expect_opening(machine):
    """Beonux AI offers to open an app that a person names. It opens with Return, and not before."""
    machine.run(f"{SESSION} dms ipc call spotlight openQuery '? open Calculator'")
    time.sleep(3 * PATIENCE)
    machine.picture("ai-opens")
    machine.run(silent_on(WINDOWS, "org.beonux.Calculator"))
    machine.press("ret")
    machine.wait_for("the app that Beonux AI opens", f"{WINDOWS} | grep -q org.beonux.Calculator", 30)
    leave(machine, "beonux-calculator")


def expect_daily_apps(machine):
    """Both apps, one after the other, and one of them on request."""
    expect_opening(machine)
    expect_calculator(machine)
    expect_calendar(machine)
