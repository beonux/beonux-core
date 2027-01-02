"""Ask the desktop's own windows for a file and for a printer, the way an app from the store does.

Such an app cannot see the files or the printers. GTK does the same for every
app when it is told so, which saves the test from downloading one.
"""
import json
import shlex
import time

from vm_documents import expect_documents
from vm_machine import PATIENCE, Failure
from vm_names import expect_closed_network
from vm_preview import RUNNING, SESSION, count, expect_preview, page, wait_for_windows, write
from vm_settings import screen
from vm_text import expect_text_file

APP = "systemd-run --quiet --collect --user --machine=beonux@.host --setenv=GDK_DEBUG=portals beonux-preview /home/beonux/sheet.pdf"
# Its windows speak only to the window manager of GNOME, and it takes 26 MB from the first question on.
UNUSED = "pgrep -f '[x]dg-desktop-portal-gnome'"
LOOK = (f"{SESSION} busctl --user call org.freedesktop.portal.Desktop /org/freedesktop/portal/desktop "
        "org.freedesktop.portal.Settings ReadOne ss org.freedesktop.appearance color-scheme")

OUTPUTS = f"{SESSION} niri msg --json outputs"
FOCUSED = f"{SESSION} niri msg --json focused-window"

# The GTK window includes its invisible client-side shadow. Its header bar and both buttons use the same origin.
READ_BUTTONS = """import json, sys, time
import gi
gi.require_version('Atspi', '2.0')
from gi.repository import Atspi

def children(item):
    return [child for n in range(item.get_child_count()) if (child := item.get_child_at_index(n))]

def bounds(item):
    rect = Atspi.Component.get_extents(item, Atspi.CoordType.WINDOW)
    return [rect.x, rect.y, rect.width, rect.height]

pid = int(sys.argv[1])
deadline = time.monotonic() + 10
buttons = {}
while time.monotonic() < deadline:
    queue = [(app, []) for app in children(Atspi.get_desktop(0)) if app.get_process_id() == pid]
    ancestors = {}
    buttons = {}
    while queue:
        item, parents = queue.pop()
        label = item.get_name()
        if item.get_role() == Atspi.Role.PUSH_BUTTON and label in ('Cancel', 'Open'):
            buttons[label] = bounds(item)
            ancestors[label] = parents
        else:
            queue.extend((child, parents + [item]) for child in children(item))
    if len(buttons) == 2:
        shared = [left for left, right in zip(ancestors['Open'], ancestors['Cancel']) if left == right]
        if shared:
            buttons['header'] = bounds(shared[-1])
        break
    time.sleep(0.25)
print(json.dumps(buttons))
"""


def check_chooser_buttons(machine, window):
    """GTK can lay out the Open button beyond the compositor's visible window."""
    command = shlex.join(["python3", "-c", READ_BUTTONS, str(window["pid"])])
    buttons = json.loads(machine.run(f"{SESSION} {command}", 20))
    wide, high = window["layout"]["window_size"]
    (machine.results / "portal-files-scale-2-buttons.json").write_text(json.dumps(buttons, indent=2) + "\n", encoding="utf-8")
    header_x, header_y, header_width, header_height = buttons.get("header", [0, 0, 0, 0])
    if not (0 < header_width <= wide and 0 < header_height <= high):
        raise Failure(f"GTK reported a header of {header_width} by {header_height} for the {wide} by {high} chooser")
    for name in ("Cancel", "Open"):
        if name not in buttons:
            raise Failure(f"GTK did not report the {name} button on the file chooser")
        x, y, width, height = buttons[name]
        x, y = x - header_x, y - header_y
        if min(x, y) < 0 or min(width, height) <= 0 or x + width > header_width or y + height > header_height:
            raise Failure(f"The {name} button at {buttons[name]} lies outside the {wide} by {high} file chooser")


def chooser_at_scale_two(machine):
    """Keep the actual GTK 3 chooser and the compositor's measurements for inspection of its edges."""
    screen(machine, "mode 2560x1600", "scale 2")
    display = json.loads(machine.run(OUTPUTS))["Virtual-1"]["logical"]
    window = json.loads(machine.run(FOCUSED))
    shot = "portal-files-scale-2"
    (machine.results / f"{shot}.json").write_text(json.dumps({"display": display, "window": window}, indent=2) + "\n",
                                                  encoding="utf-8")
    if display["scale"] != 2:
        raise Failure(f"The file chooser is on a display at scale {display['scale']}")
    if not window or not isinstance(window["pid"], int):
        raise Failure("The compositor could not identify the focused file chooser")
    process = f"/proc/{window['pid']}"
    machine.run(f'test "$(basename "$(readlink {process}/exe)")" = xdg-desktop-portal-gtk && grep -Fq /libgtk-3.so. {process}/maps')
    machine.picture(shot)
    check_chooser_buttons(machine, window)
    screen(machine, "scale auto", "mode auto")


def expect_portals(machine):
    """A window for files and one for printing open and close, an app hears of the dark look, and GNOME's program stays away."""
    before = count(machine)
    write(machine, "sheet.pdf", page())
    machine.run(APP)
    wait_for_windows(machine, before + 1, "Preview without rights")
    time.sleep(2 * PATIENCE)
    for key, shot in (("o", "portal-files"), ("p", "portal-print")):
        machine.press("ctrl", key)
        wait_for_windows(machine, before + 2, f"The window {shot}")
        machine.picture(shot)
        if key == "o":
            chooser_at_scale_two(machine)
        machine.press("esc")
        wait_for_windows(machine, before + 1, f"Escape in {shot}")
    machine.press("ctrl", "w")
    machine.wait_for("the end of Preview", f"! {RUNNING}", 15)
    if (said := machine.run(LOOK)) != "v u 1":
        raise Failure(f"An app from the store hears of another look: {said}")
    machine.run(f"rm /home/beonux/sheet.pdf; ! {UNUSED}")


def expect_open_and_print(machine):
    """Preview does both with the rights of the person, and then without them. A text file opens in the Notepad."""
    expect_preview(machine)
    expect_documents(machine)
    expect_portals(machine)
    expect_text_file(machine)


def expect_printing(machine):
    """An administrator can add a printer, nobody else can, and the network is listened to only while looking."""
    machine.run("runuser -u beonux -- lpadmin -p Check -E -v ipp://127.0.0.1:9/ipp/print </dev/null")
    machine.run("lpstat -v Check | grep -q ipp://127.0.0.1:9")
    machine.run("! runuser -u nobody -- lpadmin -x Check </dev/null && runuser -u beonux -- lpadmin -x Check </dev/null")
    rule = "nft list chain inet filter printers | grep -q accept"
    ask = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host systemctl --no-ask-password"
    machine.run(f"! {rule} && {ask} start beonux-find-printers.service && {rule}")
    machine.wait_for("the search for printers", "ss -Huln | grep -q :5353", 10)
    machine.run(f"{ask} stop beonux-find-printers.service && ! {rule} && ! systemctl is-failed beonux-find-printers.service")
    machine.run("! systemctl start avahi-daemon.service")
    expect_closed_network(machine)
