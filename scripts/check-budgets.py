#!/usr/bin/env python3
"""Hold an image to the limits in budgets.toml.

usage: check-budgets.py image FOLDER | quick FOLDER | desktop FOLDER | starts FOLDER

FOLDER is what mkosi wrote, or the results of the image test `signin` or `starts`.
A value that cannot be read counts as a fault: a limit that measures nothing holds nothing.
"""
import json
import sys
import tomllib
from pathlib import Path

LIMITS = Path(__file__).resolve().parents[1] / "budgets.toml"


def one(folder, pattern, without=()):
    """The one file with this name."""
    found = [path for path in folder.glob(pattern) if not any(word in path.name for word in without)]
    if len(found) != 1:
        raise ValueError(f"Expected one file {pattern}, found {len(found)}")
    return found[0]


def image(folder):
    """What the build made."""
    packages = json.loads(one(folder, "*.manifest").read_text(encoding="utf-8"))["packages"]
    return {"download_mb": one(folder, "*.raw.zst", (".usr",)).stat().st_size / 1e6,
            "start_file_mib": one(folder, "*.efi").stat().st_size / 2**20,
            "packages": len({package["name"] for package in packages})}


def desktop(folder):
    """What an idle desktop takes, from the list that vm_memory.py keeps."""
    first, *lines = (folder / "memory").read_text(encoding="utf-8").splitlines()
    rows = [line.split(maxsplit=2) for line in lines]
    sizes = {row[2].split()[0]: float(row[0]) for row in rows}
    return {"memory_mb": int(first.split("Mem:")[1].split()[1]), "shell_mb": sizes["dms"], "window_manager_mb": sizes["makiniri"],
            "programs": sum(int(row[2].split("×")[1].split(":")[0]) if "×" in row[2] else 1 for row in rows if not row[2].startswith("kernel:"))}


def starts(folder):
    """The middle of five starts, from the table that vm_starts.py keeps."""
    rows = [line.split("\t") for line in (folder / "starts.tsv").read_text(encoding="utf-8").splitlines()]
    middle = {row[0]: float(row[-1]) for row in rows[1:]}
    return {"system": sum(middle[f"systemd: {part}"] for part in ("kernel", "initrd", "userspace")),
            "sign_in": middle["from the password to the desktop"], "launcher": middle["Launcher, first: from Return to the window"]}


READ = {"image": image, "quick": image, "desktop": desktop, "starts": starts}


def over(kind, folder, limits):
    """Print each value beside its limit. The names of those above it."""
    found = READ[kind](folder)
    if found.keys() != limits.keys():
        raise ValueError(f"budgets.toml and the measurements name different things: {sorted(found.keys() ^ limits.keys())}")
    for name, value in found.items():
        print(f"{value:10.2f} of {limits[name]:<7} {name}")
    return [name for name, value in found.items() if value > limits[name]]


def main():
    """Stop with the names of what is too large."""
    if len(sys.argv) != 3 or sys.argv[1] not in READ:
        sys.exit(__doc__)
    kind = sys.argv[1]
    if above := over(kind, Path(sys.argv[2]), tomllib.loads(LIMITS.read_text(encoding="utf-8"))[kind]):
        sys.exit(f"FAIL: above the limit in budgets.toml: {', '.join(above)}")


if __name__ == "__main__":
    main()
