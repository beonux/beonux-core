#!/usr/bin/env python3
"""Collect the exact source of every package in an image, or say how large it is and what cannot be found.

`collect-sources.py PACKAGES OUT` reads the folder in which pacman describes the packages of the image,
var/lib/pacman/local, or the packages.json that licences.py writes while an image is built. For each of them it takes the recipe of that very version from the packaging
repositories of Arch Linux, or from CachyOS and its history, and looks for each file that the recipe names.
OUT/sources.tsv lists all of them. With --keep the files are downloaded to OUT too, and compared with the sums
in the recipe. Of a repository only the files at the point that the recipe names are kept, not its history. A file that left its place is looked for where ELSEWHERE says. With --asked only the packages count
whose licence asks for the source, and the run fails when one of them is not whole: that is what a release needs.

Nothing from a recipe is run: its .SRCINFO is read, a plain list, or the plain lines of its PKGBUILD. Nothing
is published.
"""
import argparse
import hashlib
import http.client
import json
import re
import shutil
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

from recipe_list import lines_of, list_of, sources_in, version_in
from source_history import changes_taken, fetched, holds, run, sum_of
from source_needs import LIBRARIES, at_its_point, beside, faults_of, has_no_point, uses_rust

ARCH = "https://gitlab.archlinux.org/archlinux/packaging/packages/"
CACHYOS = "https://github.com/CachyOS/CachyOS-PKGBUILDS"
CACHYOS_KERNEL = "https://github.com/CachyOS/linux-cachyos"
# Where a source is when its own address no longer answers. A sum in the recipe, a commit or a tag says that it is
# the same: volume_key has one sum at Fedora and in the recipe of Arch, and a commit has its number from its content.
# A tag can be moved, so a repository that takes the place of a sum is named by its commit.
ELSEWHERE = {
    "git+https://git.gnu.org.ua/gdbm.git": "git+https://git.savannah.gnu.org/git/gdbm.git",
    "git+https://git.0pointer.net/clone/libasyncns.git": "git+https://github.com/Cor0n4V1rus/libasyncns.git",
    "git+https://git.0pointer.net/clone/libcanberra.git": "git+https://github.com/sailfishos-mirror/libcanberra.git",
    "hg+https://hg.mozilla.org/projects/nss#tag=NSS_3_135_RTM": "git+https://github.com/nss-dev/nss.git#commit=08b07f30e0c1263a68c4206a1d4a8480c77b6513",
    "hg+https://hg.mozilla.org/projects/nss": "git+https://github.com/nss-dev/nss.git",
    "git+https://git.savannah.gnu.org/git/gnulib.git": "git+https://github.com/coreutils/gnulib.git",
    "git+https://git.savannah.gnu.org/git/": "git+https://https.git.savannah.gnu.org/git/",
    "https://www.nano-editor.org/dist/v9/": "https://ftp.gnu.org/gnu/nano/",
    "https://git.outfoxxed.me/quickshell/quickshell/archive/v0.3.2.tar.gz": "git+https://git.outfoxxed.me/quickshell/quickshell.git#commit=4f508be500dea6e5732cc3d50382a0048b17e7b1",
    "https://gitlab.freedesktop.org/xdg/shared-mime-info/-/archive/2.5.1/shared-mime-info-2.5.1.tar.bz2":
        "git+https://gitlab.freedesktop.org/xdg/shared-mime-info.git#commit=fd8ab89c20093f1bfba8fa9e302ba584fffd0fd7",
    "svn+http://svn.code.sf.net/": "svn+https://svn.code.sf.net/",
    "https://gmplib.org/download/gmp/": "https://ftp.gnu.org/gnu/gmp/",
    "https://releases.pagure.org/volume_key/volume_key-0.3.12.tar.xz":
        "https://src.fedoraproject.org/repo/pkgs/volume_key/volume_key-0.3.12.tar.xz/sha512/"
        "d056154c9b9d23e4eb661946dd59ed97e116903a3afcff9d9e29258408082f33dcbb69958724143f6bf191a3da488a03b6c02af287790990ed6459e29d66553c"
        "/volume_key-0.3.12.tar.xz",
}
# So many changes of a recipe are looked at for a version.
CHANGES = 40
OURS = Path(__file__).resolve().parents[1] / "packages"
# Licences that ask for the source beside the program.
ASKS = re.compile(r"GPL|MPL|EUPL|CDDL|[CEI]PL|OSL|CECILL|CPAL|QPL|APSL|RPL|Sleepycat", re.IGNORECASE)
# An address of any other kind could read a file of this computer.
KINDS = {"https", "http", "ftp", "git", "git+https", "git+http", "svn+https", "svn+http"}
# What a server can do to a download.
WRONG = (OSError, ValueError, http.client.HTTPException)
PATIENCE = 60
# Seconds between two recipes, and when the server says that it was asked too often.
REST, LONG_REST, TRIES = 1, 90, 20
ABOUT = """The source of every part of this Beonux whose licence asks for it.

sources.tsv names each file, where it came from, and whether its sum is the one in the recipe.
recipes/ has the recipe that builds each package, and files/ what the recipe asks for.
A file NAME-VERSION.tar.gz holds all files of one version of a repository, in a folder of its own, without the history.
So its own sum is not the one in the recipe: that one was compared before the file was packed.
A file NAME-COMMIT.patch is a change that the recipe takes out of the history of that repository, or takes back.
A file that ends in .crate is a library in Rust that the program holds.
libimagequant has no list of its libraries, so the .lock beside its recipe has our reckoning, and says how it was made.
"""
# How often a package that is not whole is asked for again: a server may only be down for a moment.
ROUNDS = 3
ONE = threading.Lock()


@dataclass(frozen=True)
class Package:
    """A recipe makes one or more packages. `asks` when the licence of one of them asks for the source."""

    base: str
    version: str
    asks: bool

    @property
    def place(self):
        """Its folder. Two versions of one recipe never share one."""
        return f"{self.base}-{self.version.replace(':', '-')}"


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
        if re.search(r"/|^\.", base) or "/" in version:
            sys.exit(f"{base!r} {version!r} is no package: its name would lead out of the folder.")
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
    folder = recipes / package.place
    if fits(folder, package):
        return folder
    shutil.rmtree(folder, ignore_errors=True)
    if (OURS / package.base).is_dir():
        shutil.copytree(OURS / package.base, folder, dirs_exist_ok=True)
        return folder if has_list(folder, package.version) else None
    # pacman asks CachyOS before Arch, so a recipe that both have in this version is the one of CachyOS, with its changes.
    for listing in cachyos.get(package.base, ()):
        if version_in(listing.read_text(encoding="utf-8")) == package.version:
            return Path(shutil.copytree(listing.parent, folder))
    if any(from_history(listing.parent, package, folder) for listing in cachyos.get(package.base, ())):
        return folder
    shutil.rmtree(folder, ignore_errors=True)
    if not clone_recipe(package, folder) and fits(folder, package):
        return folder
    shutil.rmtree(folder, ignore_errors=True)
    return None


def fits(folder, package):
    """Whether a folder has the recipe of this version, also of the one that Arch had before CachyOS built it again."""
    return any(has_list(folder, version) for version in (package.version, tag(package.version)))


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
        return False
    listing.write_text(made, encoding="utf-8")
    return True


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
        wanted = answer.headers.get("Content-Length")
    wrong = "the download broke off" if wanted and int(wanted) != size else ""
    if source.sum and whole.hexdigest() != source.sum:
        wrong = wrong or "another sum than in the recipe"
    if wrong:
        part.unlink()
        raise ValueError(wrong)
    part.rename(to / source.name)
    return size


def state(source, folder, way, to):
    """What became of one file: its size, and "found" or why not."""
    scheme = source.address.partition("://")[0] if "://" in source.address else ""
    if not scheme:
        there = folder / source.name
        own = there.is_file() and there.resolve().is_relative_to(folder.resolve())
        return (there.stat().st_size, "with the recipe") if own else (0, "missing: not with its recipe")
    if scheme not in KINDS:
        return 0, f"missing: {scheme} is no address that is asked"
    if scheme.startswith("git"):
        return repository(source, way, to)
    if scheme.startswith("svn"):
        return subversion(source, way, to)
    try:
        return way(source, to), "found" if source.sum else "found, not compared"
    except WRONG as wrong:
        return 0, f"missing: {type(wrong).__name__} {wrong}"


def repository(source, way, to):
    """A source that is a repository: whether its tag or commit is there. Its size is only known when it is taken."""
    address, _, point = source.address.removeprefix("git+").partition("#")
    address, point = address.partition("?")[0], point.partition("?")[0].partition("=")[2]
    if way is not take:
        return (0, "missing: no answer") if git("ls-remote", "--quiet", "--", address, "HEAD") else (0, "found, a repository")
    return cloned(source, address, point or "HEAD", to / f"{source.name}.git")


def taken(source, address, point, there):
    """Whether a repository is here with the version that a source names, after asking for it."""
    if holds(there, point) or fetched(source, there) == "" and holds(there, point):
        return True
    # A server may not give one version alone. Then it is the whole history.
    shutil.rmtree(there, ignore_errors=True)
    # Only a clone that came to its end gets the name: one that was stopped would pass for it the next time.
    part = there.with_name(f"{there.name}.part")
    shutil.rmtree(part, ignore_errors=True)
    if git("clone", "--quiet", "--bare", "--", address, str(part)):
        return False
    part.rename(there)
    return True


def cloned(source, address, point, there):
    """Take a repository, and see whether it has the point that the recipe names, with the sum that it gives."""
    if not taken(source, address, point, there):
        return 0, "missing: no answer"
    # A project may keep files out of its archives. makepkg reckons with all of them, and a source is all of them.
    (there / "info").mkdir(exist_ok=True)
    (there / "info/attributes").write_text("* -export-subst -export-ignore\n", encoding="utf-8")
    if git("-C", str(there), "cat-file", "-e", f"{point}^{{commit}}"):
        return 0, "missing: no such commit"
    if source.sum and sum_of(there, point, source.kind) != source.sum:
        return 0, "missing: another sum than in the recipe"
    kept = there.with_name(f"{source.name}-{point.replace('/', '-')}.tar.gz")
    if git("-C", str(there), "archive", "--format=tar.gz", f"--prefix={source.name}/", f"--output={kept.resolve()}", point):
        return 0, "missing: its files cannot be packed"
    size = kept.stat().st_size
    # A commit has its name from what is in it. A tag can be moved.
    return size, "found" if source.sum or re.fullmatch(r"[0-9a-f]{40,64}", point) else "found, not compared"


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
            return export(address, revision, to / source.name), "found, not compared"
        return (0, "found, a repository") if pages(address, revision) else (0, "missing: an empty folder")
    except WRONG as wrong:
        return 0, f"missing: {type(wrong).__name__} {wrong}"


def here_or_elsewhere(source, folder, way, to):
    """One file, at its own address or where ELSEWHERE says: its size, what became of it, and the address."""
    size, said = state(source, folder, way, to)
    old = next((old for old in ELSEWHERE if source.address.startswith(old)), None)
    if said.startswith("missing") and old:
        other = replace(source, address=source.address.replace(old, ELSEWHERE[old], 1))
        if other.address.startswith("git+") and not old.startswith("git+"):
            # The sum is that of an archive that Git makes in another way. Its commit says which version it is.
            other = replace(other, sum="")
        size, second = state(other, folder, way, to)
        if not second.startswith("missing"):
            return size, f"{second}, elsewhere", other.address
        said = f"{said}; elsewhere {second}"
    return size, said, source.address


def not_whole(lines):
    """The names of the packages that lack a part of their source. A signature beside it is none, and stays in the list."""
    return {line[0] for line in lines if line[5].startswith("missing") and not line[3].endswith((".asc", ".sig", ".sign"))}


def files_of(package, folder, way, to):
    """What became of each file that a recipe names, and of what our own programs hold beside that."""
    def about(source):
        """One file: its name, its size, what became of it, and its address."""
        size, said, address = here_or_elsewhere(source, folder, way, to)
        return [package.base, package.version, "yes" if package.asks else "no", source.name, str(size), said, address]

    named = sources_in((folder / ".SRCINFO").read_text(encoding="utf-8"))
    lines = [about(source) for source in named]
    if way is not take or not_whole(lines):
        return lines
    for place in (place for place, source in enumerate(named) if has_no_point(source)):
        named[place], lines[place] = with_its_point(named[place], named, to, about)
    return lines + more_of(package, folder, named, to, about)


def with_its_point(source, named, to, about):
    """A repository for which the recipe names no version, at the one that the program names, and its line."""
    found = at_its_point(source, named, to)
    line = about(found or source)
    (to / f"{source.name}-HEAD.tar.gz").unlink(missing_ok=True)
    return (found, line) if found else (source, [*line[:4], "0", "missing: no version is named", source.address])


def more_of(package, folder, named, to, about):
    """What a program holds beside the files of its list, and why nobody could say that this is all."""
    def line(name, size, said, address):
        """One more file of this package."""
        return [package.base, package.version, "yes" if package.asks else "no", name, str(size), said, address]

    ours, rust = (OURS / package.base).is_dir(), uses_rust(folder)
    if (own := LIBRARIES / f"{package.place}.lock").is_file():
        shutil.copy(own, folder)
    more = dict.fromkeys(beside(named, to, ours, rust, package.place))
    lines = [line("PKGBUILD", 0, f"missing: {fault}", "") for fault in (() if ours else faults_of(folder, rust, more))]
    lines += [line(*change) for change in changes_taken(folder, named, to)]
    return lines + [about(one) for one in more]


def collect(package, out, cachyos, way):
    """The lines of one package."""
    row = [package.base, package.version, "yes" if package.asks else "no", "-", "0"]
    if not package.asks and (OURS / package.base).is_dir():
        return [[*row, "ours", f"packages/{package.base}/PKGBUILD"]]
    folder = recipe(package, out / "recipes", cachyos)
    if folder is None:
        return [[*row, "missing: no recipe of this version", ""]]
    to = out / "files" / package.place
    if way is take:
        to.mkdir(parents=True, exist_ok=True)
    return files_of(package, folder, way, to) or [[*row, "with the recipe", ""]]


def summed(title, rows):
    """One group of packages in a line."""
    size = sum(int(line[4]) for line in rows)
    loose = sum("not compared" in line[5] for line in rows)
    recipes, lost = ({(line[0], line[1]) for line in rows if line[5].startswith(start)} for start in ("", "missing"))
    return f"{title}: {len(recipes)} recipes, {size / 1e9:.2f} GB, {len(lost)} incomplete, {loose} files without a sum to compare"


def report(lines):
    """What the list says, in a few lines."""
    asked = [line for line in lines if line[2] == "yes"]
    reasons = Counter(line[5].partition(" http")[0] for line in lines if line[5].startswith("missing"))
    return [summed("All packages", lines), summed("Whose licence asks for the source", asked),
            *(f"  {number:4} {reason}" for reason, number in reasons.most_common())]


def silent(place):
    """The licences that are taken not to ask for the source, so that a person can read whether that is right."""
    return sorted({licence for _, _, licences in described(place) for licence in licences if not ASKS.search(licence)})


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


def whole(package, collected):
    """The lines of one package, asked for again when a server did not answer."""
    lines = collected(package)
    for _ in range(ROUNDS - 1):
        if not not_whole(lines):
            break
        time.sleep(LONG_REST)
        lines = collected(package)
    return lines


def without_history(lines, files):
    """Throw the repositories of a package away once its files are kept: their history is many times as large."""
    for there in files.glob("*.git"):
        shutil.rmtree(there)
    return lines


def gather(asked):
    """The lines of all packages, eight asked for at a time."""
    (asked.out / "recipes").mkdir(parents=True, exist_ok=True)
    cachyos = recipes_of_cachyos(asked.out)
    with ThreadPoolExecutor(8) as many:
        way = take if asked.keep else look
        wanted = [package for package in installed(asked.packages) if package.asks or not asked.asked]
        found = many.map(lambda package: without_history(whole(package, lambda one: collect(one, asked.out, cachyos, way)),
                                                         asked.out / "files" / package.place), wanted)
        return [line for some in found for line in some]


def main(words):
    """Read the command line and write the list. Returns why a release has to stop, or nothing."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("packages", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--keep", action="store_true", help="download the files too")
    parser.add_argument("--asked", action="store_true", help="only what a licence asks for, and fail when something is missing")
    asked = parser.parse_args(words)
    lines = gather(asked)
    (asked.out / "sources.tsv").write_text("".join("\t".join(line) + "\n" for line in lines), encoding="utf-8")
    (asked.out / "README.txt").write_text(ABOUT, encoding="utf-8")
    print("\n".join([*report(lines), f"Taken not to ask: {', '.join(silent(asked.packages))}"]))
    lost = sorted(not_whole(lines)) if asked.asked else []
    print("".join(f"{line[0]}: {line[3]}: {line[5]}\n" for line in lines if line[0] in lost and line[5].startswith("missing")), end="")
    return f"Not whole: {', '.join(lost)}. sources.tsv says which file and why." if lost else None


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
