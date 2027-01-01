#!/usr/bin/env python3
"""What a program is built from beside the files that its recipe names: parts of its repository, and libraries in Rust.

collect-sources.py asks this for every package. A program in Rust holds its libraries, so their source belongs to its
own, and the recipe of Arch fetches them without a word in its list of files.
"""
import re
import subprocess
import tarfile
from pathlib import Path

from recipe_list import Source, crates_in

# What a recipe may say when it fetches more than its list names. Each stands before another word: alone it can be the
# name of a package. No list of words is complete, and docs/PACKAGING.md says so.
FETCHES = re.compile(
    r"\b(cargo (?:vendor|install)|go (?:mod|get|build|install)|(?:npm|pnpm|yarn|gem|bundle|composer|cabal|stack|opam|mvn|gradle) (?=\w)"
    r"|pip3? install|meson subprojects|svn (?=\w)|hg (?=\w)|download_prerequisites|(?:curl|wget|aria2c)(?=\b.*://)"
    r"|git\b[^\n;|&]*? (?:clone(?=\b.*://)|fetch|pull)\b)")
# What these addresses give is not source: a version number, and a list of servers that the package itself is.
NO_SOURCE = ("https://archlinux.org/packages/search/json/", "https://archlinux.org/mirrorlist/")
# A change that is taken out of a history by another name than that of its commit, so nobody can tell which it was.
UNNAMED = re.compile(r"\bgit\b[^\n;|&]*? ((?:cherry-pick|revert|merge|format-patch)(?: --mainline \d| -\S+)* (?!\d |[-\"'$\\]|[0-9a-f]{40}\b)\S+)")
# The same in a list: a short name of a commit alone on its line, or all commits between two.
HALF_NAMED = re.compile(r"(?m)^\s*[\"']?([0-9a-f]{7,31}|[0-9a-f]{7,40}\.\.[0-9a-f]{7,40})[\"']?\s*(?:#.*)?$")
RUST = re.compile(r"\b(?:cargo|rust)\b")


def run(*command):
    """Run a program without a question. Returns what went wrong, or nothing, and what it said."""
    try:
        ended = subprocess.run(command, check=False, capture_output=True, stdin=subprocess.DEVNULL, timeout=600)
    except FileNotFoundError:
        return f"{command[0]} is not on this computer", ""
    except subprocess.TimeoutExpired:
        return f"{command[0]} did not end in ten minutes", ""
    wrong = ended.stderr.decode(errors="replace") or f"{command[0]} failed" if ended.returncode else ""
    return wrong, ended.stdout.decode(errors="replace")


def point_of(source, to):
    """The repository of a source that was taken, and the point in it that the recipe names."""
    point = source.address.partition("#")[2].partition("?")[0].partition("=")[2] or "HEAD"
    return to / f"{source.name}.git", point


def submodules(source, to):
    """The other repositories that a repository names as parts of itself."""
    there, point = point_of(source, to)
    _, modules = run("git", "-C", str(there), "config", f"--blob={point}:.gitmodules", "--get-regexp", r"^submodule\..*\.(path|url)$")
    about = {}
    for name, _, value in (line.partition(" ") for line in modules.splitlines()):
        module, _, key = name.rpartition(".")
        about.setdefault(module, {})[key] = value
    for module in about.values():
        _, said = run("git", "-C", str(there), "ls-tree", point, module["path"])
        if said:
            yield Source(Path(module["path"]).name, f"git+{module.get('url', '')}#commit={said.split()[2]}")


def has_no_point(source):
    """Whether a recipe names a repository and no version of it."""
    return source.address.startswith("git+") and "#" not in source.address


def at_its_point(source, named, to):
    """A repository without a version, at the commit that another one names for it. Today's files are not what was built."""
    called = {source.name, Path(source.address).name.removesuffix(".git")}
    for main in (one for one in named if one.address.startswith("git+") and one != source):
        for part in submodules(main, to):
            if called & {part.name, Path(part.address.partition("#")[0]).name.removesuffix(".git")}:
                return Source(source.name, f"{source.address}#{part.address.partition('#')[2]}")
    return None


def is_lock(name):
    """Whether a file lists the libraries of a program. What only its fuzz tests use is not in the program."""
    return Path(name).name == "Cargo.lock" and "fuzz" not in name


def locks_in_repository(source, to):
    """Every list of libraries in a repository."""
    there, point = point_of(source, to)
    _, files = run("git", "-C", str(there), "ls-tree", "-r", "--name-only", point)
    for name in filter(is_lock, files.splitlines()):
        yield run("git", "-C", str(there), "show", f"{point}:{name}")[1]


def locks_in_archive(packed):
    """Every list of libraries in a file that is an archive."""
    if not packed.is_file() or not tarfile.is_tarfile(packed):
        return
    with tarfile.open(packed) as files:
        for one in files:
            if one.isfile() and is_lock(one.name):
                yield files.extractfile(one).read().decode("utf-8")


def libraries(source, to):
    """Every library in Rust that one source names."""
    locks = locks_in_repository(source, to) if source.address.startswith("git+") else locks_in_archive(to / source.name)
    for lock in locks:
        yield from crates_in(lock)


def says_nothing(line):
    """Whether a line of a recipe runs nothing that could fetch source: a comment, a list of packages, a question."""
    return bool(re.match(r"\s*(#|\w*depends|pkgdesc|')", line)) or any(one in line for one in NO_SOURCE)


def said_in(folder, scripts="*.sh"):
    """What the recipe in a folder runs, with the scripts beside it, without its comments."""
    files = [one for pattern in ("PKGBUILD", scripts) for one in sorted(folder.glob(pattern)) if one.is_file()]
    lines = (line for one in files for line in one.read_text(encoding="utf-8", errors="replace").splitlines())
    return "\n".join(line.partition(" #")[0] for line in lines if not says_nothing(line))


def fetched_unseen(folder):
    """The words of a recipe that fetch what no list names: nobody could say then that the source is whole."""
    said = said_in(folder)
    # makepkg fetched the submodules before, and the recipe says where they lie. Without that, Git asks the internet.
    alone = {"git submodule update"} if re.search(r"submodule update", said) and not re.search(r"submodule\b.*\burl\b|submodule set-url", said) else set()
    return sorted({word.strip() for word in FETCHES.findall(said)} | alone)


def changes_taken(folder, named, to):
    """Keep each commit that a recipe names as a patch, for the files of one version lack what it takes from later ones."""
    recipe = (folder / "PKGBUILD").read_text(encoding="utf-8") if (folder / "PKGBUILD").is_file() else ""
    for source in (one for one in named if one.address.startswith("git+")):
        there, point = point_of(source, to)
        for commit in dict.fromkeys(re.findall(r"\b[0-9a-f]{40}\b", recipe)):
            wrong, patch = run("git", "-C", str(there), "show", "--first-parent", "-m", "--binary", "--full-index", "--format=fuller", commit)
            if not wrong and commit != point:
                kept = to / f"{source.name}-{commit}.patch"
                kept.write_text(patch, encoding="utf-8")
                yield kept, source.address


def unnamed_changes(folder):
    """What a recipe takes out of a history without the name of a commit. Its scripts work on copies of their own."""
    said = said_in(folder, scripts="PKGBUILD")
    return sorted({*UNNAMED.findall(said), *(HALF_NAMED.findall(said) if re.search(r"cherry-pick|revert|git show", said) else ())})


def faults_of(folder, rust, more):
    """Why nobody could say that the source is whole, as far as the recipe of somebody else shows it."""
    yield from (f"it fetches more by itself: {word}" for word in fetched_unseen(folder))
    yield from (f"a change without the name of its commit: {words}" for words in unnamed_changes(folder))
    if rust and not more and re.search(r"\bcargo \w", said_in(folder)):
        yield "no list of its libraries in Rust"


def uses_rust(folder):
    """Whether a recipe builds with Rust. Its list may lack the word, as the one that we make of a PKGBUILD does."""
    return any(RUST.search((folder / name).read_text(encoding="utf-8")) for name in (".SRCINFO", "PKGBUILD") if (folder / name).is_file())


def beside(named, to, ours, rust):
    """What the sources of a recipe need beside themselves."""
    for source in named:
        if ours and source.address.startswith("git+"):
            yield from submodules(source, to)
        if ours or rust:
            yield from libraries(source, to)
