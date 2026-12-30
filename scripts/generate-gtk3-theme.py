#!/usr/bin/env python3
"""Write the GTK 3 theme of Beonux, light and dark, from its colours and one sheet of rules.

usage: generate-gtk3-theme.py [folder for themes]

The shell sets the name Beonux when it is light and Beonux-dark when it is dark. Disks changes by itself.
"""
import re
import sys
from pathlib import Path

# "chosen" is behind the name of the chosen volume in Disks, which draws a pale veil over its empty part.
COLOURS = {
    "light": {"white": "#FFFFFF", "window": "#F2ECE3", "side": "#FBF8F3", "raised": "#FFFFFF",
              "top": "#F1EAE0", "fg": "#2A2320", "quiet": "#4A403A",
              "accent": "#3E429A", "on": "#FFFFFF", "button": "#3E429A", "red": "#961F17", "redtext": "#961F17", "ok": "#175933",
              "warn": "#724300", "line": "rgba(74,58,46,0.18)", "edge": "#7F726A",
              "chosen": "#1D2160"},
    "dark": {"white": "#FFFFFF", "window": "#0D0D18", "side": "#16172A", "raised": "#1D1E33",
             "top": "#1E1D33", "fg": "#F1F0F8", "quiet": "#B4B4CE",
             "accent": "#ACB2FF", "on": "#0D0D18", "button": "#4448C1", "red": "#961F17", "redtext": "#FF8D80", "ok": "#5AD08F",
             "warn": "#F2B451", "line": "rgba(168,172,230,0.18)", "edge": "#8C8FB5",
             "chosen": "#4448C1"},
}
# The names that GTK 3 apps and libhandy ask for. The first group also has a name for windows in the background.
NAMES = {"theme_bg_color": "window", "theme_fg_color": "fg", "theme_base_color": "window", "theme_text_color": "fg",
         "theme_selected_bg_color": "chosen", "theme_selected_fg_color": "white", "insensitive_bg_color": "window",
         "insensitive_fg_color": "quiet", "insensitive_base_color": "window", "borders": "line"}
MORE = {"warning_color": "warn", "error_color": "redtext", "success_color": "ok", "content_view_bg": "window", "text_view_bg": "window",
        "accent_color": "accent", "accent_bg_color": "button", "window_bg_color": "window", "window_fg_color": "fg",
        "view_bg_color": "window", "view_fg_color": "fg", "headerbar_bg_color": "window", "headerbar_fg_color": "fg",
        "card_bg_color": "side", "card_fg_color": "fg", "popover_bg_color": "raised", "popover_fg_color": "fg"}


def background_name(name):
    """The name GTK 3 uses for the same colour in a window that is not in use."""
    return name.replace("theme_", "theme_unfocused_") if name.startswith("theme_") else "unfocused_" + name


def colours(mode):
    """The colours of one mode under our names and under those of GTK."""
    lines = [f"@define-color bx_{name} {value};" for name, value in COLOURS[mode].items()]
    for name, ours in NAMES.items():
        lines += [f"@define-color {name} @bx_{ours};", f"@define-color {background_name(name)} @bx_{ours};"]
    return "\n".join(lines + [f"@define-color {name} @bx_{ours};" for name, ours in MORE.items()])


def also_in_background(sheet):
    """Repeat every selector for a window that is not in use. Adwaita has its own, stronger, rules for those."""
    def widen(found):
        """The selectors of one rule, and the same ones for a window in the background."""
        selectors = [s.strip() for s in found[1].split(",")]
        every = selectors + [s + ":backdrop" for s in selectors if ":backdrop" not in s]
        return ",\n".join(every) + " {"
    parts = re.split(r"(/\*.*?\*/)", sheet, flags=re.S)
    return "".join(p if p.startswith("/*") else re.sub(r"([^{}]+?)\s*\{", lambda m: "\n" + widen(m), p) for p in parts)


def build(rules, touch, themes):
    """Write both sheets, the larger controls for a finger and the name of each theme."""
    sheet = also_in_background(rules.read_text(encoding="utf-8"))
    for name, mode, base in (("gtk", "light", "gtk-contained"), ("gtk-dark", "dark", "gtk-contained-dark")):
        start = f'@import url("resource:///org/gtk/libgtk/theme/Adwaita/{base}.css");\n'
        # Empty, or touch.css on a computer with a touch screen.
        start += '@import url("file:///run/beonux/touch-gtk3.css");\n'
        folder = themes / "Beonux/gtk-3.0"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{name}.css").write_text(start + colours(mode) + "\n" + sheet, encoding="utf-8")
        # GTK 4 apps without libadwaita ask for the same theme. Without these files a dark one would open light.
        folder = themes / "Beonux/gtk-4.0"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{name}.css").write_text(f'@import url("resource:///org/gtk/libgtk/theme/Default/{name}.css");\n', encoding="utf-8")
    (themes / "Beonux/gtk-3.0/touch.css").write_text(also_in_background(touch.read_text(encoding="utf-8")), encoding="utf-8")
    # The windows for files and for printing only know the name of a theme. This one is dark whatever they ask for.
    for version in ("gtk-3.0", "gtk-4.0"):
        folder = themes / "Beonux-dark" / version
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "gtk.css").write_text(f'@import url("../../Beonux/{version}/gtk-dark.css");\n', encoding="utf-8")
    for name in ("Beonux", "Beonux-dark"):
        (themes / name / "index.theme").write_text(
            f"[Desktop Entry]\nType=X-GNOME-Metatheme\nName={name}\nComment=The colours of Beonux for GTK 3 apps\n\n"
            f"[X-GNOME-Metatheme]\nGtkTheme={name}\n", encoding="utf-8")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    build(root / "scripts/gtk3-theme.css", root / "scripts/gtk3-touch.css",
          Path(sys.argv[1]) if len(sys.argv) > 1 else root / "mkosi.extra/usr/share/themes")
