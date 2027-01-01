"""Test Calculator, Calendar and Clock on the running image, by keyboard as a person uses them."""
import json
import time

from vm_machine import PATIENCE, Failure, silent_on
from vm_preview import SESSION, WINDOWS

START = "systemd-run --quiet --collect --user --machine=beonux@.host"
# What the top bar asks for.
DAYS = f"{SESSION} beonux-calendar list $(date +%F) $(date +%F)"
# Where Clock keeps its alarms and timers.
ALARMS = "/home/beonux/.local/state/beonux-clock"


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
    # The panel under the clock has that day with its event, what comes next, and a line for a sum. No card is refused.
    machine.run(f"{SESSION} dms ipc call dash open overview | grep -q SUCCESS")
    time.sleep(3 * PATIENCE)
    machine.picture("clock-panel")
    refused = machine.run("journalctl --boot --output=cat | grep 'WARN scene' | grep 'Modules/' || true")
    if refused.strip():
        raise Failure(f"The desktop left out a part of itself: {refused}")
    machine.run(f"{SESSION} dms ipc call dash close | grep -q SUCCESS")
    machine.run("rm -r /home/beonux/.local/share/beonux-calendar")
    # After each sign-in the next card for a task is planned. Without a task there is nothing to say or to keep.
    machine.run(f"{SESSION} systemctl --user is-enabled beonux-calendar.service")
    if said := machine.run(f"{SESSION} beonux-calendar plan 2>&1").strip():
        raise Failure(f"Without a task no card is to be planned: {said}")
    machine.run("test ! -e /home/beonux/.local/share/beonux-calendar")


def expect_opening(machine):
    """Beonux AI offers to open an app that a person names. It opens with Return, and not before."""
    machine.run(f"{SESSION} dms ipc call spotlight openQuery '? open Calculator'")
    time.sleep(3 * PATIENCE)
    machine.picture("ai-opens")
    machine.run(silent_on(WINDOWS, "org.beonux.Calculator"))
    machine.press("ret")
    machine.wait_for("the app that Beonux AI opens", f"{WINDOWS} | grep -q org.beonux.Calculator", 30)
    leave(machine, "beonux-calculator")


def expect_clock(machine):
    """Clock opens on its alarms. A timer that runs out while nobody has it open rings, until Escape."""
    machine.run("test -x /usr/bin/pw-play")
    machine.run(f"{SESSION} systemctl --user is-enabled beonux-clock.service")
    start(machine, "beonux-clock-window --page=alarms", "org.beonux.Clock")
    machine.picture("clock-app")
    leave(machine, "beonux-clock-window")
    machine.run(f"{SESSION} mkdir -p {ALARMS} && printf 'timer %s 60000 runs %s000 chimes %s\\n' "
                f"1 $(($(date +%s) + 20)) Tea 2 $(($(date +%s) + 900)) Eggs > {ALARMS}/clock.txt")
    machine.run(f"chown -R beonux: {ALARMS} && {SESSION} beonux-clock plan")
    machine.wait_for("the timer that rings", f"{WINDOWS} | grep -q org.beonux.Clock", 60)
    time.sleep(3 * PATIENCE)
    machine.picture("clock-rings")
    # It must go on ringing, and the second timer must be planned: once the plan stopped the program that rang.
    machine.run("pgrep -f '[b]eonux-clock-window'")
    machine.run(f"{SESSION} systemctl --user list-timers --no-legend | grep -q beonux-clock-next")
    machine.press("esc")
    machine.wait_for("the end of the ringing", "! pgrep -f '[b]eonux-clock-window'", 15)
    machine.run(f"rm -r {ALARMS}")


def expect_daily_apps(machine):
    """All three apps, one after the other, and one of them on request."""
    expect_opening(machine)
    expect_calculator(machine)
    expect_calendar(machine)
    expect_clock(machine)
