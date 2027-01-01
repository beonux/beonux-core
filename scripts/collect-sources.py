#!/usr/bin/env python3
"""Collect the exact source of every package in an image, or say how large it is and what cannot be found.

`collect-sources.py PACKAGES OUT` reads the folder in which pacman describes the packages of the image,
var/lib/pacman/local, or the packages.json that licences.py writes while an image is built. For each of them it takes the recipe of that very version from the packaging
repositories of Arch Linux, or from CachyOS and its history, and looks for each file that the recipe names.
OUT/sources.tsv lists all of them. With --keep the files are downloaded to OUT too, and compared with the sums
in the recipe. A file that left its place is looked for where ELSEWHERE says. With --asked only the packages count
whose licence asks for the source, and the run fails when one of them is not whole: that is what a release needs.

Nothing from a recipe is run: its .SRCINFO is read, a plain list, or the plain lines of its PKGBUILD. Nothing
is published.
"""
import argparse
import hashlib
import itertools
import json
import re
import shlex
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

ARCH = "https://gitlab.archlinux.org/archlinux/packaging/packages/"
CACHYOS = "https://github.com/CachyOS/CachyOS-PKGBUILDS"
CACHYOS_KERNEL = "https://github.com/CachyOS/linux-cachyos"
# Where a source is when its own address no longer answers. A sum in the recipe, a commit or a tag says that it is
# the same: volume_key has one sum at Fedora and in the recipe of Arch, and a commit has its number from its content.
ELSEWHERE = {
    "git+https://git.gnu.org.ua/gdbm.git": "git+https://git.savannah.gnu.org/git/gdbm.git",
    "git+https://git.0pointer.net/clone/libasyncns.git": "git+https://github.com/Cor0n4V1rus/libasyncns.git",
    "git+https://git.0pointer.net/clone/libcanberra.git": "git+https://github.com/sailfishos-mirror/libcanberra.git",
    "hg+https://hg.mozilla.org/projects/nss": "git+https://github.com/nss-dev/nss.git",
    "git+https://git.savannah.gnu.org/git/": "git+https://https.git.savannah.gnu.org/git/",
    "https://www.nano-editor.org/dist/v9/": "https://ftp.gnu.org/gnu/nano/",
    "svn+http://svn.code.sf.net/": "svn+https://svn.code.sf.net/",
    "https://releases.pagure.org/volume_key/volume_key-0.3.12.tar.xz":
        "https://src.fedoraproject.org/repo/pkgs/volume_key/volume_key-0.3.12.tar.xz/sha512/"
        "d056154c9b9d23e4eb661946dd59ed97e116903a3afcff9d9e29258408082f33dcbb69958724143f6bf191a3da488a03b6c02af287790990ed6459e29d66553c"
        "/volume_key-0.3.12.tar.xz",
}
# So many changes of a recipe are looked at for a version.
CHANGES = 40
OURS = Path(__file__).resolve().parents[1] / "packages"
SUMS = {"b2sums": "blake2b", "sha512sums": "sha512", "sha384sums": "sha384", "sha256sums": "sha256", "sha224sums": "sha224",
        "sha1sums": "sha1", "md5sums": "md5"}
# Licences that ask for the source beside the program.
ASKS = re.compile(r"GPL|MPL|EUPL|CDDL|EPL|OSL|CECILL", re.IGNORECASE)
PATIENCE = 60
# Seconds between two recipes, and when the server says that it was asked too often.
REST, LONG_REST, TRIES = 1, 90, 20
# How often a package that is not whole is asked for again: a server may only be down for a moment.
ROUNDS = 3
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


def described(place):
    """The recipe, the version and the licences of each package, from pacman's folder or from packages.json."""
    if place.is_file():
        for one in json.loads(place.read_text(encoding="utf-8")):
            yield one["base"], one["version"], one["licences"]
        return
    for description in sorted(place.glob("*/desc")):
        about = fields(description.read_text(encoding="utf-8"))
        yield about.get("BASE", about["NAME"])[0], about["VERSION"][0], about.get("LICENSE", [])


def installed(place):
    """The recipes behind the packages of an image, each one once."""
    found = {}
    for base, version, licences in described(place):
        found[base, version] = found.get((base, version), False) or bool(ASKS.search(" ".join(licences)))
    return [Package(*key, asks) for key, asks in sorted(found.items())]


def project(base):
    """The name of a repository there: signs that an address cannot have are written in another way, as pkgctl does."""
    name = re.sub(r"([a-zA-Z0-9]+)\+([a-zA-Z]+)", r"\1-\2", base).replace("+", "plus")
    name = re.sub(r"[_-]{2,}", "-", re.sub(r"[^a-zA-Z0-9_.-]", "-", name))
    return "unix-tree" if name == "tree" else name


def tag(version):
    """The tag of a version. CachyOS builds a recipe of Arch again as 1.2-3.1, which is 1.2-3 there."""
    return re.sub(r"-(\d+)\.\d+$", r"-\1", version).replace(":", "-")


def run(*command):
    """Run a program without a question. Returns what went wrong, or nothing, and what it said."""
    try:
        ended = subprocess.run(command, check=False, capture_output=True, stdin=subprocess.DEVNULL, timeout=600)
    except FileNotFoundError:
        return f"{command[0]} is not on this computer", ""
    wrong = ended.stderr.decode(errors="replace") or f"{command[0]} failed" if ended.returncode else ""
    return wrong, ended.stdout.decode(errors="replace")


def git(*words):
    """Run git, and return what went wrong: nothing when it worked."""
    return run("git", "-c", "credential.helper=", "-c", "core.askPass=true", *words)[0]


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
    if not clone_recipe(package, folder) and has_list(folder, tag(package.version)):
        return folder
    for listing in cachyos.get(package.base, ()):
        if version_in(listing.read_text(encoding="utf-8")) == package.version:
            return listing.parent
    return next((folder for listing in cachyos.get(package.base, ()) if from_history(listing.parent, package, folder)), None)


def from_history(theirs, package, folder):
    """Take the recipe out of the history of CachyOS, which keeps every version it had."""
    _, commits = run("git", "-C", str(theirs), "log", f"-{CHANGES}", "--format=%H", "--", ".")
    for commit in commits.split():
        _, recipe = run("git", "-C", str(theirs), "show", f"{commit}:./PKGBUILD")
        if version_in(list_of(recipe)) != package.version:
            continue
        with tempfile.TemporaryDirectory() as aside:
            packed = Path(aside) / "recipe.tar"
            wrong = git("-C", str(theirs), "archive", f"--output={packed}", commit, ".")
            if not wrong:
                with tarfile.open(packed) as files:
                    files.extractall(folder, filter="data")
        return not wrong and has_list(folder, package.version)
    return False


def has_list(folder, version):
    """Whether a recipe has a list that fits its version. A missing or an old one is made from its PKGBUILD."""
    listing, recipe = folder / ".SRCINFO", folder / "PKGBUILD"
    if listing.is_file() and version_in(listing.read_text(encoding="utf-8")).replace(":", "-") == version.replace(":", "-"):
        return True
    made = list_of(recipe.read_text(encoding="utf-8")) if recipe.is_file() else ""
    if version_in(made).replace(":", "-") != version.replace(":", "-"):
        return listing.is_file()
    listing.write_text(made, encoding="utf-8")
    return True


def list_of(recipe):
    """What a .SRCINFO would say, from the plain lines of a PKGBUILD. Nothing is run: a value that has to be reckoned
    leaves the whole list empty, so that no half list passes for a whole one."""
    values, lines = {}, []

    def filled(text):
        """The text with each name replaced by its value."""
        text = re.sub(r"\$(?:\{(\w+)\}|(\w+))", lambda name: values.get(name[1] or name[2], name[0]), text)
        if "$" in text or "`" in text:
            raise ValueError(text)
        return text

    for name, many, one in re.findall(r"(?ms)^(\w+)=(?:\((.*?)\)[ \t]*(?:#[^\n]*)?$|([^(\n][^\n]*)$)", recipe):
        is_list = re.match(rf"source|{'|'.join(SUMS)}", name)
        try:
            if one:
                values[name] = filled(" ".join(words_of(one)))
            words = [filled(word) for part in words_of(many) for word in spread(part)] if is_list else []
        except ValueError:
            if is_list or name in ("pkgver", "pkgrel", "epoch"):
                return ""
            continue
        lines += [f"{name} = {word}" for word in words]
    head = [f"{name} = {values[name]}" for name in ("pkgver", "pkgrel", "epoch") if name in values]
    return "\n".join([*head, *lines, ""])


def words_of(text):
    """The words of a line as a shell reads them. A note begins with a sign at the start of a word, not inside an address."""
    return shlex.split(re.sub(r"(?m)(^|\s)#.*$", r"\1", text))


def spread(word):
    """`a{,.sig}` stands for `a` and `a.sig`."""
    parts = re.split(r"(?<!\$)\{([^{}]*,[^{}]*)\}", word)
    choices = [part.split(",") if place % 2 else [part] for place, part in enumerate(parts)]
    return ["".join(choice) for choice in itertools.product(*choices)]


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
    if scheme.startswith("svn"):
        return subversion(source, way, to)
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


def pages(address, revision):
    """The names in a folder of Subversion, as its server lists them for a browser. A folder ends with a slash."""
    with ask(f"{address}/?p={revision}", "GET") as answer:
        names = re.findall(r'<li><a href="([^"?]+)\?p=\d+">', answer.read().decode(errors="replace"))
    names = [urllib.parse.unquote(name) for name in names if name != "../"]
    if strange := [name for name in names if name.startswith(".") or "/" in name.rstrip("/") or not name.strip("/")]:
        raise ValueError(f"a strange name: {strange[0]!r}")
    return names


def export(address, revision, to):
    """Take a folder of Subversion over the web, in one revision, so that nobody needs the program for it."""
    size = 0
    to.mkdir(exist_ok=True)
    for name in pages(address, revision):
        there = f"{address}/{urllib.parse.quote(name.rstrip('/'))}"
        if name.endswith("/"):
            size += export(there, revision, to / name.rstrip("/"))
            continue
        with ask(f"{there}?p={revision}", "GET") as answer:
            size += (to / name).write_bytes(answer.read())
    return size


def subversion(source, way, to):
    """A folder in a Subversion repository, in the revision that the recipe names."""
    address, _, revision = source.address.removeprefix("svn+").partition("#revision=")
    try:
        if way is take:
            return export(address, revision, to / source.name), "found"
        return (0, "found, a repository") if pages(address, revision) else (0, "missing: an empty folder")
    except (OSError, ValueError) as wrong:
        return 0, f"missing: {type(wrong).__name__} {wrong}"


def here_or_elsewhere(source, folder, way, to):
    """One file, at its own address or where ELSEWHERE says: its size, what became of it, and the address."""
    size, said = state(source, folder, way, to)
    old = next((old for old in ELSEWHERE if source.address.startswith(old)), None)
    if said.startswith("missing") and old:
        other = replace(source, address=source.address.replace(old, ELSEWHERE[old], 1))
        size, second = state(other, folder, way, to)
        if not second.startswith("missing"):
            return size, f"{second}, elsewhere", other.address
        said = f"{said}; elsewhere {second}"
    return size, said, source.address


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
        size, said, address = here_or_elsewhere(source, folder, way, to)
        lines.append([*row, source.name, str(size), said, address])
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


def recipes_of_cachyos(out):
    """Every list of files of CachyOS by the name of its recipe. The history comes along, without its files."""
    found = {}
    for name, address in (("cachyos", CACHYOS), ("cachyos-kernel", CACHYOS_KERNEL)):
        theirs = out / name
        if not theirs.is_dir() and git("clone", "--quiet", "--filter=blob:none", "--", address, str(theirs)):
            sys.exit("The recipes of CachyOS cannot be fetched.")
        for listing in theirs.rglob(".SRCINFO"):
            found.setdefault(dict(lines_of(listing.read_text(encoding="utf-8"))).get("pkgbase"), []).append(listing)
    return found


def not_whole(lines):
    """The names of the packages that lack a part of their source. A signature beside it is none, and stays in the list."""
    return {line[0] for line in lines if line[5].startswith("missing") and not line[3].endswith((".asc", ".sig", ".sign"))}


def whole(package, collected):
    """The lines of one package, asked for again when a server did not answer."""
    lines = collected(package)
    for _ in range(ROUNDS - 1):
        if not not_whole(lines):
            break
        time.sleep(LONG_REST)
        lines = collected(package)
    return lines


def main(words):
    """Read the command line, ask eight at a time, and write the list. Returns what a release lacks."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("packages", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--keep", action="store_true", help="download the files too")
    parser.add_argument("--asked", action="store_true", help="only what a licence asks for, and fail when something is missing")
    asked = parser.parse_args(words)
    (asked.out / "recipes").mkdir(parents=True, exist_ok=True)
    cachyos = recipes_of_cachyos(asked.out)
    with ThreadPoolExecutor(8) as many:
        way = take if asked.keep else look
        wanted = [package for package in installed(asked.packages) if package.asks or not asked.asked]
        found = many.map(lambda package: whole(package, lambda one: collect(one, asked.out, cachyos, way)), wanted)
        lines = [line for some in found for line in some]
    (asked.out / "sources.tsv").write_text("".join("\t".join(line) + "\n" for line in lines), encoding="utf-8")
    print("\n".join(report(lines)))
    return sorted(not_whole(lines)) if asked.asked else []


if __name__ == "__main__":
    if missing := main(sys.argv[1:]):
        sys.exit(f"Not whole: {', '.join(missing)}. sources.tsv says which file and why.")
