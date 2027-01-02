"""Write a CycloneDX inventory of the packages in an image.

The manifest of mkosi says what is in the image. packages.json, which licences.py writes
during the build, says where each package is from, its licences and its size. The archives
are the files that the build installed: each part gets the SHA-256 of its own.
"""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import quote

from inventory import plain


def licences(package):
    """The licences as CycloneDX wants them: one SPDX expression, or a list of names."""
    said = package["licences"]
    known = [name for name in said if plain(name)]
    if len(said) == 1 and said == known:
        return [{"expression": said[0]}]
    # An id is one that SPDX gave out.
    ids = {name for name in known if " " not in name}
    return [{"license": {"id" if name in ids else "name": name}} for name in said]


def digests(folders):
    """The SHA-256 of every package archive, by the name of its file without the ending. One name must mean one file."""
    found = {}
    for folder in folders:
        for path in sorted(folder.rglob("*.pkg.tar*")):
            name, ending = path.name.split(".pkg.tar", 1)
            if ending.endswith(".sig"):
                continue
            with path.open("rb") as file:
                digest = hashlib.file_digest(file, "sha256").hexdigest()
            if found.setdefault(name, digest) != digest:
                raise ValueError(f"Two different files are called {name}")
    return found


def component(package, about, archives):
    """One package. Without a known maker it has no address of its own (purl): a guess would be wrong."""
    sort = {"name": "beonux:package:type", "value": package["type"]}
    size = {"name": "beonux:package:installed-size", "value": str(about["size"])}
    machine = {"name": "beonux:package:architecture", "value": package["architecture"]}
    part = {"type": "library", "name": package["name"], "version": package["version"],
            "licenses": licences(about), "properties": [machine, sort, size]}
    part["hashes"] = [{"alg": "SHA-256", "content": package_digest(package, archives)}]
    if about["maker"]:
        name, version = quote(package["name"], safe=""), quote(package["version"], safe="")
        part["purl"] = f"pkg:alpm/{about['maker']}/{name}@{version}?arch={quote(package['architecture'], safe='')}"
        part["bom-ref"] = part["purl"]
    if about["address"]:
        part["externalReferences"] = [{"type": "website", "url": about["address"]}]
    return part


def package_digest(package, archives):
    """Prefer the exact package architecture. A plain PC name can also stand for its feature level."""
    stem = f"{package['name']}-{package['version']}-"
    arch = package["architecture"]
    if stem + arch in archives:
        return archives[stem + arch]
    levels = {"x86_64_v2", "x86_64_v3", "x86_64_v4"}
    alternatives = levels if arch == "x86_64" else {"x86_64"} if arch in levels else set()
    matches = {archives[stem + other] for other in alternatives if stem + other in archives}
    if len(matches) > 1:
        raise ValueError(f"Several PC architectures match {stem}{arch}")
    if not matches:
        raise ValueError(f"No archive was found for {package['name']} {package['version']} ({arch})")
    return matches.pop()


def image_bom(manifest, about, archives):
    """The inventory. A package that nothing is known of stops the build. mkosi removes some after packages.json is written."""
    if manifest.get("manifest_version") != 1 or not manifest.get("packages"):
        raise ValueError("Expected mkosi manifest version 1 with installed packages")
    known = {(package["name"], package["version"]): package for package in about}
    lost = {(package["name"], package["version"]) for package in manifest["packages"]} - known.keys()
    if lost:
        raise ValueError(f"Nothing is known of {sorted(lost)}")
    config = manifest["config"]
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "version": 1,
        "metadata": {"component": {
            "type": "operating-system",
            "name": config["name"],
            "version": config["version"],
        }},
        "components": [component(package, known[package["name"], package["version"]], archives) for package in manifest["packages"]],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("packages", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("archives", type=Path, nargs="+", help="folders with the package files that were installed")
    args = parser.parse_args()
    result = image_bom(json.loads(args.manifest.read_text()), json.loads(args.packages.read_text()), digests(args.archives))
    args.output.write_text(json.dumps(result, indent=2) + "\n")
