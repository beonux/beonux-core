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

# What a recipe may say when it fetches more than its list names. The libraries of Rust are read from Cargo.lock, and
# submodules come from files of the list, as makepkg gives them. curl and wget are names of packages too.
FETCHES = re.compile(r"\b(cargo vendor|go mod|go get|go build|npm (?:ci|i|install)|pnpm|yarn|pip install|git clone|(?:curl|wget)(?=\b.*://))\b")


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


def fetched_unseen(folder):
    """The words of a recipe that fetch what no list names: nobody could say then that the source is whole."""
    recipe = folder / "PKGBUILD"
    lines = recipe.read_text(encoding="utf-8").splitlines() if recipe.is_file() else []
    plain = "\n".join(line.partition(" #")[0] for line in lines if not re.match(r"\s*(#|\w*depends|pkgdesc|')", line))
    return sorted(set(FETCHES.findall(plain)))


def beside(named, folder, to, ours):
    """What the sources of a recipe need beside themselves. The recipe of somebody else says whether it builds with Rust."""
    rust = re.search(r"^\s*makedepends\w* = (cargo|rust)\b", (folder / ".SRCINFO").read_text(encoding="utf-8"), re.MULTILINE)
    for source in named:
        if ours and source.address.startswith("git+"):
            yield from submodules(source, to)
        if ours or rust:
            yield from libraries(source, to)
