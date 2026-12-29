#!/usr/bin/env python3
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Compare the pages of the Settings that the image gets with the approved order, before an image is built.

The gate of a finished image makes the same comparison, an hour later.
"""
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://raw.githubusercontent.com/beonux/beonux-settings/{}/src/core/src/pages.rs"


def fetch(address):
    """The text at this address."""
    with urllib.request.urlopen(address, timeout=30) as answer:
        return answer.read().decode()


def pinned(root=ROOT):
    """The commit of beonux-settings that the image is built from."""
    recipe = (root / "packages/beonux-system-settings/PKGBUILD").read_text(encoding="utf-8")
    return re.search(r"^_settings=(\w{40})$", recipe, re.M)[1]


def approved(root=ROOT):
    """The order that the owner approved, from the rules of the gate."""
    rules = (root / "proofs/BeonuxGate/Rules.lean").read_text(encoding="utf-8")
    return re.findall(r'"([\w-]+)"', re.search(r"def pageOrder .*?\[(.*?)\]", rules, re.S)[1])


def main(get=fetch):
    """Say where the two differ."""
    built = re.findall(r'\bpage\(\s*"([\w-]+)"', get(SOURCE.format(pinned())))
    order = approved()
    if built != order:
        raise SystemExit(f"Settings and proofs/BeonuxGate/Rules.lean differ.\nSettings: {built}\nApproved: {order}")
    print(f"The {len(order)} pages of Settings are in the approved order.")


if __name__ == "__main__":
    sys.exit(main())
