#!/usr/bin/env python3
"""Compare what two builds put into /usr: compare-builds.py FIRST SECOND, each a folder with the files.txt and sums.txt
of an artifact "seen". Says which files differ and in what, and ends with 1 when any does."""
import hashlib
import json
import sys
import tarfile
from pathlib import Path

WHAT = ("rights", "owner", "date", "kind", "target")
INSTALL = "./share/beonux/install/files.tar.zst"
INSIDE = "install-files.json"


def installer_files(stream):
    """Read the tar once. Record member order, metadata and checksums without extracting files."""
    entries = {}
    with tarfile.open(fileobj=stream, mode="r|") as archive:
        for index, item in enumerate(archive):
            if item.name in entries:
                raise ValueError(f"Repeated installer archive member: {item.name}")
            row = {"order": index, "rights": item.mode, "owner": [item.uid, item.gid, item.uname, item.gname],
                   "date": item.mtime, "kind": item.type.decode("ascii"), "target": item.linkname,
                   "device": [item.devmajor, item.devminor]}
            if item.pax_headers:
                headers = json.dumps(item.pax_headers, sort_keys=True).encode()
                row["extended headers"] = hashlib.sha256(headers).hexdigest()
            if item.isfile():
                with archive.extractfile(item) as content:
                    row["content"] = hashlib.file_digest(content, "sha256").hexdigest()
            entries[item.name] = row
    return entries


def told(folder):
    """What each file is and what is in it, by its path."""
    files = {}
    for line in (folder / "files.txt").read_text(encoding="utf-8").splitlines():
        rights, owner, date, kind, rest = line.split(" ", 4)
        # A link is written as its own path and the one it leads to. Only the last is empty in other files.
        path, _, target = rest.rpartition(" ")
        files[path] = {"rights": rights, "owner": owner, "date": date, "kind": kind, "target": target}
    for line in (folder / "sums.txt").read_text(encoding="utf-8").splitlines():
        total, path = line.split("  ", 1)
        if total.startswith("\\"):
            # How sha256sum writes a name that has a backslash of its own.
            total, path = total[1:], path.replace("\\\\", "\\")
        files[path]["content"] = total
    return files


def differences(first, second, fields=(*WHAT, "content")):
    """One line for each file that is not the same in both."""
    for path in sorted(first.keys() | second.keys()):
        if path not in first or path not in second:
            yield f"only in the {'second' if path not in first else 'first'}: {path}"
        elif unlike := [name for name in fields if first[path].get(name) != second[path].get(name)]:
            yield f"{', '.join(unlike)}: {path}"


def main(arguments):
    """Print the differences, and their number last."""
    if arguments == ["--installer-list"]:
        print(json.dumps(installer_files(sys.stdin.buffer), sort_keys=True, indent=1))
        return False
    if len(arguments) != 2:
        raise SystemExit(__doc__)
    a, b = map(Path, arguments)
    first, second = told(a), told(b)
    found = list(differences(first, second))
    if first.get(INSTALL) != second.get(INSTALL) and (a / INSIDE).is_file() and (b / INSIDE).is_file():
        fields = (*WHAT, "order", "device", "extended headers", "content")
        nested = list(differences(json.loads((a / INSIDE).read_text()), json.loads((b / INSIDE).read_text()), fields))
        print("\n".join([*(f"inside installer archive: {line}" for line in nested), f"{len(nested)} installer members differ"]))
    print("\n".join([*found, f"{len(found)} files differ"]))
    return bool(found)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
