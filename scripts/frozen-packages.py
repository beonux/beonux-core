#!/usr/bin/env python3
"""Build an image twice from the very same packages, although the servers of Arch and CachyOS move on every day.

usage: frozen-packages.py keep FOLDER LIST CACHE...
       frozen-packages.py check FOLDER LIST
       frozen-packages.py unpack ARCHIVE FOLDER LIST
       frozen-packages.py config FOLDER LIST CONF ADDRESS

keep    copy every package that a build fetched from CACHE to FOLDER/<store>, each store with the list that pacman reads,
        and write LIST: one line for each file, with its sum. CACHE also holds what the stores said of their packages.
check   every file of LIST is in FOLDER with its sum, and there is no other one
unpack  copy only the regular files that LIST names from ARCHIVE, and expose FOLDER after all checksums match
config  let CONF, the settings of pacman, ask ADDRESS for the stores that LIST names, and nobody else. Each package
        gets its signature as a file beside it, because pacman asks for one

The signature that Arch or CachyOS made for a package stays in the list of its store, or in the file that came with the
package when the list has none. pacman goes on checking it.
"""
import base64
import hashlib
import io
import os
import re
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path


def sum_of(path):
    """The sum of a file, read in pieces."""
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def descriptions(folders):
    """What each store says of its packages: store, folder in the list and text, by the name of the file."""
    found = {}
    for folder in folders:
        # The cache of a build also holds the keys of pacman, with files that are called .db and are no list.
        for listing in filter(tarfile.is_tarfile, sorted([*folder.rglob("*.db"), *folder.rglob("*.files")])):
            with tarfile.open(listing) as entries:
                for entry in entries:
                    if entry.isfile() and entry.name.endswith("/desc"):
                        text = entries.extractfile(entry).read()
                        # A name with a slash would put a file beside the store.
                        name = re.search(rb"%FILENAME%\n([^/\n]+)\n", text)[1].decode()
                        found.setdefault(name, {})[listing.stem] = (entry.name, text)
    return found


def write_list(path, entries):
    """The list of a store as pacman reads it. Two runs over the same packages write the same file."""
    with tarfile.open(path, "w", format=tarfile.PAX_FORMAT) as listing:
        for name, text in sorted(entries):
            about = tarfile.TarInfo(name)
            about.size = len(text)
            listing.addfile(about, io.BytesIO(text))


def archives(caches):
    """Every package file in the caches, each name once."""
    found = {path.name: path for cache in caches for path in cache.rglob("*.pkg.tar.*") if path.suffix != ".sig"}
    return [found[name] for name in sorted(found)]


def stores_of(archive, known):
    """The stores that have exactly this file, with what they say of it."""
    total = sum_of(archive).encode()
    return {store: entry for store, entry in known.get(archive.name, {}).items() if total in entry[1]}


def signature_beside(archive, entries):
    """The file with the signature of a package, when a store leaves it out of its list."""
    left_out = any(b"%PGPSIG%" not in text for _, text in entries.values())
    return archive.with_name(f"{archive.name}.sig") if left_out else None


def put(folder, places):
    """Copy each package into its stores, and give each store its list."""
    stores = {}
    for archive, there in places.items():
        for store, entry in there.items():
            (folder / store).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(archive, folder / store / archive.name)
            if signature := signature_beside(archive, {store: entry}):
                shutil.copyfile(signature, folder / store / signature.name)
            stores.setdefault(store, []).append(entry)
    for store, entries in stores.items():
        write_list(folder / store / f"{store}.db", entries)


def fault_of(places):
    """Why these packages cannot be kept: one that no store knows, or one whose signature is gone."""
    strange = [archive.name for archive, there in places.items() if not there]
    if strange or not places:
        return f"No store knows these packages: {', '.join(strange) or 'there are none'}"
    beside = filter(None, (signature_beside(archive, there) for archive, there in places.items()))
    missing = [file.name for file in beside if not file.is_file()]
    return f"These signatures are missing: {', '.join(missing)}" if missing else None


def keep(folder, listing, *caches):
    """Copy the packages of a build, and write down what they are."""
    if folder.exists() and any(folder.iterdir()):
        return f"{folder} is not empty, and what lies there would be written down as well"
    known = descriptions(caches)
    places = {archive: stores_of(archive, known) for archive in archives(caches)}
    if fault := fault_of(places):
        return fault
    put(folder, places)
    listing.write_text("".join(f"{line}\n" for line in lines_of(folder)), encoding="utf-8")
    return None


def lines_of(folder):
    """Every file with its sum, as sha256sum writes it. A link or a pipe is no file of a store, and no list names one."""
    lines = []
    for path in sorted(folder.rglob("*")):
        plain = not path.is_symlink()
        # Nobody can say what is in a folder that does not open, so it counts as strange.
        if not (plain and path.is_dir() and os.access(path, os.R_OK | os.X_OK)):
            lines.append(f"{sum_of(path) if plain and path.is_file() else 'no-file'}  {path.relative_to(folder)}")
    return lines


def wanted_by(listing):
    """The lines of the list, without what it says of itself."""
    return {line for line in listing.read_text(encoding="utf-8").splitlines() if not line.startswith("#")}


def check(folder, listing):
    """Compare the files with the list of this repository."""
    wanted = wanted_by(listing)
    wrong = sorted(line.split()[-1] for line in wanted ^ set(lines_of(folder)))
    return f"Not the packages of {listing}: {', '.join(dict.fromkeys(wrong))}" if wrong or not wanted else None


def copy_locked_files(archive, allowed):
    """Copy bytes to the paths named by the lock, ignoring permissions and ownership in the tar headers."""
    with tarfile.open(archive, "r|") as bundle:
        for member in bundle:
            if member.isdir():
                continue
            path = allowed.pop(member.name, None)
            if path is None or not member.isfile():
                return f"Unexpected package entry: {member.name}"
            path.parent.mkdir(exist_ok=True)
            with bundle.extractfile(member) as source, path.open("xb") as target:
                shutil.copyfileobj(source, target)
    return None


def unpack(archive, folder, listing):
    """Use the repository's lock for destination paths. A partial or wrong archive leaves no package store."""
    if os.path.lexists(folder):
        return f"{folder} already exists"
    with tempfile.TemporaryDirectory(dir=folder.parent) as work:
        root = Path(work) / "stores"
        root.mkdir()
        allowed = {}
        for line in wanted_by(listing):
            name = line.partition("  ")[2]
            parts = name.split("/")
            if len(parts) != 2 or {"", ".", ".."}.intersection(parts):
                return f"Unexpected package path in {listing}"
            allowed[f"stores/{name}"] = root / name
        if fault := copy_locked_files(archive, allowed) or check(root, listing):
            return fault
        root.rename(folder)
    return None


def write_signatures(store):
    """The signature of each package, out of the list of its store. Returns the packages that have none."""
    unsigned = []
    for name, said in descriptions([store]).items():
        signature = re.search(rb"%PGPSIG%\n(.+)\n", said[store.name][1])
        if signature:
            (store / f"{name}.sig").write_bytes(base64.b64decode(signature[1], validate=True))
        elif not (store / f"{name}.sig").is_file():
            unsigned.append(name)
    return unsigned


def config(folder, listing, conf, address):
    """Keep the order of the stores and every other setting. A store that the list does not name is left out."""
    named = sorted({line.split("  ", 1)[1].split("/")[0] for line in wanted_by(listing)})
    if unsigned := [name for store in named for name in write_signatures(folder / store)]:
        return f"Nobody signed these packages: {', '.join(unsigned)}"
    head, *stores = re.split(r"(?m)^(?=\[)", conf.read_text(encoding="utf-8"))
    kept = [head]
    for store in stores:
        name = re.match(r"\[(.+)\]", store)[1]
        if name == "options":
            kept.append(store)
        elif name in named:
            kept.append(f"[{name}]\nServer = {address}/{name}\n\n")
    conf.write_text("".join(kept), encoding="utf-8")
    return None


def main(words):
    """Read the command line. Returns why something is wrong, or nothing."""
    match words:
        case ["keep", folder, listing, _, *_]:
            return keep(Path(folder), Path(listing), *map(Path, words[3:]))
        case ["unpack", archive, folder, listing]:
            return unpack(Path(archive), Path(folder), Path(listing))
        case ["check", folder, listing]:
            return check(Path(folder), Path(listing))
        case ["config", folder, listing, conf, address]:
            return config(Path(folder), Path(listing), Path(conf), address)
    return __doc__


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
