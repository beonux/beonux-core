"""Write a CycloneDX inventory of the packages in an image.

The manifest of mkosi says what is in the image. packages.json, which licences.py writes
during the build, says where each package is from, its licences and its size.
"""
import argparse
import json
from pathlib import Path
from urllib.parse import quote


def licences(package):
    """The licences as CycloneDX wants them: one SPDX expression, or a list of names."""
    said, known = package["licences"], package["known"]
    if len(said) == 1 and said == known:
        return [{"expression": said[0]}]
    # An id is one that SPDX gave out. LicenseRef-x is a project's own word.
    ids = {name for name in known if " " not in name and not name.startswith("LicenseRef-")}
    return [{"license": {"id" if name in ids else "name": name}} for name in said]


def component(package, about):
    """One package. Without a known maker it has no address of its own (purl): a guess would be wrong."""
    sort = {"name": "beonux:package:type", "value": package["type"]}
    size = {"name": "beonux:package:installed-size", "value": str(about["size"])}
    machine = {"name": "beonux:package:architecture", "value": package["architecture"]}
    part = {"type": "library", "name": package["name"], "version": package["version"],
            "licenses": licences(about), "properties": [machine, sort, size]}
    if about["maker"]:
        name, version = quote(package["name"], safe=""), quote(package["version"], safe="")
        part["purl"] = f"pkg:alpm/{about['maker']}/{name}@{version}?arch={quote(package['architecture'], safe='')}"
        part["bom-ref"] = part["purl"]
    if about["address"]:
        part["externalReferences"] = [{"type": "website", "url": about["address"]}]
    return part


def image_bom(manifest, about):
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
        "components": [component(package, known[package["name"], package["version"]]) for package in manifest["packages"]],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("packages", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = image_bom(json.loads(args.manifest.read_text()), json.loads(args.packages.read_text()))
    args.output.write_text(json.dumps(result, indent=2) + "\n")
