#!/usr/bin/env python3
"""Collect the exact source of every package in an image, or say how large it is and what cannot be found.

`collect-sources.py PACKAGES OUT` reads the folder in which pacman describes the packages of the image,
var/lib/pacman/local. For each of them it takes the recipe of that very version from the packaging
repositories of Arch Linux, or from CachyOS, and looks for each file that the recipe names. OUT/sources.tsv
lists all of them. With --keep the files are downloaded to OUT too, and compared with the sums in the recipe.

Nothing from a recipe is run: only its .SRCINFO is read, a plain list. Nothing is published.
"""
import argparse
import hashlib
import re
import subprocess
import sys
import threading
import time
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

ARCH = "https://gitlab.archlinux.org/archlinux/packaging/packages/"
CACHYOS = "https://github.com/CachyOS/CachyOS-PKGBUILDS"
OURS = Path(__file__).resolve().parents[1] / "packages"
SUMS = {"b2sums": "blake2b", "sha512sums": "sha512", "sha384sums": "sha384", "sha256sums": "sha256", "sha224sums": "sha224",
        "sha1sums": "sha1", "md5sums": "md5"}
# Licences that ask for the source beside the program.
ASKS = re.compile(r"GPL|MPL|EUPL|CDDL|EPL|OSL|CECILL", re.IGNORECASE)
PATIENCE = 60
# Seconds between two recipes, and when the server says that it was asked too often.
REST, LONG_REST, TRIES = 1, 90, 20
ONE = threading.Lock()


@dataclass(frozen=True)
class Package:
    """A recipe makes one or more packages. `asks` when the licence of one of them asks for the source."""

    base: str
    version: str
    asks: bool


@dataclass(frozen=True)
class Source:
    """One file that a recipe names, under the name that it gives it, with the kind of its sum and the sum."""

    name: str
    address: str
    kind: str = ""
    sum: str = ""


def fields(description):
    """What pacman keeps of a package: a name between percent signs, then its lines."""
    blocks = (block.split("\n") for block in description.strip().split("\n\n"))
    return {name.strip("%"): lines for name, *lines in blocks}


def installed(folder):
    """The recipes behind the packages of an image, each one once."""
    found = {}
    for description in sorted(folder.glob("*/desc")):
        about = fields(description.read_text(encoding="utf-8"))
        key = about.get("BASE", about["NAME"])[0], about["VERSION"][0]
        found[key] = found.get(key, False) or bool(ASKS.search(" ".join(about.get("LICENSE", []))))
    return [Package(*key, asks) for key, asks in sorted(found.items())]


def project(base):
    """The name of a repository there: signs that an address cannot have are written in another way, as pkgctl does."""
    name = re.sub(r"([a-zA-Z0-9]+)\+([a-zA-Z]+)", r"\1-\2", base).replace("+", "plus")
    name = re.sub(r"[_-]{2,}", "-", re.sub(r"[^a-zA-Z0-9_.-]", "-", name))
    return "unix-tree" if name == "tree" else name


def tag(version):
    """The tag of a version. CachyOS builds a recipe of Arch again as 1.2-3.1, which is 1.2-3 there."""
    return re.sub(r"-(\d+)\.\d+$", r"-\1", version).replace(":", "-")


def git(*words):
    """Run git without a question, and return what went wrong: nothing when it worked."""
    command = ["git", "-c", "credential.helper=", "-c", "core.askPass=true", *words]
    ended = subprocess.run(command, check=False, capture_output=True, stdin=subprocess.DEVNULL, timeout=600)
    return ended.stderr.decode(errors="replace") or "git failed" if ended.returncode else ""


def clone_recipe(package, folder):
    """Take a recipe from Arch: one at a time, with a rest between two, and a long one when the server asks for it."""
    words = ("clone", "--quiet", "--depth=1", f"--branch={tag(package.version)}", "--", f"{ARCH}{project(package.base)}.git", str(folder))
    with ONE:
        for _ in range(TRIES):
            time.sleep(REST)
            wrong = git(*words)
            if "429" not in wrong:
                return wrong
            time.sleep(LONG_REST)
    sys.exit("The server of Arch Linux refuses more questions for now. Run this again later: it goes on where it stopped.")


def recipe(package, recipes, cachyos):
    """The folder with the recipe of this very version, or nothing."""
    folder = recipes / package.base
    if (folder / ".SRCINFO").is_file():
        return folder
    if not clone_recipe(package, folder) and (folder / ".SRCINFO").is_file():
        return folder
    for listing in cachyos.get(package.base, ()):
        if version_in(listing.read_text(encoding="utf-8")) == package.version:
            return listing.parent
    return None


def lines_of(listing):
    """The names and values of a .SRCINFO, in their order."""
    pairs = (line.strip().partition(" = ") for line in listing.splitlines())
    return [(name, value) for name, sign, value in pairs if sign]


def version_in(listing):
    """The version in a .SRCINFO, as pacman writes it."""
    said = dict(reversed(lines_of(listing)))
    epoch = f"{said['epoch']}:" if "epoch" in said else ""
    return f"{epoch}{said.get('pkgver')}-{said.get('pkgrel')}"


def sources_in(listing):
    """Every file that a .SRCINFO names for this kind of computer, with the strongest sum that it gives."""
    lines, found = lines_of(listing), []
    for suffix in ("", "_x86_64"):
        named = [value for name, value in lines if name == f"source{suffix}"]
        kind = next((kind for kind in SUMS if any(name == kind + suffix for name, _ in lines)), "")
        sums = [value for name, value in lines if name == kind + suffix] or ["SKIP"] * len(named)
        for value, checked in zip(named, sums, strict=True):
            name, sign, address = value.partition("::")
            address = address if sign else value
            name = (name if sign else address.partition("#")[0].partition("?")[0]).rstrip("/").rsplit("/", 1)[-1]
            found.append(Source(name, address, "" if checked == "SKIP" else SUMS[kind], "" if checked == "SKIP" else checked))
    return found


def ask(address, method):
    """Open an address on the internet."""
    request = urllib.request.Request(address, method=method, headers={"User-Agent": "beonux-collect-sources"})
    return urllib.request.urlopen(request, timeout=PATIENCE)


def look(source, _to):
    """How large a file on the internet is, without taking it."""
    with ask(source.address, "HEAD") as answer:
        return int(answer.headers.get("Content-Length") or 0)


def take(source, to):
    """Download a file, compare it with its sum, and return its size."""
    whole, size = hashlib.new(source.kind or "sha256"), 0
    part = to / f"{source.name}.part"
    with ask(source.address, "GET") as answer, part.open("wb") as file:
        while block := answer.read(1 << 20):
            size += file.write(block)
            whole.update(block)
    if source.sum and whole.hexdigest() != source.sum:
        part.unlink()
        raise ValueError("another sum than in the recipe")
    part.rename(to / source.name)
    return size


def state(source, folder, way, to):
    """What became of one file: its size, and "found" or why not."""
    scheme = source.address.partition("://")[0] if "://" in source.address else ""
    if not scheme:
        there = folder / source.name
        return (there.stat().st_size, "with the recipe") if there.is_file() else (0, "missing: not with its recipe")
    if scheme.startswith("git"):
        return repository(source, way, to)
    try:
        return way(source, to), "found"
    except (OSError, ValueError) as wrong:
        return 0, f"missing: {type(wrong).__name__} {wrong}"


def repository(source, way, to):
    """A source that is a repository: whether its tag or commit is there. Its size is only known when it is taken."""
    address, _, point = source.address.removeprefix("git+").partition("#")
    address, point = address.partition("?")[0], point.partition("?")[0].partition("=")[2]
    if way is take:
        there = to / f"{source.name}.git"
        taken = there.is_dir() or not git("clone", "--quiet", "--bare", "--", address, str(there))
        if taken and not git("-C", str(there), "cat-file", "-e", f"{point or 'HEAD'}^{{commit}}"):
            return sum(file.stat().st_size for file in there.rglob("*") if file.is_file()), "found"
        return 0, "missing: no such commit"
    return (0, "missing: no answer") if git("ls-remote", "--quiet", "--", address, "HEAD") else (0, "found, a repository")


def collect(package, out, cachyos, way):
    """The lines of one package."""
    row = [package.base, package.version, "yes" if package.asks else "no"]
    if (OURS / package.base).is_dir():
        return [[*row, "-", "0", "ours", f"packages/{package.base}/PKGBUILD"]]
    folder = recipe(package, out / "recipes", cachyos)
    if folder is None:
        return [[*row, "-", "0", "missing: no recipe of this version", ""]]
    to = out / "files" / package.base
    if way is take:
        to.mkdir(parents=True, exist_ok=True)
    lines = []
    for source in sources_in((folder / ".SRCINFO").read_text(encoding="utf-8")):
        size, said = state(source, folder, way, to)
        lines.append([*row, source.name, str(size), said, source.address])
    return lines or [[*row, "-", "0", "with the recipe", ""]]


def report(lines):
    """What the list says, in a few lines."""
    said = []
    for title, rows in (("All packages", lines), ("Whose licence asks for the source", [line for line in lines if line[2] == "yes"])):
        size = sum(int(line[4]) for line in rows)
        lost = {(line[0], line[1]) for line in rows if line[5].startswith("missing")}
        said.append(f"{title}: {len({(line[0], line[1]) for line in rows})} recipes, {size / 1e9:.2f} GB, {len(lost)} incomplete")
    reasons = Counter(line[5].partition(" http")[0] for line in lines if line[5].startswith("missing"))
    return [*said, *(f"  {number:4} {reason}" for reason, number in reasons.most_common())]


def main(words):
    """Read the command line, ask eight at a time, and write the list."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("packages", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--keep", action="store_true", help="download the files too")
    asked = parser.parse_args(words)
    (asked.out / "recipes").mkdir(parents=True, exist_ok=True)
    theirs, cachyos = asked.out / "cachyos", {}
    if not theirs.is_dir() and git("clone", "--quiet", "--depth=1", "--", CACHYOS, str(theirs)):
        sys.exit("The recipes of CachyOS cannot be fetched.")
    for listing in theirs.rglob(".SRCINFO"):
        cachyos.setdefault(dict(lines_of(listing.read_text(encoding="utf-8"))).get("pkgbase"), []).append(listing)
    with ThreadPoolExecutor(8) as many:
        way = take if asked.keep else look
        found = many.map(lambda package: collect(package, asked.out, cachyos, way), installed(asked.packages))
        lines = [line for some in found for line in some]
    (asked.out / "sources.tsv").write_text("".join("\t".join(line) + "\n" for line in lines), encoding="utf-8")
    print("\n".join(report(lines)))


if __name__ == "__main__":
    main(sys.argv[1:])
