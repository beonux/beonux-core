#!/usr/bin/env python3
"""Compare what two builds put into /usr: compare-builds.py FIRST SECOND, each a folder with the files.txt and sums.txt
of an artifact "seen". Says which files differ and in what, and ends with 1 when any does."""
import sys
from pathlib import Path

WHAT = ("rights", "owner", "date", "kind", "target")


def told(folder):
    """What each file is and what is in it, by its path."""
    files = {}
    for line in (folder / "files.txt").read_text(encoding="utf-8").splitlines():
        rights, owner, date, kind, rest = line.split(" ", 4)
        # A link is written as its own path and the one it leads to. Only the last is empty in other files.
        path, _, target = rest.rpartition(" ")
        files[path] = {"rights": rights, "owner": owner, "date": date, "kind": kind, "target": target}
    for line in (folder / "sums.txt").read_text(encoding="utf-8").splitlines():
        total, path = line.split("  ", 1)
        if total.startswith("\\"):
            # How sha256sum writes a name that has a backslash of its own.
            total, path = total[1:], path.replace("\\\\", "\\")
        files[path]["content"] = total
    return files


def differences(first, second):
    """One line for each file that is not the same in both."""
    for path in sorted(first.keys() | second.keys()):
        if path not in first or path not in second:
            yield f"only in the {'second' if path not in first else 'first'}: {path}"
        elif unlike := [name for name in (*WHAT, "content") if first[path].get(name) != second[path].get(name)]:
            yield f"{', '.join(unlike)}: {path}"


def main(arguments):
    """Print the differences, and their number last."""
    if len(arguments) != 2:
        raise SystemExit(__doc__)
    found = list(differences(*(told(Path(folder)) for folder in arguments)))
    print("\n".join([*found, f"{len(found)} files differ"]))
    return bool(found)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
