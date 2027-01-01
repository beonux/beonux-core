"""Read what a recipe of Arch Linux, or the lock file of a program in Rust, says about its sources. Nothing is run."""
import itertools
import re
import shlex
import tomllib
from dataclasses import dataclass

SUMS = {"b2sums": "blake2b", "sha512sums": "sha512", "sha384sums": "sha384", "sha256sums": "sha256", "sha224sums": "sha224",
        "sha1sums": "sha1", "md5sums": "md5"}
# A recipe is of no use here without these.
NEEDED = re.compile(rf"source|pkgver$|pkgrel$|epoch$|{'|'.join(SUMS)}")


@dataclass(frozen=True)
class Source:
    """One file that a recipe names, under the name that it gives it, with the kind of its sum and the sum."""

    name: str
    address: str
    kind: str = ""
    sum: str = ""


def fields(description):
    """What pacman keeps of a package: a name between percent signs, then its lines."""
    blocks = (block.split("\n") for block in description.strip().split("\n\n"))
    return {name.strip("%"): lines for name, *lines in blocks}


def filled(text, values):
    """The text with each name replaced by its value."""
    text = re.sub(r"\$(?:\{(\w+)\}|(\w+))", lambda name: values.get(name[1] or name[2], name[0]), text)
    if "$" in text or "`" in text:
        raise ValueError(text)
    return text


def list_of(recipe):
    """What a .SRCINFO would say, from the plain lines of a PKGBUILD. Nothing is run: a value that has to be reckoned
    leaves the whole list empty, so that no half list passes for a whole one."""
    values, lines = {}, []
    for name, many, one in re.findall(r"(?ms)^(\w+)=(?:\((.*?)\)[ \t]*(?:#[^\n]*)?$|([^(\n][^\n]*)$)", recipe):
        needed = NEEDED.match(name)
        try:
            if one:
                values[name] = filled(" ".join(words_of(one)), values)
            elif needed:
                lines += [f"{name} = {filled(word, values)}" for part in words_of(many) for word in spread(part)]
        except ValueError:
            if needed:
                return ""
    head = [f"{name} = {values[name]}" for name in ("pkgver", "pkgrel", "epoch") if name in values]
    return "\n".join([*head, *lines, ""])


def words_of(text):
    """The words of a line as a shell reads them. A note begins with a sign at the start of a word, not inside an address."""
    return shlex.split(re.sub(r"(?m)(^|\s)#.*$", r"\1", text))


def spread(word):
    """`a{,.sig}` stands for `a` and `a.sig`."""
    parts = re.split(r"(?<!\$)\{([^{}]*,[^{}]*)\}", word)
    choices = [part.split(",") if place % 2 else [part] for place, part in enumerate(parts)]
    return ["".join(choice) for choice in itertools.product(*choices)]


def lines_of(listing):
    """The names and values of a .SRCINFO, in their order."""
    pairs = (line.strip().partition(" = ") for line in listing.splitlines())
    return [(name, value) for name, sign, value in pairs if sign]


def version_in(listing):
    """The version in a .SRCINFO, as pacman writes it."""
    said = dict(reversed(lines_of(listing)))
    epoch = f"{said['epoch']}:" if "epoch" in said else ""
    return f"{epoch}{said.get('pkgver')}-{said.get('pkgrel')}"


def sum_for(lines, suffix, place, many):
    """The strongest sum that a list gives for its file at this place. SKIP is no sum."""
    for kind, method in SUMS.items():
        sums = [value for name, value in lines if name == kind + suffix]
        if len(sums) == many and sums[place] != "SKIP":
            return method, sums[place]
    return "", ""


def sources_in(listing):
    """Every file that a .SRCINFO names for this kind of computer, with the strongest sum that it gives."""
    lines, found = lines_of(listing), []
    for suffix in ("", "_x86_64"):
        named = [value for name, value in lines if name == f"source{suffix}"]
        for place, value in enumerate(named):
            name, sign, address = value.partition("::")
            address = address if sign else value
            name = (name if sign else address.partition("#")[0].partition("?")[0]).rstrip("/").rsplit("/", 1)[-1]
            found.append(Source(name, address, *sum_for(lines, suffix, place, len(named))))
    return found


def crates_in(lock):
    """Every library that a Cargo.lock names, where crates.io or its own repository has it."""
    for one in tomllib.loads(lock).get("package", []):
        place, name = one.get("source", ""), f"{one['name']}-{one['version']}"
        if place.startswith("git+"):
            address, _, commit = place.partition("#")
            yield Source(name, f"{address.partition('?')[0]}#commit={commit}")
        elif place:
            yield Source(f"{name}.crate", f"https://static.crates.io/crates/{one['name']}/{name}.crate", "sha256", one["checksum"])
