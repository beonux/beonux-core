#!/usr/bin/env python3
"""Put the logo of each app without a Beonux icon on the Beonux tile.

usage: plate-icons.py <root of the image>

The logo itself is never changed: its drawing is copied whole, scaled to fit
the tile's golden box, and written into both Beonux icon themes. An app whose
logo cannot be found stops the build, so no app ships with a missing icon.

Every icon is a drawing, which stays sharp at any size. An app that has only a
picture made of pixels gets one of our own drawings (see OURS), and a picture
in the themes stops the build.
"""

import configparser
import re
import sys
from pathlib import Path

THEMES = ("beonux", "beonux-dark")
TILE = 108.0
BOX = TILE * 0.618034  # the tile's first golden step
CENTRE = 64.0
# Apps whose own logo is only a picture, and the drawing of ours that says what they are for.
OURS = {"nvim": "accessories-text-editor"}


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
    """The app's own icon, which must be a drawing."""
    # Some apps keep their drawing in the older folder.
    places = [share / folder / f"{name}.svg" for folder in ("icons/hicolor/scalable/apps", "pixmaps")]
    drawn = [place for place in places if name and place.is_file()]
    if not drawn:
        raise SystemExit(f"plate-icons: no drawn logo found for the icon {name!r}. Name a drawing of ours in OURS.")
    return drawn[0]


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


def plate(tile: str, mark: Path) -> str:
    """The bare tile with the logo on it."""
    return tile.replace("</svg>", f"{drawing(mark.read_text(encoding='utf-8'))}</svg>")


def expect_drawings(icons: Path) -> None:
    """Stop the build if an icon of our themes is a picture, or has one inside."""
    for theme in THEMES:
        for file in (icons / theme).rglob("*"):
            is_drawing = file.suffix == ".svg" and "<image" not in file.read_text(encoding="utf-8")
            if "." in file.name and file.is_file() and file.suffix not in {".theme", ".cache"} and not is_drawing:
                raise SystemExit(f"plate-icons: {file} is made of pixels")


def main(root: Path) -> None:
    """Plate every visible app that has no Beonux icon of its own."""
    share = root / "usr/share"
    for name in visible_icons(share / "applications"):
        if (share / "icons/beonux/scalable/apps" / f"{name}.svg").exists():
            continue
        mark = None if name in OURS else logo(share, name)
        for theme in THEMES:
            folder = share / "icons" / theme / "scalable/apps"
            if mark is None:
                # The dark theme only holds what it draws differently, and takes the rest from the other.
                if theme == THEMES[0] or (folder / f"{OURS[name]}.svg").exists():
                    (folder / f"{name}.svg").symlink_to(f"{OURS[name]}.svg")
                continue
            (folder / f"{name}.svg").write_text(plate((folder / "beonux-plate.svg").read_text(), mark), encoding="utf-8")
        if mark is None and not (share / "icons" / THEMES[0] / "scalable/apps" / f"{name}.svg").exists():
            raise SystemExit(f"plate-icons: there is no drawing {OURS[name]!r} for {name!r}")
        print(f"plate-icons: {name} from {mark.relative_to(root) if mark else OURS[name]}")
    expect_drawings(share / "icons")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
