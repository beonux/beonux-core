#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Which packages of others each lockfile holds. The list may only get shorter.

Every Cargo.lock that git knows is read, so a new one cannot be forgotten. `dependency-baseline.txt` holds one line
for each package, as `lockfile::package`. A package that is not in it fails the run, and so does a line whose package
is gone. A new package needs the owner's word first, by its name; docs/DEPENDENCIES.md says why each is here.

Usage:
    scripts/dependency_count.py            # compare with the list
    scripts/dependency_count.py --update   # take out the lines whose package is gone
"""
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "dependency-baseline.txt"
OURS = "git+https://github.com/beonux/"


def packages(lockfile, text):
    """The packages in one lockfile that come from somewhere else, whatever their version."""
    return {f"{lockfile}::{package['name']}" for package in tomllib.loads(text).get("package", [])
            if not package.get("source", OURS).startswith(OURS)}


def held():
    """The packages in every lockfile that git knows."""
    names = subprocess.run(["git", "ls-files", "*Cargo.lock"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    return set().union(*(packages(name, (ROOT / name).read_text(encoding="utf-8")) for name in names))


def faults(now, allowed):
    """What to repair, in words."""
    return [f"{one}: new. It needs the owner's word first" for one in sorted(now - allowed)] + \
           [f"{one}: gone. Run scripts/dependency_count.py --update" for one in sorted(allowed - now)]


def main(arguments):
    """Compare, or shorten the list. Returns the exit status."""
    now, allowed = held(), set(BASELINE.read_text(encoding="utf-8").split())
    if arguments == ["--update"]:
        allowed &= now
        BASELINE.write_text("".join(f"{one}\n" for one in sorted(allowed)), encoding="utf-8")
    wrong = faults(now, allowed)
    print("\n".join(wrong) or f"[dependencies] {len(now)} packages of others, none new.")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
