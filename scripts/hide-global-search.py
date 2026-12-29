#!/usr/bin/env python3
"""Take "Search Everywhere" out of Files, because no index service answers it.

usage: hide-global-search.py <the program nautilus>

Its button, its line in the list of shortcuts and its key stand in the program
as plain text. Each is replaced by something of the same length, so that
nothing else moves. Searching inside a folder stays. A new version of Files
that looks different stops the build.
"""

import sys
from pathlib import Path

BUTTON = (
    b'<child type="start"><object class="GtkToggleButton">'
    b'<property name="tooltip-text" translatable="yes">Search Everywhere</property>'
    b'<property name="action-name">slot.search-global</property>'
    b'<property name="icon-name">edit-find-symbolic</property></object></child>'
)
LINE = (
    b'<child><object class="AdwShortcutsItem">'
    b'<property name="title" translatable="yes" context="shortcuts dialog">Search Everywhere</property>'
    b'<property name="accelerator">&lt;Primary&gt;&lt;Shift&gt;F</property></object></child>'
)
KEY = b"\0<control><shift>f\0"
# GTK reads "never" as a key that nobody can press.
NEVER = b"\0never".ljust(len(KEY), b"\0")
# What goes, what takes its place, and how often it is there: in the window and in the window that chooses a file.
CHANGES = ((BUTTON, b" " * len(BUTTON), 2), (LINE, b" " * len(LINE), 1), (KEY, NEVER, 1))


def hidden(program: bytes) -> bytes:
    """The same program without the search that finds nothing."""
    for old, new, times in CHANGES:
        if program.count(old) != times:
            sys.exit(f"Files has changed: {old[:60]!r} is there {program.count(old)} times, not {times}")
        program = program.replace(old, new)
    return program


if __name__ == "__main__":
    target = Path(sys.argv[1])
    target.write_bytes(hidden(target.read_bytes()))
