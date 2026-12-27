#!/usr/bin/env python3
"""Measure the running desktop from two pictures: without and with one window open.

usage: measure-desktop.py <desktop.png> <window.png> <window width> <window height>

The window size comes from niri and must agree with the picture. Prints the
screen, bar, window and dock in Lean syntax, for image-facts.py --screen.
"""

import struct
import sys
import zlib
from pathlib import Path


def paeth(a: int, b: int, c: int) -> int:
    """The PNG predictor: whichever of left, above and corner is nearest to their sum."""
    p = a + b - c
    return min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]


def unfilter(kind: int, line: bytearray, above: bytes, step: int) -> bytearray:
    """Undo the filter of one PNG row."""
    for i in range(len(line) if kind else 0):
        left = line[i - step] if i >= step else 0
        corner = above[i - step] if i >= step else 0
        guess = {1: left, 2: above[i], 3: (left + above[i]) // 2}.get(kind)
        line[i] = (line[i] + (paeth(left, above[i], corner) if guess is None else guess)) & 255
    return line


class Picture:
    """An 8-bit colour PNG file without interlacing, as QEMU and the test viewer write it."""

    def __init__(self, path: Path) -> None:
        """Read the file into rows of colours."""
        data = path.read_bytes()
        self.width, self.height, depth, colour, _, _, woven = struct.unpack(">IIBBBBB", data[16:29])
        if depth != 8 or colour not in {2, 6} or woven:
            sys.exit(f"{path} is not a plain colour PNG file.")
        packed, at = b"", 8
        while at < len(data):
            size = struct.unpack(">I", data[at:at + 4])[0]
            if data[at + 4:at + 8] == b"IDAT":
                packed += data[at + 8:at + 8 + size]
            at += size + 12
        raw, self.step = zlib.decompress(packed), 3 if colour == 2 else 4
        stride = self.width * self.step
        self.rows, above = [], bytes(stride)
        for y in range(self.height):
            start = y * (stride + 1)
            above = unfilter(raw[start], bytearray(raw[start + 1:start + 1 + stride]), above, self.step)
            self.rows.append(above)

    def differ(self, a: tuple[int, int], b: tuple[int, int], by: int) -> bool:
        """Whether two points have clearly different colours."""
        first, second = (self.rows[y][x * self.step:x * self.step + 3] for x, y in (a, b))
        return max(abs(i - j) for i, j in zip(first, second, strict=True)) > by


def sides(bare: Picture, rows: list[int]) -> tuple[int, int] | None:
    """The first and last edge across the screen, if all of these rows have the same."""
    found = set()
    for y in rows:
        edge = [x for x in range(1, bare.width) if bare.differ((x, y), (x - 1, y), 9)]
        found.add((edge[0], edge[-1]) if edge else None)
    return found.pop() if len(found) == 1 else None


def dock(bare: Picture) -> tuple[int, int, int, int]:
    """The dock: the highest edge in the middle column, below which three rows have the same ends."""
    middle, height = bare.width // 2, bare.height

    for top in range(height * 3 // 4, height - 20):
        if bare.differ((middle, top), (middle, top - 1), 12):
            found = sides(bare, [(top + height) // 2 + k for k in (-4, 0, 4)])
            if found:
                return found[0], top, found[1] - found[0], height - top
    sys.exit("The dock was not found.")


def bar(bare: Picture) -> tuple[int, int, int, int]:
    """The bar: its edges run straight through the middle of the screen; the wallpaper's do not."""
    columns = range(bare.width // 4, bare.width * 3 // 4, 8)
    edges = [y for y in range(1, 80)
             if 4 * sum(bare.differ((x, y), (x, y - 1), 12) for x in columns) >= len(columns)]
    if len(edges) < 2:
        sys.exit("The bar was not found.")
    top, end = edges[0], edges[-1]
    found = sides(bare, [(top + end) // 2 + k for k in (-1, 0, 1)])
    if not found:
        sys.exit("The sides of the bar were not found.")
    return found[0], top, found[1] - found[0], end - top


def window(full: Picture, width: int, height: int, below: int) -> tuple[int, int, int, int]:
    """The window: a bright outline runs just outside a rectangle of the size that niri gives."""
    steps = [k / 40 for k in range(4, 37)]
    down, across = [int(height * k) for k in steps], [int(width * k) for k in steps]
    pairs = [((-1, j), (0, j)) for j in down] + [((width, j), (width - 1, j)) for j in down]
    pairs += [((i, -1), (i, 0)) for i in across] + [((i, height), (i, height - 1)) for i in across]

    def meets(x: int, y: int) -> float:
        """The share of points around this rectangle where the outline meets the window."""
        return sum(full.differ((x + a, y + b), (x + c, y + d), 50) for (a, b), (c, d) in pairs) / len(pairs)

    found = sorted(((meets(x, y), x, y) for x in range(1, full.width - width) for y in range(below, full.height - height)),
                   reverse=True)
    if len(found) < 2 or found[0][0] < 0.9 or found[0][0] - found[1][0] < 0.2:
        sys.exit(f"The window was not found for certain: {found[:3]}.")
    return found[0][1], found[0][2], width, height


def main() -> None:
    """Print what was measured."""
    bare, full = Picture(Path(sys.argv[1])), Picture(Path(sys.argv[2]))
    top = bar(bare)
    boxes = [top, window(full, int(sys.argv[3]), int(sys.argv[4]), top[1] + top[3]), dock(bare)]
    shown = ", ".join(f"⟨{', '.join(map(str, box))}⟩" for box in boxes)
    print(f"some ⟨({bare.width}, {bare.height}), {shown}⟩")


if __name__ == "__main__":
    main()
