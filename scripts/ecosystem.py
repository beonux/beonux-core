#!/usr/bin/env python3
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Keep one list of every Beonux repository, the same in every README.

    ecosystem.py check             the README beside this script has the list
    ecosystem.py write FOLDER...   put the list into these READMEs
    ecosystem.py online BRANCH     every public repository is listed, and shows the list
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "docs/ECOSYSTEM.md"
# The list as it stands in a README: its first sentence, and the table after it.
SHOWN = re.compile(r"(?:^Start with the \[.*\n\n)?^\| (?:Area \| Repository|Component \| Purpose) \|.*\n(?:\|.*\n)+", re.M)
SECTION = re.compile(r"^## The .* ecosystem\n.*?(?=^---$|\Z)", re.M | re.S)


def wanted(root=ROOT):
    """The list, from its one source."""
    return (root / SOURCE).read_text(encoding="utf-8").split("<!-- list -->\n")[1].split("<!-- end -->")[0]


def names(text):
    """The repositories in a list."""
    return re.findall(r"^\| \[([^\]]+)\]", text, re.M)


def with_list(readme, text):
    """The README with the list at the place of the one it has, or at the end of its section."""
    section = SECTION.search(readme)
    if not section:
        raise SystemExit("No section for the ecosystem in this README")
    old = section.group()
    new = SHOWN.sub(lambda _: text, old, count=1) if SHOWN.search(old) else f"{old.rstrip()}\n\n{text}\n"
    return readme[:section.start()] + new + readme[section.end():]


def fetch(address):
    """What GitHub answers; nothing when there is no such page. A server that is busy is asked again, twice."""
    for wait in (2, 10, None):
        try:
            with urllib.request.urlopen(address, timeout=30) as answer:
                return answer.read().decode()
        except urllib.error.HTTPError as why:
            if why.code == 404:
                return ""
            if why.code < 500 or wait is None:
                raise
            time.sleep(wait)


def faults(branch, text, get=fetch):
    """What is wrong with the list and with the READMEs, on this branch or on the default one."""
    listed = names(text)
    repositories = json.loads(get("https://api.github.com/orgs/beonux/repos?type=public&per_page=100"))
    public = {found["name"]: found for found in repositories}
    # Nobody can change an archived one any more: it may be missing from the list, and its README is as it is.
    alive = {name: found for name, found in public.items() if not found["archived"]}
    found = [f"{name} is public, and not in {SOURCE}" for name in sorted(alive.keys() - set(listed))]
    found += [f"{name} is in {SOURCE}, and not public" for name in listed if name not in public]
    for name in listed:
        if name not in alive or not alive[name]["size"]:
            continue
        for ref in (branch, alive[name]["default_branch"]):
            pages = (get(f"https://raw.githubusercontent.com/beonux/{name}/{ref}/{path}README.md") for path in ("", "profile/"))
            shown = [page for page in pages if page]
            if shown:
                break
        if not any(text in page for page in shown):
            found.append(f"The README of {name} does not show the list")
    return found


def main(words):
    """Do what the first word says."""
    text = wanted()
    match words:
        case ["check"]:
            found = [] if text in (ROOT / "README.md").read_text(encoding="utf-8") else ["README.md does not show the list"]
        case ["write", *folders] if folders:
            for page in (Path(folder) / "README.md" for folder in folders):
                page.write_text(with_list(page.read_text(encoding="utf-8"), text), encoding="utf-8")
            return
        case ["online", branch]:
            found = faults(branch, text)
        case _:
            raise SystemExit(__doc__)
    if found:
        raise SystemExit("\n".join(found))
    print(f"The list has {len(names(text))} repositories.")


if __name__ == "__main__":
    main(sys.argv[1:])
