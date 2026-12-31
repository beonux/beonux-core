"""Windows on the running image that a person reaches with the keyboard: the text editor, and two screens."""
import json
import time

from vm_agent import expect_agent
from vm_daily import expect_daily_apps
from vm_guard import expect_guard
from vm_machine import PATIENCE, Failure, silent_on
from vm_music import expect_music
from vm_preview import rows
from vm_times import SESSION
from vm_video import expect_video

GO, TAKE = ("meta_l", "alt"), ("meta_l", "ctrl", "alt")
FIRST, SECOND = "Virtual-1", "Virtual-2"
NOTE = "/home/beonux/note.txt"
# Where System Settings keeps what a person chose for the displays.
CHOICE = "/home/beonux/.config/niri/beonux/displays.kdl"


def tell(machine, *words):
    """Ask the window manager, and return what it says as it is written."""
    return machine.run(f"{SESSION} niri msg {' '.join(map(str, words))}")


def expect_editor(machine):
    """Undo undoes and Save saves in the editor that the launcher opens. Undo once stopped it for good."""
    machine.run(f"echo one | runuser -u beonux -- tee {NOTE}")
    machine.run(f"systemd-run --quiet --collect --user --machine=beonux@.host beonux-terminal --class org.beonux.Terminal.Editor -e nvim {NOTE}")
    machine.wait_for("the editor", f"{SESSION} niri msg --json windows | grep -q '\"org.beonux.Terminal.Editor\"'", 30)
    time.sleep(2 * PATIENCE)
    for keys, text in ((("i", "x", "s"), "xone"), (("z", "s"), "one")):
        for key in keys:
            machine.press(*(("meta_l", key) if key in "sz" else (key,)))
            time.sleep(PATIENCE / 2)
        machine.wait_for(f"the text {text!r} in the file", f"grep -qx {text} {NOTE}", 10)
    machine.run(silent_on("ps -o stat= -C nvim", "T"))
    machine.press("meta_l", "a")
    machine.press("meta_l", "c")
    machine.wait_for("the copied text", f"{SESSION} wl-paste --no-newline | grep -qx one", 10)
    machine.screenshot("editor")
    machine.run(f"pkill -x nvim && rm {NOTE}")
    machine.wait_for("the end of the editor", silent_on(f"{SESSION} niri msg --json windows", '"org.beonux.Terminal.Editor"'), 10)


def places(machine):
    """Each window's screen, its place in the row and its width."""
    screens = {space["id"]: space["output"] for space in json.loads(tell(machine, "--json workspaces"))}
    return {window["id"]: (screens[window["workspace_id"]], window["layout"]["pos_in_scrolling_layout"][0],
                           round(window["layout"]["tile_size"][0]))
            for window in json.loads(tell(machine, "--json windows"))}


def in_use(machine):
    """The window that hears the keys."""
    return next((window["id"] for window in json.loads(tell(machine, "--json windows")) if window["is_focused"]), None)


def row(found, left=FIRST):
    """The windows from the left end of the left screen to the right end of the right one."""
    return sorted(found, key=lambda window: (found[window][0] != left, found[window][1]))


def walk(machine, keys, start, expected, what):
    """Press each key from this window on, and compare where a person is after it."""
    tell(machine, "action focus-window --id", start)
    seen = []
    for key in keys:
        machine.press(*GO, key)
        time.sleep(PATIENCE)
        seen.append(in_use(machine))
    if seen != expected:
        raise Failure(f"{what}: from window {start} the keys {' '.join(keys)} went to {seen}, not to {expected}")


def expect_way(machine, what, left=FIRST):
    """The arrows go through both rows and stop at the ends. No window moves or changes its width."""
    before = places(machine)
    a, b, c, d = row(before, left)
    walk(machine, ["right"] * 4, a, [b, c, d, d], what)
    walk(machine, ["left"] * 4, d, [c, b, a, a], what)
    if places(machine) != before:
        raise Failure(f"{what}: the windows were at {before} and are at {places(machine)}")


def expect_taken(machine):
    """With Control the window goes along to the other screen, and comes back."""
    before = places(machine)
    window = row(before)[1]
    tell(machine, "action focus-window --id", window)
    for key, screen in (("right", SECOND), ("left", FIRST)):
        machine.press(*TAKE, key)
        time.sleep(PATIENCE)
        now = places(machine)
        if now[window][0] != screen or in_use(machine) != window or len(now) != len(before):
            raise Failure(f"With Control, window {window} should be in use on {screen}: {now}")


def expect_one_screen(machine):
    """Without the second screen the arrows stay on the first one. When it is back, so are its windows."""
    before = places(machine)
    a, b, *others = row(before)
    tell(machine, "output", SECOND, "off")
    time.sleep(2 * PATIENCE)
    now = places(machine)
    if {place[0] for place in now.values()} != {FIRST} or now.keys() != before.keys():
        raise Failure(f"One screen is off, and the windows are at {now}")
    walk(machine, ["right", "right", "left"], a, [b, b, a], "One screen")
    machine.screenshot("one-screen")
    tell(machine, "output", SECOND, "on")
    time.sleep(2 * PATIENCE)
    now = places(machine)
    if [now[window] for window in (a, b, *others)] != [before[window] for window in (a, b, *others)]:
        raise Failure(f"The second screen is back, but the windows are at {now}, not at {before}")


def expect_left(machine):
    """The second screen far to the left: no gap stays, which would hold the mouse, and the arrows go the other way round."""
    tell(machine, "output", SECOND, "position set -5000 0")
    time.sleep(2 * PATIENCE)
    found = {name: each["logical"] for name, each in json.loads(tell(machine, "--json outputs")).items()}
    if found[SECOND]["x"] + found[SECOND]["width"] != found[FIRST]["x"]:
        raise Failure(f"The second screen should end where the first one starts: {found}")
    expect_way(machine, "The second screen on the left", SECOND)
    machine.screenshot("left", 1)


def rows_apart(machine, apart):
    """Turn "One row across both screens" off or on, as System Settings does. It counts at once."""
    line = "layout { row-across-screens false; }" if apart else ""
    machine.run(f"runuser -u beonux -- mkdir -p {CHOICE.rpartition('/')[0]}; echo '{line}' | runuser -u beonux -- tee {CHOICE}")
    time.sleep(2 * PATIENCE)


def expect_one_row(machine):
    """What a new account has: the arrows bring one row along through both screens, and no window is lost or resized."""
    before = places(machine)
    a, b, c, d = row(before)
    rows_apart(machine, False)
    walk(machine, ["right"] * 4, a, [b, c, d, d], "One row")
    last = places(machine)
    machine.screenshot("one-row", 0)
    machine.screenshot("one-row-beside", 1)
    walk(machine, ["left"] * 4, d, [c, b, a, a], "One row")
    first = places(machine)
    if last[d][0] != SECOND or first[a][0] != FIRST:
        raise Failure(f"The row should end on {SECOND} and begin on {FIRST}: {last}, then {first}")
    if any({key: place[2] for key, place in now.items()} != {key: place[2] for key, place in before.items()} for now in (last, first)):
        raise Failure(f"The row changed a window: {before}, then {last} and {first}")
    rows_apart(machine, True)
    if places(machine).keys() != before.keys():
        raise Failure(f"With a row for each screen again, the windows are {places(machine)}, not {before}")


def expect_noticed(machine):
    """Plug in the second screen while the page Displays is open. The page shows it, and where it stands, without being opened again."""
    window = f"{SESSION} niri msg --json windows | grep -q org.beonux.Settings"
    machine.run("systemd-run --quiet --collect --user --machine=beonux@.host beonux-system-settings displays")
    machine.wait_for("the page Displays", window, 30)
    time.sleep(3 * PATIENCE)
    machine.screenshot("displays-one")
    machine.plug_in(1)
    time.sleep(3 * PATIENCE)
    machine.screenshot("displays-two")
    one, two = (rows((machine.results / f"displays-{name}.png").read_bytes())[0] for name in ("one", "two"))
    # Two more settings move everything below them. The clock and the bar are only a few rows of the picture.
    changed = sum(before != after for before, after in zip(one, two))
    if changed < len(one) / 5:
        raise Failure(f"The page Displays did not notice the second screen: {changed} of {len(one)} rows changed")
    tell(machine, "action close-window")
    machine.wait_for("the end of System Settings", f"! {window}", 10)


def expect_screens(machine):
    """Two windows on each of two screens, as with a laptop and a display that is plugged in beside it. Then an agent asks to see them, and two films play."""
    expect_noticed(machine)
    found = json.loads(tell(machine, "--json outputs"))
    if sorted(found) != [FIRST, SECOND]:
        raise Failure(f"The computer has two screens, and the window manager {sorted(found)}")
    rows_apart(machine, True)
    for number, screen in enumerate((FIRST, FIRST, SECOND, SECOND), 1):
        tell(machine, "action focus-monitor", screen)
        machine.run(f"systemd-run --quiet --collect --user --machine=beonux@.host beonux-terminal --class org.beonux.Terminal.Screen{number}")
        machine.wait_for(f"window {number}", f"{SESSION} niri msg --json windows | grep -q '\"org.beonux.Terminal.Screen{number}\"'", 30)
        time.sleep(PATIENCE)
    if [place[0] for _, place in sorted(places(machine).items())] != [FIRST, FIRST, SECOND, SECOND]:
        raise Failure(f"A window opens on the screen in use, but they are at {places(machine)}")
    for which in (0, 1):
        machine.screenshot(f"screen-{which + 1}", which)
    expect_way(machine, "Two screens")
    expect_taken(machine)
    expect_one_screen(machine)
    expect_one_row(machine)
    for wish in ("mode 1024x768", "scale 1.5"):
        tell(machine, "output", SECOND, wish)
        time.sleep(2 * PATIENCE)
        expect_way(machine, f"The second screen with {wish}")
    expect_left(machine)
    # The pictures of an agent and of a film are taken on the first screen, so their windows have to open there.
    tell(machine, "action focus-monitor", FIRST)
    expect_agent(machine)
    expect_guard(machine)
    expect_video(machine)
    expect_music(machine)
    expect_daily_apps(machine)
