#!/usr/bin/env python3
"""Find a package without a licence text before the image is built, by the rule of licences.py.

`recipes` looks at our own recipes in packages/. It needs no network, so `make check` runs it.
`packages LISTS` looks at everything that mkosi.conf asks for, and at what that brings along. LISTS holds
one folder for each store, in the order of pacman.conf, with the unpacked `.files` lists of pacman.
The image build still has the last word: it sees the files themselves.
"""

import argparse
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("licences", Path(__file__).with_name("licences.py"))
licences = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(licences)

# A name in a list may ask for a version: `bare>=2`, `libshared.so=1-64`.
VERSION = re.compile(r"[<>=].*")
OWN_MAKEFILE = re.compile(r"make -C .* install\b")


def kept(name):
    """Whether we keep a text for this package."""
    return (licences.OURS / "packages" / f"{name}.txt").is_file()


def ours():
    """The names of the licences whose texts we bring along."""
    return {path.stem for path in (licences.OURS / "spdx").glob("*.txt")}


def gap(name, licence, has_own, common):
    """What is missing, or nothing."""
    try:
        licences.common_names(name, licence, has_own, common)
    except licences.Missing as missing:
        return [str(missing)]
    return []


def recipes():
    """What our own recipes lack, and what was looked at."""
    lost, unseen = [], []
    all_of_them = sorted((ROOT / "packages").glob("*/PKGBUILD"))
    for recipe in all_of_them:
        name, text = recipe.parent.name, recipe.read_text(encoding="utf-8")
        licence = re.findall(r"'([^']+)'", re.search(r"(?m)^license=\((.*)\)", text)[1])
        # licences.py puts the texts of libraries there, which say nothing about the program. A copy that may fail in
        # silence is no proof either.
        lines = [line for line in text.splitlines() if "licences.py" not in line and "|| true" not in line]
        places = [f"usr/share/licenses/{folder}" for folder in ("$pkgname", "${pkgname}", name)]
        installs = any(re.search(rf"{re.escape(place)}(?![\w-])", line) for line in lines for place in places)
        is_made = any(OWN_MAKEFILE.search(line) for line in lines)
        if is_made and not installs and not kept(name):
            unseen.append(name)
        # The words of these licences are the same everywhere, and the image has them.
        common = ours() | {part for words in licence for part in licences.names_in(words) if licences.SAME_EVERYWHERE.match(part)}
        lost += gap(name, licence, installs or is_made or kept(name), common)
    note = f"; not seen here, as a Makefile installs them: {', '.join(unseen)}" if unseen else ""
    return lost, f"{len(all_of_them)} recipes{note}"


def stores(lists):
    """Every package by its name, and who gives what another one needs. The first store wins."""
    found, gives = {}, {}
    for description in sorted(lists.glob("*/*/desc")):
        about = licences.fields(description.read_text(encoding="utf-8"))
        name = about["NAME"][0]
        if name not in found:
            found[name] = (about, description.with_name("files"))
            for given in about.get("PROVIDES", []):
                gives.setdefault(VERSION.sub("", given), name)
    return found, gives


def asked():
    """The packages that mkosi.conf and its parts for one kind of processor or one use name. `core/zstd` is zstd of that store."""
    names = set()
    parts = [ROOT / "mkosi.conf", ROOT / "mkosi.conf.d/x86-64.conf", ROOT / "mkosi.profiles/x86-64-v3/mkosi.conf"]
    for part in [part for part in parts if part.is_file()]:
        for block in re.findall(r"(?m)^Packages=\n((?:[ \t]+.*\n|\n)*)", part.read_text(encoding="utf-8")):
            names.update(line.strip().split("/")[-1] for line in block.splitlines() if line.strip() and not line.strip().startswith("#"))
    return names


def has_text(name, files):
    """Whether a package has a licence text of its own, in the places where licences.py looks."""
    own, manual = f"{licences.LICENCES}/{name}/", f"usr/share/doc/{name}/"
    listed = [line for line in files.read_text(encoding="utf-8").splitlines() if not line.endswith("/")]
    texts = [line for line in listed if line.startswith(own) and not line.endswith((".patch", ".tsv"))]
    in_manual = [line for line in listed if line.startswith(manual) and licences.TEXTS.match(line.removeprefix(manual))]
    return bool(texts or in_manual or kept(name))


def packages(lists):
    """What the packages of the stores lack, and what was looked at."""
    found, gives = stores(lists)
    if not found:
        return ["No lists of packages"], "nothing"
    mine = {recipe.parent.name for recipe in (ROOT / "packages").glob("*/PKGBUILD")}
    new = asked() - mine
    lost = [f"{name}: in no list" for name in sorted(new) if name not in found and name not in gives]
    _, texts = found.get("licenses", (None, None))
    spdx = re.findall(r"(?m)^usr/share/licenses/spdx/(?:.*/)?([^/\n]+)\.txt$", texts.read_text(encoding="utf-8")) if texts else []
    common, seen = ours() | set(spdx), set()
    while new:
        wanted = new.pop()
        name = wanted if wanted in found else gives.get(wanted)
        if name and name not in seen:
            seen.add(name)
            about, files = found[name]
            lost += gap(name, about.get("LICENSE", []), has_text(name, files), common)
            new |= {VERSION.sub("", need) for need in about.get("DEPENDS", [])}
    return sorted(lost), f"{len(seen)} packages"


def main(words):
    """Say what has no licence text. 1 when something has none."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    kinds = parser.add_subparsers(dest="what", required=True)
    kinds.add_parser("recipes")
    kinds.add_parser("packages").add_argument("lists", type=Path)
    choice = parser.parse_args(words)
    lost, looked = recipes() if choice.what == "recipes" else packages(choice.lists)
    if lost:
        print("No licence text. Copy it from the project to licences/packages/NAME.txt, and note in licences/README.md where it is from:",
              *lost, sep="\n", file=sys.stderr)
        return 1
    print(f"[licences] {looked}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
