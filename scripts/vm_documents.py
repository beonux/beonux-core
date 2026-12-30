"""The PDF files that Preview must show on the running image: pages of three sizes, a turned page, many pages, and a locked file."""
import functools
import time
from pathlib import Path

from vm_machine import PATIENCE, Failure
from vm_preview import COLOURS, close, near, open_file, rows, shows

# Made for this test with Ghostscript, from the page of vm_preview: 128 bits, and the password "beonux".
LOCKED = Path(__file__).with_name("vm_locked.pdf")
MANY = 1000


def squares(wide, high):
    """The four colours in the middle of a page: red and green above, blue and yellow below."""
    side, left, low = 100, wide // 2 - 100, high // 2 - 100
    places = ((left, low + side), (left + side, low + side), (left, low), (left + side, low))
    return "\n".join(f"{red / 255:g} {green / 255:g} {blue / 255:g} rg {across} {up} {side} {side} re f"
                     for (red, green, blue), (across, up) in zip(COLOURS.values(), places))


def document(pages):
    """A PDF with these pages: the width, the height, what is drawn, and more words about the page."""
    drawn, kids = {}, []
    parts = ["<</Type/Catalog/Pages 2 0 R>>", ""]
    for wide, high, paint, more in pages:
        if paint not in drawn:
            parts.append(f"<</Length {len(paint)}>>stream\n{paint}\nendstream")
            drawn[paint] = len(parts)
        parts.append(f"<</Type/Page/Parent 2 0 R/MediaBox[0 0 {wide} {high}]{more}/Contents {drawn[paint]} 0 R>>")
        kids.append(f"{len(parts)} 0 R")
    parts[1] = f"<</Type/Pages/Kids[{' '.join(kids)}]/Count {len(kids)}>>"
    text, places = ["%PDF-1.4\n"], []
    at = len(text[0])
    for number, part in enumerate(parts, 1):
        places.append(f"{at:010} 00000 n \n")
        text.append(f"{number} 0 obj\n{part}\nendobj\n")
        at += len(text[-1])
    size = len(parts) + 1
    return (f"{''.join(text)}xref\n0 {size}\n0000000000 65535 f \n{''.join(places)}"
            f"trailer<</Size {size}/Root 1 0 R>>\nstartxref\n{at}\n%%EOF\n").encode()


@functools.cache
def documents():
    """Each file, the keys that lead to the page with the colours, and the colour that stands above on the left."""
    files, sizes = [], [(300, 300), (595, 842), (842, 595)]
    empty = [(300, 300, "1 1 1 rg 0 0 300 300 re f", "")] * (MANY - 1)
    colours = (300, 300, squares(300, 300), "")
    for number, (wide, high) in enumerate(sizes):
        # The page to look for is the last one. The others are empty and have the other sizes.
        others = [(*size, "1 1 1 rg 0 0 9 9 re f", "") for size in sizes if size != (wide, high)]
        files.append((f"size-{number + 1}.pdf", document([*others, (wide, high, squares(wide, high), "")]), ["end"], "red"))
    turned = ("turned.pdf", document([(300, 300, squares(300, 300), "/Rotate 90")]), [], "blue")
    return [*files, turned, ("many.pdf", document([*empty, colours]), ["end"], "red")]


@functools.lru_cache(maxsize=4)
def first_colour(picture):
    """Which of the four colours stands above on the left: the first one from the top."""
    plain, each = rows(picture)
    for row in plain:
        for at in range(0, len(row), each):
            for name, colour in COLOURS.items():
                if near(row[at:at + 3], colour):
                    return name
    return "none"


def expect_shown(machine, name, above):
    """The colours are on the screen, and the page is the right way up."""
    shot = f"preview-{name.partition('.')[0]}"
    shows(machine, name, shot)
    found = first_colour((machine.results / f"{shot}.png").read_bytes())
    if found != above:
        raise Failure(f"{name} should have {above} above on the left, and has {found}")


def expect_documents(machine):
    """Every PDF of the test set is shown. A locked one asks for its password and refuses a wrong one."""
    for name, content, keys, above in documents():
        open_file(machine, name, content)
        for key in keys:
            machine.press(key)
        time.sleep(PATIENCE)
        expect_shown(machine, name, above)
        close(machine, name)
    open_file(machine, "locked.pdf", LOCKED.read_bytes())
    machine.type("wrong")
    time.sleep(2 * PATIENCE)
    machine.picture("preview-asks")
    machine.type("beonux")
    time.sleep(2 * PATIENCE)
    expect_shown(machine, "locked.pdf", "red")
    close(machine, "locked.pdf")
