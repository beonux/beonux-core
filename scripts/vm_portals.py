"""Ask the desktop's own windows for a file and for a printer, the way an app from the store does.

Such an app cannot see the files or the printers. GTK does the same for every
app when it is told so, which saves the test from downloading one.
"""
import json
import time

from vm_documents import expect_documents
from vm_machine import PATIENCE, Failure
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
