#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""What Beonux is made of, as one list that a person can search.

    scripts/inventory.py FOLDER VERSION DATE [OUT...]

FOLDER holds what licences.py writes while an image is built: packages.json, libraries.json and attributions.tsv.
parts.toml, beside mkosi.conf, says in plain words what each part does that we ask for, and why it is there. A part
without its words stops the build. The search in System Settings and the one on the website read the result.
"""
import json
import re
import sys
import tomllib
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

FORMAT = 1
WORDS = Path(__file__).resolve().parents[1] / "parts.toml"
KINDS = ("app", "desktop", "system", "driver", "firmware", "font", "picture", "library", "tool")
# What a part is that nobody described, by its name. The first one that fits counts.
KIND_BY_NAME = (("firmware", r"linux-firmware|-ucode$|sof-firmware"), ("font", r"font|^gsfonts"),
                ("driver", r"^(mesa|vulkan|libva|libdrm|linux-)"), ("library", r""))
PAGES = {
    "arch": "https://archlinux.org/packages/?name={}",
    "cachyos": "https://packages.cachyos.org/?search={}",
    "beonux": "https://github.com/beonux/beonux-core/tree/main/packages/{}",
}

# Where the owner of Beonux keeps what they wrote.
OURS = re.compile(r"https://github\.com/(beonux|sebastienrousseau)/")
# Names that SPDX does not have, so nobody can look them up there.
NOT_SPDX = re.compile(r"\bcustom\b|\bLicenseRef-|(^|[ (])BSD($|[ )])")


def plain(licence):
    """Whether SPDX has every name in an expression."""
    return bool(licence) and not NOT_SPDX.search(licence)


def kind_of(name):
    """What sort of part this is, by its name."""
    return next(kind for kind, sign in KIND_BY_NAME if re.search(sign, name))


def in_languages(about, field):
    """A text of parts.toml by language: `what` is English, `what_fr` French."""
    return {language: about[key] for language, key in (("en", field), ("fr", f"{field}_fr")) if key in about}


def needed_by(packages):
    """For each package the names of those that ask for it, by its own name or by something that it gives."""
    givers = defaultdict(set)
    for package in packages:
        for name in (package["name"], *package["gives"]):
            givers[name].add(package["name"])
    asked = defaultdict(set)
    for package in packages:
        for need in package["needs"]:
            for giver in givers[need] - {package["name"]}:
                asked[giver].add(package["name"])
    return asked


def one_licence(licences):
    """All licences of a package in one expression. Two in one need brackets."""
    return " AND ".join(f"({name})" if " OR " in name and len(licences) > 1 else name for name in licences)


def told(about):
    """Why a part is here, the words that find it, and its name for people: what is known of them."""
    fields = {field: in_languages(about, key) for field, key in (("why", "why"), ("words", "words"), ("names", "name"))}
    return {field: texts for field, texts in fields.items() if texts}


def of_package(package, about, askers, texts):
    """One package of the system."""
    name = package["name"]
    part = {
        "id": f"package/{name}", "name": about.get("name", name), "version": package["version"],
        "kind": about.get("kind") or kind_of(name),
        "what": in_languages(about, "what") or {"en": package["what"]},
        "licence": one_licence(package["licences"]), "licence_known": plain(one_licence(package["licences"])),
        "source": package["address"], "maker": package["maker"], "ours": package["maker"] == "beonux",
        "direct": bool(about), "needed_by": sorted(askers), "size": package["size"], "texts": texts,
    }
    if package["maker"] in PAGES:
        part["package"] = PAGES[package["maker"]].format(quote(name))
    part.update(told(about))
    if "language" in about:
        part["language"] = about["language"]
    return part


def of_library(library, about):
    """One library inside our own programs. A few have a sentence of ours."""
    name = library["name"]
    go = library["address"].startswith(("https://pkg.go.dev/", "https://go.dev"))
    page = "https://pkg.go.dev/" if go else "https://crates.io/crates/"
    part = {
        "id": f"library/{name}/{library['version']}", "name": name, "version": library["version"], "kind": "library",
        "what": in_languages(about, "what") or ({"en": library["what"]} if library["what"] else {}),
        "licence": library["licence"], "licence_known": plain(library["licence"]), "source": library["address"], "maker": library["by"],
        "ours": bool(OURS.match(library["address"])), "direct": False, "needed_by": [], "inside": sorted(library["inside"]),
        "language": "Go" if go else "Rust", "texts": library["texts"],
    }
    if name not in ("Go", "Rust"):
        part["package"] = page + quote(name)
    part.update(told(about))
    return part


# The picture behind the quote in The Wiser One is no wallpaper. Its name is the one in licences.py.
QUOTED = "Coniferous forest treetops in thick fog"
QUOTE = {"en": "The picture of the quote, by {}", "fr": "L’image de la citation, par {}"}


def of_picture(fields):
    """One wallpaper, from its line in attributions.tsv."""
    _, name, _, licence, address, by, texts = fields
    what = QUOTE if name == QUOTED else {"en": "A wallpaper by {}", "fr": "Un fond d’écran de {}"}
    return {"id": f"picture/{name}", "name": name, "version": "", "kind": "picture",
            "what": {language: words.format(by) for language, words in what.items()}, "licence": licence, "licence_known": plain(licence),
            "source": address, "maker": by, "ours": False, "direct": True, "needed_by": [], "texts": texts.split()}


def faults(packages, words):
    """What parts.toml says wrongly or not at all."""
    for name, about in words.items():
        for field in ("what", "why", "words", "what_fr", "why_fr", "words_fr"):
            if not about.get(field):
                yield f"{name}: no {field}"
        if about.get("kind") not in KINDS:
            yield f"{name}: kind is one of {', '.join(KINDS)}"
    for package in packages:
        if package["maker"] == "beonux" and package["name"] not in words:
            yield f"{package['name']}: ours, and not in parts.toml"


def inventory(folder, version, date, words):
    """The whole list, with a head."""
    packages = json.loads((folder / "packages.json").read_text(encoding="utf-8"))
    libraries = json.loads((folder / "libraries.json").read_text(encoding="utf-8"))
    rows = [line.split("\t") for line in (folder / "attributions.tsv").read_text(encoding="utf-8").splitlines()]
    texts = {row[1]: row[6].split() for row in rows if row[0] == "package"}
    if wrong := list(faults(packages, words)):
        raise SystemExit("parts.toml:\n" + "\n".join(wrong))
    asked = needed_by(packages)
    parts = [of_package(package, words.get(package["name"], {}), asked[package["name"]], texts[package["name"]])
             for package in packages]
    parts += [of_library(library, words.get(library["name"], {})) for library in libraries]
    parts += [of_picture(row) for row in rows if row[0] == "picture"]
    return {"format": FORMAT, "version": version, "date": date, "count": len(parts), "parts": parts}


def main(folder, version, date, *outs):
    """Write the list to each place that is named."""
    words = tomllib.loads(WORDS.read_text(encoding="utf-8"))
    whole = inventory(Path(folder), version, date, words)
    for out in outs:
        Path(out).write_text(json.dumps(whole, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"inventory.json: {whole['count']} parts")


if __name__ == "__main__":
    main(*sys.argv[1:])
