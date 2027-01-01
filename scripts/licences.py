#!/usr/bin/env python3
"""Who made what is in Beonux, and under which licence.

`rust DIR OUT` and `go DIR OUT` collect the licences of the libraries inside one of our
programs while it is packaged: their texts go to OUT/texts, and OUT/parts.tsv lists them.
`image ROOT` then lists everything in a finished system in usr/share/beonux/attributions.tsv,
which System Settings shows. With a file as OUT it writes there what pacman knows of each package,
for the inventory beside the image (image-sbom.py). It stops the build when something has no licence text, so what
the list says can always be read on the computer itself.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

LICENCES = Path("usr/share/licenses")
# Texts that a project leaves out of its package. The README there says where each one is from.
OURS = Path(__file__).resolve().parents[1] / "licences"
TEXTS = re.compile(r"(licen[cs]e|copying|copyright|notice|unlicense|authors|ofl)", re.IGNORECASE)
# How packages called a licence before the short names of SPDX. Arch meant "or later" by GPL and LGPL.
OLD = {
    "GPL": "GPL-2.0-or-later", "GPL2": "GPL-2.0-only", "GPL3": "GPL-3.0-only", "LGPL": "LGPL-2.1-or-later",
    "LGPL2.1": "LGPL-2.1-only", "LGPL3": "LGPL-3.0-only", "APACHE": "Apache-2.0", "Apache": "Apache-2.0",
    "EPL": "EPL-2.0", "PerlArtistic": "Artistic-1.0-Perl", "GFDL-1.3": "GFDL-1.3-or-later",
}
# These are the same words in every project, so one text serves all. Others, such as MIT, name people in the text itself.
SAME_EVERYWHERE = re.compile(r"(A?GPL|LGPL|GFDL|Apache|MPL|EPL)-\d")
# An offer that Beonux does not take: it uses Qt under the LGPL.
# The photograph behind The Wiser One, with its licence.
PHOTO = "beonux-shell/LicenseRef-Unsplash.txt"
# The name of that picture. It is behind the quote in The Wiser One, and no wallpaper.
QUOTED = "Coniferous forest treetops in thick fog"
NOT_TAKEN = {"LicenseRef-Qt-Commercial"}
# Names that tell a reader nothing. The text beside them does.
NAMELESS = re.compile(r"custom\b.*|LicenseRef-(custom|None)")
# What a text without a name says. The first one that fits counts.
SAYS = (
    ("GPL-3.0-only", r"^GNU GENERAL PUBLIC LICENSE Version 3"),
    ("FTL OR GPL-2.0-or-later", r"Freetype-Go software is subject to your choice"),
    ("Apache-2.0", r"Apache License\s+Version 2\.0"),
    ("MPL-2.0", r"Mozilla Public License,? [Vv]ersion 2\.0"),
    ("BSD-3-Clause", r"Redistribution and use.*[Nn]either the name"),
    ("BSD-2-Clause", r"Redistribution and use"),
    ("ISC", r"Permission to use, copy, modify, and(/or)? distribute"),
    ("MIT", r"Permission is hereby granted, free of charge"),
)


class Missing(Exception):
    """Something has no licence, or a licence has no text."""


def row(*fields):
    """One line of a list. A tab or an end of a line inside a field becomes a space."""
    return "\t".join(re.sub(r"\s+", " ", field).strip() for field in fields)


def keep(texts, folder):
    """Copy licence texts into a folder, each one once, and give their names there."""
    folder.mkdir(parents=True, exist_ok=True)
    names = []
    for text in sorted(texts):
        content = text.read_bytes()
        name = hashlib.sha256(content).hexdigest()[:16] + ".txt"
        (folder / name).write_bytes(content)
        names.append(name)
    return " ".join(dict.fromkeys(names))


def texts_beside(folder, library):
    """The licence texts at the top of a library's folder or in a folder for them, or the one that we keep for it."""
    here = [path for path in sorted(folder.iterdir()) if TEXTS.match(path.name)]
    texts = [text for path in here for text in ([path] if path.is_file() else sorted(path.iterdir())) if text.is_file()]
    name = library.rsplit("/", 1)[-1]
    kept = (OURS / "libraries").glob("*.txt")
    return texts or [path for path in kept if name == path.stem or name.startswith((path.stem + "-", path.stem + "_"))]


def said_by(texts):
    """The licence that a text gives, for libraries that name none."""
    for text in texts:
        words = " ".join(text.read_text(encoding="utf-8", errors="replace").split())
        for name, sign in SAYS:
            if re.search(sign, words, re.DOTALL):
                return name
    return ""


def reached(start, needs):
    """Everything that `start` needs, and what that needs in turn."""
    found, new = set(), list(start)
    while new:
        one = new.pop()
        if one not in found:
            found.add(one)
            new.extend(needs[one])
    return found


def is_of_others(package):
    """Not in the folder itself, and not from one of our repositories."""
    return bool(package["source"]) and "github.com/beonux/" not in package["source"]


def crates(metadata, only=None):
    """The packages of other people that end up in our Rust programs, or in the one named, not those that only build or test them."""
    packages = {package["id"]: package for package in metadata["packages"]}
    needs = {
        node["id"]: [need["pkg"] for need in node["deps"] if any(kind["kind"] is None for kind in need["dep_kinds"])]
        for node in metadata["resolve"]["nodes"]
    }
    programs = [member for member in metadata["workspace_members"] if only in (None, packages[member]["name"])]
    if not programs:
        raise Missing(f"{only}: there is no such program")
    outside = [packages[one] for one in reached(programs, needs) if is_of_others(packages[one])]
    return sorted(outside, key=lambda package: (package["name"], package["version"]))


def rust(folder, out, only=None):
    """The list of the Rust libraries in the programs of a folder, with those of the language itself."""
    about = subprocess.run(["rustc", "-vV"], cwd=folder, check=True, capture_output=True, text=True).stdout
    version, computer = (re.search(rf"(?m)^{name}: (\S+)$", about)[1] for name in ("release", "host"))
    own = keep([OURS / "libraries/the-rust-language.txt"], out / "texts")
    yield row("Rust", version, "MIT OR Apache-2.0", "https://www.rust-lang.org", "", own)
    command = ["cargo", "metadata", "--format-version=1", "--locked", f"--filter-platform={computer}"]
    metadata = json.loads(subprocess.run(command, cwd=folder, check=True, capture_output=True).stdout)
    for package in crates(metadata, only):
        texts = texts_beside(Path(package["manifest_path"]).parent, package["name"])
        licence = (package["license"] or said_by(texts)).replace("/", " OR ")
        address = package["repository"] or f"https://crates.io/crates/{package['name']}"
        by = ", ".join(re.sub(r"\s*<.*?>", "", author) for author in package["authors"])
        yield row(package["name"], package["version"], licence, address, by, keep(texts, out / "texts"), package.get("description") or "")


def go(folder, out):
    """The list of the Go libraries in the program of a folder, with those of the language itself."""
    say = "{{with .Module}}{{if not .Main}}{{.Path}}\t{{.Version}}\t{{.Dir}}{{end}}{{end}}"
    command = ["go", "list", "-deps", "-tags", "distro_binary withshell", "-f", say, "."]
    listed = subprocess.run(command, cwd=folder, check=True, capture_output=True, text=True).stdout
    root, version = subprocess.run(["go", "env", "GOROOT", "GOVERSION"], check=True, capture_output=True,
                                   text=True).stdout.split()
    modules = {tuple(line.split("\t")) for line in listed.splitlines() if line}
    for name, number, place in [("Go", version.removeprefix("go"), root), *sorted(modules)]:
        texts = texts_beside(Path(place), name)
        address = "https://go.dev" if name == "Go" else f"https://pkg.go.dev/{name}"
        yield row(name, number, said_by(texts), address, "", keep(texts, out / "texts"))


def fields(description):
    """What pacman keeps of a package: a name between percent signs, then its lines."""
    blocks = (block.split("\n") for block in description.strip().split("\n\n"))
    return {name.strip("%"): lines for name, *lines in blocks}


def names_in(licence):
    """The single names in an expression such as `MIT OR (Apache-2.0 WITH LLVM-exception)`."""
    return [name for name in re.split(r"\s+(?:AND|OR|WITH)\s+|[()]", licence) if name.strip()]


def shown(licences):
    """The names of a package's licences as a person reads them: today's names, and only the offers that Beonux takes."""
    names = [NAMELESS.sub("See the licence text", OLD.get(name, name)) for name in licences if name not in NOT_TAKEN]
    return ", ".join(dict.fromkeys(names))


def hold(root, folder):
    """Put the text itself where a package only links to it: the image leaves the manuals out, and the link would lead nowhere."""
    for link in [path for path in folder.rglob("*") if path.is_symlink()]:
        target = link.readlink()
        text = root / target.relative_to("/") if target.is_absolute() else link.parent / target
        if text.is_file():
            link.unlink()
            shutil.copyfile(text, link)


def common_names(name, licences, has_own, common):
    """The licences whose common text a package needs. Stops when one of them has none, or the package has no text at all."""
    names = [part for licence in licences for part in names_in(licence) if part not in NOT_TAKEN]
    wanted = [OLD.get(part, part) for part in names]
    if any(part.startswith("LGPL-3.0") for part in wanted):
        wanted.append("GPL-3.0-only")  # The LGPL adds to the GPL, and does not repeat it.
    if has_own:
        wanted = [part for part in wanted if SAME_EVERYWHERE.match(part)]
    lost = [part for part in wanted if part not in common]
    if lost or not (has_own or wanted):
        raise Missing(f"{name}: no text for {', '.join(lost) or 'its licence, and no licence'}")
    return wanted


def bring(root, name):
    """Put the texts that lie elsewhere beside a package: ours, and those of a package that has them only in its manual."""
    own, manual = root / LICENCES / name, root / "usr/share/doc" / name
    kept = [OURS / "packages" / f"{name}.txt", *(manual.iterdir() if manual.is_dir() and not own.is_dir() else ())]
    for text in kept:
        # The image leaves the manuals out, and some packages have their licence only there.
        if text.is_file() and (text.parent != manual or TEXTS.match(text.name)):
            own.mkdir(exist_ok=True)
            shutil.copyfile(text, own / text.name)


def texts_of(root, name, licences):
    """The texts of a package: its own ones, and the common ones of its licences.

    What a package brings may be only a list of authors, so a licence that is the same everywhere is always added.
    """
    own = root / LICENCES / name
    hold(root, own)
    bring(root, name)
    texts = [path for path in sorted(own.rglob("*")) if path.is_file() and path.suffix not in (".patch", ".tsv")
             and "texts" not in path.relative_to(own).parts]
    common = {path.stem: path for path in (root / LICENCES / "spdx").rglob("*.txt")}
    wanted = common_names(name, licences, bool(texts), common)
    # Our own packages bring the same text under the same name, and once is enough.
    there = {path.name for path in texts}
    return texts + [common[part] for part in dict.fromkeys(wanted) if common[part].name not in there]


def packages(root, lost):
    """One line for each package of the system, and what is missing goes into `lost`."""
    for description in sorted((root / "var/lib/pacman/local").glob("*/desc")):
        about = fields(description.read_text(encoding="utf-8"))
        name, licences = about["NAME"][0], about.get("LICENSE", [])
        try:
            texts = texts_of(root, name, licences)
        except Missing as missing:
            lost.append(str(missing))
            continue
        places = " ".join(str(text.relative_to(root / LICENCES)) for text in texts)
        address = about.get("URL", [""])[0]
        yield row("package", name, about["VERSION"][0], shown(licences), address, "", places)


def maker(name, packager):
    """Who built a package: us, CachyOS or Arch Linux. Empty when its own record does not say."""
    if (OURS.parent / "packages" / name).is_dir():
        return "beonux"
    return next((who for who, mark in (("cachyos", "cachyos"), ("arch", "@archlinux.org")) if mark in packager.lower()), "")


def without_versions(names):
    """Names of packages or of what they give, such as libssl.so, without the version behind them."""
    return [re.split(r"[<>=]", name)[0] for name in names]


def facts(root):
    """What pacman knows of each package. Their licences have today's names."""
    for description in sorted((root / "var/lib/pacman/local").glob("*/desc")):
        about = {name: lines for name, lines in fields(description.read_text(encoding="utf-8")).items() if lines}
        first = {name: lines[0] for name, lines in about.items()}
        said = [OLD.get(name, name) for name in about.get("LICENSE", []) if name not in NOT_TAKEN]
        yield {"name": first["NAME"], "base": first.get("BASE", first["NAME"]), "version": first["VERSION"], "address": first.get("URL", ""),
               "size": int(first.get("SIZE", 0)), "maker": maker(first["NAME"], first.get("PACKAGER", "")),
               "licences": said,
               "what": first.get("DESC", ""), "direct": first.get("REASON", "0") == "0",
               "needs": without_versions(about.get("DEPENDS", [])), "gives": without_versions(about.get("PROVIDES", []))}


def libraries(root):
    """Each library inside our own programs, with every program that holds it."""
    found = {}
    for listing in sorted((root / LICENCES).glob("*/parts.tsv")):
        for line in listing.read_text(encoding="utf-8").splitlines():
            name, version, licence, address, by, texts, *what = line.split("\t")
            texts = [f"{listing.parent.name}/texts/{text}" for text in texts.split()]
            library = {"name": name, "version": version, "licence": licence, "address": address, "by": by,
                       "texts": texts, "what": "".join(what), "inside": []}
            known = found.setdefault((name, version), library)
            known["inside"].append(listing.parent.name)
            known["what"] = known["what"] or library["what"]
            if not licence or not texts:
                gap = f"{name} in {listing.parent.name}: no {'text' if licence else 'licence'}"
                known.setdefault("lost", []).append(gap)
    return [found[key] for key in sorted(found)]


def parts(root, lost):
    """One line for each library inside our own programs."""
    for library in libraries(root):
        lost.extend(library.get("lost", []))
        yield row("library", *(library[name] for name in ("name", "version", "licence", "address", "by")), " ".join(library["texts"]))


def pictures(root, lost):
    """One line for each wallpaper of the image, with the person who took the photograph or drew it."""
    listing = root / LICENCES / "beonux-wallpapers/wallpapers.toml"
    about = tomllib.loads(listing.read_text(encoding="utf-8"))
    for name, picture in about["wallpapers"].items():
        if not (root / f"usr/share/beonux/wallpapers/{name}-dark.jpg").exists():
            continue
        by = picture.get("author", "")
        if not by:
            lost.append(f"{picture['title']} in beonux-wallpapers: nobody is named")
        address = picture.get("address", "https://github.com/beonux/beonux-wallpapers")
        yield row("picture", picture["title"], "", picture.get("licence", about["our_licence"]), address, by, "spdx/CC0-1.0.txt")
    if (root / LICENCES / PHOTO).exists():
        yield row("picture", QUOTED, "", "Unsplash License",
                  "https://unsplash.com/photos/4ErRQkRiOv4", "Vitalis Hirschmann", PHOTO)


def image(root):
    """The list of everything in a system. Stops when something has no licence text."""
    lost = []
    for text in (OURS / "spdx").glob("*.txt"):
        shutil.copyfile(text, root / LICENCES / "spdx" / text.name)
    lines = [*packages(root, lost), *parts(root, lost), *pictures(root, lost)]
    if lost:
        raise Missing("\n".join(lost))
    return lines


def main(words):
    """Write the list that the command line asks for."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("rust", "go", "image"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path, nargs="?")
    parser.add_argument("--only", help="of a Rust workspace, just this program")
    asked = parser.parse_args(words)
    if asked.what == "image":
        to = asked.folder / "usr/share/beonux/attributions.tsv"
        lines = image(asked.folder)
        if asked.out:
            asked.out.write_text(json.dumps(list(facts(asked.folder)), indent=1) + "\n", encoding="utf-8")
            found = libraries(asked.folder)
            asked.out.with_name("libraries.json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    else:
        to = asked.out / "parts.tsv"
        lines = list(rust(asked.folder, asked.out, asked.only) if asked.what == "rust" else go(asked.folder, asked.out))
        # Seen here, a gap costs the packaging of one program; image() would see it at the end of the whole build.
        without = [line.split("\t")[0] for line in lines if not line.split("\t")[5]]
        if without:
            raise Missing("\n".join(without))
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
    print(f"{to.name}: {len(lines)} lines")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Missing as missing:
        sys.exit(f"No licence text:\n{missing}")
