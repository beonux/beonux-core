#!/usr/bin/env python3
"""Read the facts from the /usr of a Beonux image and write them as Lean data.

usage: image-facts.py <usr folder> <out.lean> <label> [--screen LINE] [--pages FILE] [--window FILE]

LINE is what measure-desktop.py printed. The two FILEs hold what
"beonux-system-settings pages" and "... size" printed. A fact that cannot be read is written as missing, which no rule
in proofs/BeonuxGate/Rules.lean accepts.
"""

import argparse
import configparser
import hashlib
import json
import re
from pathlib import Path

TILE = "2abc63e2b4"  # the outline that every approved tile shares
THEMES = ("beonux", "beonux-dark")
LIGHT_ONLY = "/-- Apps whose light drawing also serves the dark theme. No rule: a person looks at them on dark. -/\n"
NOT_OURS = re.compile(r"\bbeonux\b|CachyOS|cachy|flatpak|SHA-|CUPS|Web Interface|Qwen|GPU|\bdms\b|\bDMS\b|spawn")


def drawing(usr: Path, theme: str, name: str) -> Path | None:
    """The Beonux drawing that a theme shows for an icon. The dark theme falls back on the light one."""
    for folder in dict.fromkeys((theme, "beonux")):
        path = usr / "share/icons" / folder / "scalable/apps" / f"{name}.svg"
        if name and path.exists():
            return path
    return None


def on_tile(path: Path | None) -> bool:
    """Whether a drawing has the approved outline."""
    found = path and re.search(r'<path id="tile" d="[^"]*"', path.read_text(encoding="utf-8"))
    return bool(found) and hashlib.sha256((found[0] + "\n").encode()).hexdigest()[:10] == TILE


def words(text: str) -> bool:
    """Whether a name or description is in our own plain words."""
    return bool(text) and not NOT_OURS.search(text) and text[0].isupper()


def app(usr: Path, name: str, icon: str, comment: str) -> tuple:
    """The facts of one app: its name, whether dark shows the light drawing, two drawings, two tiles, its words."""
    found = [drawing(usr, theme, icon) for theme in THEMES]
    return (name, bool(found[0]) and found[0] == found[1], *map(bool, found), *map(on_tile, found), words(name) and words(comment))


def installed_apps(usr: Path) -> list[tuple]:
    """The apps with a desktop file that the launcher shows."""
    apps = []
    for file in sorted((usr / "share/applications").glob("*.desktop")):
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        parser.read(file, encoding="utf-8")
        entry = parser["Desktop Entry"]
        if "true" not in (entry.get("NoDisplay"), entry.get("Hidden")):
            apps.append(app(usr, entry["Name"], entry.get("Icon", ""), entry.get("Comment", "")))
    return apps


def shell_apps(usr: Path, shell: Path) -> list[tuple]:
    """The apps that are part of the shell, under the names that it shows."""
    source = (shell / "Services/AppSearchService.qml").read_text(encoding="utf-8")
    entry = r'name: I18n\.tr\("([^"]+)"[^\n]*\n\s*icon: _builtInIcon\("(\w+)"\),?\n[^\n]*\n\s*comment: (?:I18n\.tr\()?"([^"]*)"'
    apps = []
    for name, icon, comment in re.findall(entry, source):
        apps.append(app(usr, name, f"dev.duxlabs.shell.{icon}", comment))
    return apps


def sizes(shell: Path, kind: str) -> list[tuple[str, float]]:
    """The sizes that the shell gives to its own parts and to the shared widgets."""
    style = (shell / "DCommon/Common/Style.qml").read_text(encoding="utf-8")
    found = re.findall(rf"property real ({kind}\w*): theme\?\.\w+ \?\? ([\d.]+)$", style, re.MULTILINE)
    theme = (shell / "Common/Theme.qml").read_text(encoding="utf-8")
    own = re.findall(rf"property real ({kind}\w*): (?:Math\.round\(fontScale \* )?([\d.]+)\)?$", theme, re.MULTILINE)
    return [(name, float(value)) for name, value in [*found, *((f"Theme.{name}", value) for name, value in own)]]


def hand_sizes(shell: Path) -> list[tuple[str, float]]:
    """Every text size that is written as a number in the shell, with its place."""
    found = []
    for file in sorted(shell.rglob("*.qml")):
        for line, text in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            size = re.search(r"font\.pixelSize: *([\d.]+)", text)
            if size:
                found.append((f"{file.relative_to(shell)}:{line}", float(size[1])))
    return found


def corners(shell: Path) -> list[tuple[str, float]]:
    """The table of corners that the shell and the shared widgets draw with."""
    table = (shell / "DCommon/Common/Shape.js").read_text(encoding="utf-8").partition("var corners = {")[2].partition("}")[0]
    found = re.findall(r"(\w+): ([\d.]+)", table)
    return [(f"corner {name}", float(value)) for name, value in found] or [("corners were not found", 0.0)]


def app_sizes(theme: Path) -> list[tuple[str, float]]:
    """The sizes that GTK apps get for their sidebars. A line of 1 is not a size."""
    sheet = (theme / "gtk-4.0/gtk.css").read_text(encoding="utf-8")
    found = re.findall(r"([\w-]+): (?:solid )?-?([\d.]+)px", sheet)
    return [(f"apps {name}", float(value)) for name, value in found if value != "1"] or [("app sizes were not found", 0.0)]


def token_sizes(tokens: dict) -> tuple[list, list]:
    """The text sizes and the spaces that the tokens give."""
    given = tokens.get("sizes", {})
    text = [(f"text {name}", float(value)) for name, value in given.get("text_px", {}).items()]
    text += [(name, tokens["typography"][name] * 96 / 72) for name in ("ui_size_pt", "mono_size_pt")]
    space = [(f"space {name}", float(value)) for name, value in given.get("space_px", {}).items()]
    space += [(name, float(value)) for name, value in tokens["geometry"].items()
              if name.endswith("_px") and "blur" not in name]
    return text, space


def settings_window(said: str) -> tuple[int, int]:
    """The size of the System Settings window, from what the app printed. No size is a fact that no rule accepts."""
    found = re.fullmatch(r"(\d+) (\d+)", said.strip())
    return (int(found[1]), int(found[2])) if found else (0, 0)


def behind(glass: str, wallpaper: int) -> str:
    """The colour of a glass surface over a black (0) or a white (255) wallpaper; every other one lies between."""
    red, green, blue, cover = (float(part) for part in glass[5:-1].split(","))
    return "#" + "".join(f"{round(part * cover + wallpaper * (1 - cover)):02X}" for part in (red, green, blue))


def glass_pairs(theme: str, palette: dict) -> list[tuple[str, str, str]]:
    """Text on what lies over the wallpaper: every colour on the panels, and the first one on the top bar."""
    pairs = []
    for name, wallpaper in (("black", 0), ("white", 255)):
        panel, bar = (behind(palette[f"surface_{kind}"], wallpaper) for kind in ("elevated", "glass"))
        pairs += [(f"{theme}: {front} on a panel over {name}", palette[front], panel)
                  for front in ("text_primary", "text_secondary", "text_tertiary", "accent")]
        pairs.append((f"{theme}: text_primary on the bar over {name}", palette["text_primary"], bar))
    return pairs


def text_pairs(tokens: dict) -> list[tuple[str, str, str]]:
    """Every colour of text on every ground, in both appearances."""
    status = tokens["color_policy"]["fixed_semantics"]
    pairs = []
    for theme in ("dark", "light"):
        palette = tokens[theme]
        fronts = {f"{name} text": palette[f"text_{name}"] for name in ("primary", "secondary", "tertiary")}
        fronts |= {f"{name} text": colours[theme] for name, colours in status.items()}
        pairs += [(f"{theme}: {name} on {ground}", front, palette[f"surface_{ground}"])
                  for ground in ("page", "card", "raised") for name, front in fronts.items()]
        pairs += [(f"{theme}: accent text on {ground}", palette["accent"], palette[f"surface_{ground}"])
                  for ground in ("page", "card")]
        pairs += glass_pairs(theme, palette)
        pairs.append((f"{theme}: white on the accent fill", "#FFFFFF", palette["accent_fill"]))
    return pairs


def rows(name: str, kind: str, items: list[str]) -> str:
    """One Lean list."""
    return f"def {name} : List {kind} := [\n  " + ",\n  ".join(items) + "]\n"


def lean(usr: Path, label: str, screen: str, pages: list[str], window: str) -> str:
    """The whole file of facts."""
    shell = usr / "lib/beonux-shell"
    tokens = json.loads((usr / "share/beonux/theme/tokens.json").read_text(encoding="utf-8"))
    text, space = token_sizes(tokens)
    quote = json.dumps
    size = lambda item: f"⟨{quote(item[0])}, {round(item[1] * 10)}⟩"
    found = installed_apps(usr) + shell_apps(usr, shell)
    apps = [f"⟨{quote(name)}, {', '.join(str(fact).lower() for fact in facts)}⟩" for name, _, *facts in found]
    pairs = [f"⟨{quote(name)}, 0x{front[1:]}, 0x{back[1:]}, 70⟩" for name, front, back in text_pairs(tokens)]
    width, height = settings_window(window)
    return "".join((
        f"/- Written by scripts/image-facts.py from {label}. Do not edit. -/\n",
        "import BeonuxGate.Rules\n\nnamespace BeonuxGate.Facts\n",
        f"def image : String := {quote(label)}\n",
        rows("apps", "App", apps),
        LIGHT_ONLY + rows("lightOnly", "String", [quote(name) for name, same, *_ in found if same]),
        rows("text", "Size", [size(item) for item in text + sizes(shell, "fontSize") + hand_sizes(shell)]),
        rows("spaces", "Size", [size(item) for item in space + sizes(shell, "spacing") + corners(shell) + app_sizes(usr / "share/beonux/theme")]),
        rows("pairs", "Pair", pairs),
        f"def windows : List Window := [⟨\"System Settings\", {width}, {height}⟩]\n",
        "/-- The pages that System Settings shows, in order; empty when it is not in the image. -/\n",
        rows("order", "String", [quote(page) for page in pages]),
        "/-- Measured on the running image; none until that has been done. -/\n",
        f"def screen : Option Screen := {screen}\nend BeonuxGate.Facts\n",
    ))


def main() -> None:
    """Read the command line and write the facts."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("usr", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("label")
    parser.add_argument("--screen", type=Path, help="a file with the line that measure-desktop.py printed")
    parser.add_argument("--pages", type=Path, help="a file with the page names of System Settings, one on each line")
    parser.add_argument("--window", type=Path, help="a file with the width and height of its window")
    given = parser.parse_args()
    screen = given.screen.read_text().strip() if given.screen and given.screen.exists() else ""
    pages = given.pages.read_text().split() if given.pages and given.pages.exists() else []
    window = given.window.read_text() if given.window and given.window.exists() else ""
    given.out.write_text(lean(given.usr, given.label, screen or "none", pages, window), encoding="utf-8")


if __name__ == "__main__":
    main()
