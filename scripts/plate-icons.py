#!/usr/bin/env python3
"""Put the logo of each app without a Beonux icon on the Beonux tile.

usage: plate-icons.py <root of the image>

The logo itself is never changed: its drawing is copied whole, scaled to fit
the tile's golden box, and written into both Beonux icon themes. An app whose
logo cannot be found stops the build, so no app ships with a missing icon.
"""

import base64
import configparser
import re
import struct
import sys
from pathlib import Path

THEMES = ("beonux", "beonux-dark")
TILE = 108.0
BOX = TILE * 0.618034  # the tile's first golden step
CENTRE = 64.0


def visible_icons(applications: Path) -> list[str]:
    """The icon name of every app that the launcher shows."""
    names = []
    for file in sorted(applications.glob("*.desktop")):
        entry = configparser.ConfigParser(interpolation=None, strict=False)
        entry.read(file, encoding="utf-8")
        app = entry["Desktop Entry"]
        if "true" not in {app.get("NoDisplay"), app.get("Hidden")}:
            names.append(app.get("Icon", ""))
    return names


def logo(share: Path, name: str) -> Path:
    """The app's own icon: its SVG, or else its largest PNG."""
    drawn = share / "icons/hicolor/scalable/apps" / f"{name}.svg"
    if drawn.is_file():
        return drawn
    pictures = [*share.glob(f"icons/hicolor/*/apps/{name}.png"), *share.glob(f"pixmaps/{name}.png")]
    if not name or not pictures:
        raise SystemExit(f"plate-icons: no logo found for the icon {name!r}")
    return max(pictures, key=lambda file: size_of(file.read_bytes())[0])


def size_of(png: bytes) -> tuple[int, int]:
    """The width and height that a PNG states."""
    if png[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("plate-icons: a logo is not a PNG file")
    return struct.unpack(">II", png[16:24])


def fit(x: float, y: float, width: float, height: float) -> str:
    """The transform that centres a logo in the golden box."""
    scale = BOX / max(width, height)
    left, top = CENTRE - scale * (x + width / 2), CENTRE - scale * (y + height / 2)
    return f'transform="translate({left:.4f} {top:.4f}) scale({scale:.6f})"'


def drawing(svg: str) -> str:
    """The contents of an SVG logo as one group, with its ids kept apart from the tile's."""
    found = re.search(r"<svg\b([^>]*)>(.*)</svg>", svg, re.DOTALL)
    if not found:
        raise SystemExit("plate-icons: a logo is not an SVG drawing")
    attributes, body = found.groups()
    box = re.search(r"viewBox=[\"\']([^\"\']+)", attributes)
    if box:
        area = [float(part) for part in re.split(r"[\s,]+", box[1].strip())]
    else:
        area = [0.0, 0.0] + [float(re.search(rf"\b{side}=[\"\']([\d.]+)", attributes)[1]) for side in ("width", "height")]
    body = re.sub(r"(\bid=[\"\'])", r"\1logo-", body)
    body = re.sub(r"(url\([\"\']?#|href=[\"\']#)", r"\1logo-", body)
    kept = " ".join(re.findall(r"(?:xmlns:[\w-]+|fill|stroke|style)=(?:\"[^\"]*\"|\'[^\']*\')", attributes))
    return f"<g {kept} {fit(*area)}>{body}</g>"


def picture(png: bytes) -> str:
    """A PNG logo, copied whole into the drawing."""
    width, height = size_of(png)
    data = base64.b64encode(png).decode()
    return (
        f'<image width="{width}" height="{height}" {fit(0, 0, width, height)} '
        f'xlink:href="data:image/png;base64,{data}"/>'
    )


def plate(tile: str, mark: Path) -> str:
    """The bare tile with the logo on it."""
    art = drawing(mark.read_text(encoding="utf-8")) if mark.suffix == ".svg" else picture(mark.read_bytes())
    return tile.replace("</svg>", f"{art}</svg>")


def main(root: Path) -> None:
    """Plate every visible app that has no Beonux icon of its own."""
    share = root / "usr/share"
    for name in visible_icons(share / "applications"):
        if (share / "icons/beonux/scalable/apps" / f"{name}.svg").exists():
            continue
        mark = logo(share, name)
        for theme in THEMES:
            folder = share / "icons" / theme / "scalable/apps"
            (folder / f"{name}.svg").write_text(plate((folder / "beonux-plate.svg").read_text(), mark), encoding="utf-8")
        print(f"plate-icons: {name} from {mark.relative_to(root)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
