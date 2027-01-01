"""Test Preview on the running image: a photo of a phone and a PDF, opened as Files opens them."""
import base64
import functools
import json
import re
import time
import zlib
from collections import Counter
from pathlib import Path

from vm_machine import PATIENCE, Failure

SESSION = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host"
# Made for this test: 160 by 120 points, red and green above, blue and yellow below. HEVC, as phones write it.
PHOTO = Path(__file__).with_name("vm_phone.heic")
COLOURS = {"red": (255, 0, 0), "green": (0, 255, 0), "blue": (0, 0, 255), "yellow": (255, 255, 0)}
# Each quarter of the photo has 4800 points on the screen. Its edges are soft.
ENOUGH = 3000
WINDOWS = f"{SESSION} niri msg --json windows"
# An app stays when the command that opened it has ended.
OPEN = "systemd-run --quiet --collect -p ExitType=cgroup --user --machine=beonux@.host gio open"
# With the brackets the search does not find itself.
RUNNING = "pgrep -f '[b]eonux-preview'"


def page():
    """A PDF of one page with the same four colours as the photo."""
    paint = "\n".join(f"{red / 255:g} {green / 255:g} {blue / 255:g} rg {across} {down} 100 100 re f"
                      for (red, green, blue), (across, down) in zip(COLOURS.values(), ((50, 150), (150, 150), (50, 50), (150, 50))))
    parts = ["<</Type/Catalog/Pages 2 0 R>>", "<</Type/Pages/Kids[3 0 R]/Count 1>>",
             "<</Type/Page/Parent 2 0 R/MediaBox[0 0 300 300]/Contents 4 0 R>>",
             f"<</Length {len(paint)}>>stream\n{paint}\nendstream", "<</Title(Four colours)/Author(Beonux)>>"]
    text, places = "%PDF-1.4\n", []
    for number, part in enumerate(parts, 1):
        places.append(f"{len(text):010} 00000 n \n")
        text += f"{number} 0 obj\n{part}\nendobj\n"
    end = f"trailer<</Size {len(parts) + 1}/Root 1 0 R/Info 5 0 R>>\nstartxref\n{len(text)}\n%%EOF\n"
    return (f"{text}xref\n0 {len(parts) + 1}\n0000000000 65535 f \n{''.join(places)}{end}").encode()


def rows(picture):
    """The rows of a PNG with three or four bytes for each point, and how many bytes that are."""
    at, packed, each = 8, b"", 3
    while at < len(picture):
        length, name = int.from_bytes(picture[at:at + 4]), picture[at + 4:at + 8]
        part = picture[at + 8:at + 8 + length]
        if name == b"IHDR":
            wide, each = int.from_bytes(part[:4]), {2: 3, 6: 4}[part[9]]
        packed += part if name == b"IDAT" else b""
        at += length + 12
    data, long = zlib.decompress(packed), wide * each + 1
    above, plain = bytearray(long - 1), []
    for start in range(0, len(data), long):
        above = unfilter(data[start], data[start + 1:start + long], above, each)
        plain.append(above)
    return plain, each


def differing(these, those, each):
    """The part of these rows that differs from those, from 0 to 1."""
    pairs = [pair for pair in zip(these, those) if pair[0] != pair[1]]
    points = sum(left[at:at + each] != right[at:at + each] for left, right in pairs for at in range(0, len(left), each))
    return points * each / (len(these) * len(these[0]))


def changed(one, other):
    """The part of the screen that differs between two pictures of the same size, from 0 to 1, without the bar at the top: its clock goes on."""
    (these, each), (those, _) = rows(one), rows(other)
    top = len(these) // 16
    return differing(these[top:], those[top:], each)


def changed_above(one, other):
    """The same for the strip with the bar, without its last eighth, where the clock is."""
    (these, each), (those, _) = rows(one), rows(other)
    top, wide = len(these) // 16, len(these[0]) // each * 7 // 8 * each
    return differing([row[:wide] for row in these[:top]], [row[:wide] for row in those[:top]], each)


def unfilter(way, row, above, each):
    """Undo what a PNG does to a row so that it packs well."""
    row = bytearray(row)
    if not way:
        return row
    for at, value in enumerate(row):
        left, up = row[at - each] if at >= each else 0, above[at]
        corner = above[at - each] if at >= each else 0
        nearest = min((left, up, corner), key=lambda one: abs(left + up - corner - one))
        row[at] = (value + (0, left, up, (left + up) // 2, nearest)[way]) & 255
    return row


def near(point, colour):
    """Whether a point has nearly this colour."""
    return all(abs(one - other) < 32 for one, other in zip(point, colour))


@functools.lru_cache(maxsize=4)
def missing(picture):
    """The colours that are not on the screen, or on too few points."""
    points = Counter()
    plain, each = rows(picture)
    for row in plain:
        points.update(zip(row[::each], row[1::each], row[2::each]))
    found = {name: sum(many for point, many in points.items() if near(point, colour)) for name, colour in COLOURS.items()}
    return [f"{name} on {many} points" for name, many in found.items() if many < ENOUGH]


def count(machine):
    """How many windows there are."""
    return len(json.loads(machine.run(WINDOWS)))


def wait_for_windows(machine, wanted, what):
    """Wait until so many windows are there."""
    for _ in range(15 * PATIENCE):
        if count(machine) == wanted:
            return
        time.sleep(1)
    raise Failure(f"{what}: there are {count(machine)} windows and not {wanted}")


def write(machine, name, content):
    """Put a file into the home folder of the person."""
    packed = base64.b64encode(zlib.compress(content, 9, wbits=31)).decode()
    machine.run(f"{SESSION} sh -c 'echo {packed} | base64 -d | gzip -d > ~/{name}'")


def open_file(machine, name, content):
    """Open a file the way Files does."""
    write(machine, name, content)
    machine.run(f"{OPEN} /home/beonux/{name}")
    machine.wait_for(f"Preview with {name}", f"{WINDOWS} | grep -q org.beonux.Preview", 30)
    time.sleep(2 * PATIENCE)


def shows(machine, name, shot):
    """The colours of the file are on the screen, and its reader is locked in."""
    machine.picture(shot)
    lost = missing((machine.results / f"{shot}.png").read_bytes())
    if lost:
        raise Failure(f"Preview does not show {name}: {', '.join(lost)}")
    # The process that reads the file is locked in: 2 means that a filter watches every call to Linux.
    machine.run("grep -qx 'Seccomp:.2' /proc/$(pgrep -f '[l]ibexec/beonux-preview-reader')/status")


def show(machine, name, content):
    """Open a file and look for its colours."""
    open_file(machine, name, content)
    shows(machine, name, f"preview-{name.rpartition('.')[2]}")


def close(machine, name):
    """Close the window. Nothing of the app stays behind."""
    machine.press("ctrl", "w")
    machine.wait_for("the end of Preview", f"! {RUNNING}", 15)
    machine.run(f"rm /home/beonux/{name}")


def expect_preview(machine):
    """Pictures and PDF files open in Preview, which says what they are and prints them."""
    before = count(machine)
    show(machine, "phone.heic", PHOTO.read_bytes())
    machine.press("ctrl", "i")
    time.sleep(PATIENCE)
    machine.picture("preview-about")
    close(machine, "phone.heic")
    show(machine, "colours.pdf", page())
    memory = machine.run(f"cat $({RUNNING} | sed 's|.*|/proc/&/smaps_rollup|') | sed -n 's/^Pss: *//p'")
    total = sum(map(int, re.findall(r"\d+", memory)))
    (machine.results / "preview-memory").write_text(f"{total // 1024} MB for the window and the reader\n", encoding="utf-8")
    machine.press("ctrl", "p")
    wait_for_windows(machine, before + 2, "The window for printing")
    machine.picture("preview-print")
    machine.press("esc")
    wait_for_windows(machine, before + 1, "Escape in the window for printing")
    close(machine, "colours.pdf")
