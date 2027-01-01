#!/usr/bin/env python3
"""Pack what collect-sources.py kept into files that GitHub takes.

`pack-sources.py SOURCE OUT` writes OUT/sources-1.tar, sources-2.tar and so on. Each one is whole by itself and holds
the files of whole packages; the first one has the list and the recipes too. GitHub takes files under 2 GiB.
"""
import sys
import tarfile
from pathlib import Path

LIMIT = 1_900_000_000
# What a tar file adds to each file at most: its names, and the rest of its last block.
AROUND = 4096


def size_of(place):
    """How much room a file or a folder takes in a tar file, at most."""
    inside = place.rglob("*") if place.is_dir() else ()
    return sum(AROUND + (one.lstat().st_size if one.is_file() else 0) for one in (place, *inside))


def shared_out(places, limit):
    """The places in groups, in their order, none of them larger than the limit."""
    groups, room = [], 0
    for place in places:
        size = size_of(place)
        if size > limit:
            sys.exit(f"{place.name} alone takes {size / 1e9:.2f} GB, and GitHub takes no such file.")
        if size > room:
            groups.append([])
            room = limit
        groups[-1].append(place)
        room -= size
    return groups


def main(words):
    """Write the files and say how large each one is."""
    if len(words) != 2:
        sys.exit("usage: pack-sources.py SOURCE OUT")
    source, out = map(Path, words)
    places = [source / "README.txt", source / "sources.tsv", source / "recipes", *sorted((source / "files").iterdir())]
    for number, group in enumerate(shared_out(places, LIMIT), 1):
        packed = out / f"sources-{number}.tar"
        with tarfile.open(packed, "w") as files:
            for place in group:
                files.add(place, place.relative_to(source), filter=lambda one: None if one.name.endswith("/.git") else one)
        print(f"{packed.name}: {packed.stat().st_size / 1e9:.2f} GB, {len(group)} parts")


if __name__ == "__main__":
    main(sys.argv[1:])
