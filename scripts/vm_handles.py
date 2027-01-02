"""Press the handles of two visible windows with a mouse and a virtual touchscreen."""
import json
import time

from vm_desktop import pill_command
from vm_machine import PATIENCE, Failure
from vm_pictures import share_the_screen
from vm_preview import WINDOWS, wait_for_windows
from vm_settings import SESSION

OUTPUTS = f"{SESSION} niri msg --json outputs"
TERMINAL = "org.beonux.Terminal.Handle"
TOUCHSCREEN = ('for path in /dev/input/event*; do '
               'udevadm info -q property -n "$path" | grep -qx ID_INPUT_TOUCHSCREEN=1 && exit 0; done; exit 1')


def handle_position(window, display):
    """Return the handle centre, seven logical points below the top of the window, in thousandths of the output."""
    layout = window["layout"]
    left, top = layout["tile_pos_in_workspace_view"]
    x, y = layout["window_offset_in_tile"]
    wide, _ = layout["window_size"]
    across, down = left + x + wide / 2, top + y + 7
    if not (0 < across < display["width"] and 0 < down < display["height"]):
        raise Failure(f"The handle of window {window['id']} is outside the display at {across}, {down}")
    return round(across * 1000 / display["width"]), round(down * 1000 / display["height"])


def tap(machine, x, y):
    """Send a single direct contact on slot zero, followed by its release."""
    def contact(kind, axis="x", value=0, tracking_id=1):
        """QEMU requires slot, tracking ID and axis fields for every kind of multitouch event."""
        return {"type": "mtt", "data": {"type": kind, "slot": 0, "tracking-id": tracking_id, "axis": axis, "value": value}}

    def touch(down):
        """The first contact sets BTN_TOUCH, and the last release clears it."""
        return {"type": "btn", "data": {"button": "touch", "down": down}}

    machine.ask("input-send-event", events=[touch(True), contact("begin"), contact("data", "x", x * 32767 // 1000),
                                            contact("data", "y", y * 32767 // 1000)])
    time.sleep(0.08)
    machine.ask("input-send-event", events=[touch(False), contact("end", tracking_id=-1)])


def selected_menu(machine, command, target):
    """Allow the compositor to consume the input, returning the last observation if the wrong menu stays."""
    deadline = time.monotonic() + 5 * PATIENCE
    while True:
        event = json.loads(machine.run(command))["BeonuxPillChanged"]["pill"]
        if (event and event["window"] == target) or time.monotonic() >= deadline:
            return event
        time.sleep(0.15)


def expect_handles(machine):
    """Each input must open the requested window's own action menu. Keep the observed IDs and pictures."""
    for number in (1, 2):
        machine.run(f"systemd-run --quiet --collect --user --machine=beonux@.host beonux-terminal --class {TERMINAL}{number}")
        wait_for_windows(machine, number, f"Terminal {number}")
    share_the_screen(machine, [44, 44])
    time.sleep(2 * PATIENCE)
    display = json.loads(machine.run(OUTPUTS))["Virtual-1"]["logical"]
    pill = pill_command(SESSION)
    report = {}
    for device in ("mouse", "touch"):
        if device == "touch":
            machine.ask("device_add", driver="virtio-multitouch-pci", id="glass", bus="glass-port")
            machine.wait_for("the direct touchscreen", TOUCHSCREEN, 30)
        for number in (1, 2):
            press_handle(machine, device, number, display, pill, report)


def press_handle(machine, device, number, display, pill, report):
    """Open one window's handle, save the observed menu and check that it belongs to that window."""
    machine.press("backspace")
    machine.wait_for("the closed window menu", f"{pill} | grep -Fq '\"pill\":null'", 10)
    windows = {w["app_id"]: w for w in json.loads(machine.run(WINDOWS))}
    if f"{TERMINAL}{number}" not in windows:
        raise Failure(f"Missing Terminal {number} among the open windows: {sorted(windows)}")
    window = windows[f"{TERMINAL}{number}"]
    x, y = handle_position(window, display)
    if device == "mouse":
        machine.click(x, y)
    else:
        tap(machine, x, y)
    event = selected_menu(machine, pill, window["id"])
    name = f"handle-{device}-{number}"
    report[name] = {"target": window["id"], "position": [x, y], "observed": event}
    (machine.results / "handles.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    machine.picture(name)
    if not event or event["window"] != window["id"]:
        raise Failure(f"The {device} at window {window['id']} opened {event}")
