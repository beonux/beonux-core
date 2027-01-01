#!/usr/bin/env python3
"""Look whether a release may begin, and write its notes.

usage: release.py preflight TAG | open | notes TAG FOLDER

preflight  the tag fits this repository and is signed, its commit is on main, and every check of it there is green
open       no issue and no Dependabot alert is open; the owner runs it, because the token of a workflow may not read alerts
notes      the text of the release: the highlights of CHANGELOG.md, the changes as GitHub lists them, and FOLDER/SHA256SUMS

Each reason against a release is printed, not only the first.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "beonux/beonux-core"
HIGHLIGHTS = 4
# What looks at every commit that reaches main. The images are not here: the release builds and tests them itself.
CHECKS = ("ci.yml", "codeql.yml", "lean.yml")


def ask(path, *options):
    """What GitHub answers, or None when there is no such thing."""
    done = subprocess.run(["gh", "api", f"repos/{REPOSITORY}/{path}", *options], capture_output=True, text=True, check=False)
    if done.returncode and "HTTP 404" not in done.stderr:
        raise RuntimeError(f"GitHub did not answer: {done.stderr.strip()}")
    return None if done.returncode else json.loads(done.stdout)


def version():
    """The version that the images of this commit carry."""
    return re.search(r"(?m)^ImageVersion=(.+)$", (ROOT / "mkosi.conf").read_text(encoding="utf-8"))[1]


def section(number):
    """Whether this version has a date in CHANGELOG.md, and its highlights."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    found = re.search(rf"(?ms)^## \[{re.escape(number)}\] - (.+?)$(.*?)(?=^## \[|\Z)", text)
    return (bool(re.fullmatch(r"\d{4}-\d\d-\d\d", found[1])), re.findall(r"(?m)^- (.+)$", found[2].partition("### Highlights\n")[2].partition("\n#")[0])) if found else (False, [])


def tag_faults(tag):
    """What speaks against this tag."""
    if tag != f"v{version()}":
        return [f"The tag is {tag}, and the images of this commit are {version()}."]
    ref = ask(f"git/ref/tags/{tag}")
    if not ref or ref["object"]["type"] != "tag":
        return [f"{tag} is no annotated tag on GitHub."]
    about = ask(f"git/tags/{ref['object']['sha']}")
    first, place = about["message"].splitlines()[0], ask(f"compare/main...{about['object']['sha']}")
    checks = ((about["verification"]["verified"], f"The signature of {tag} is not good: {about['verification']['reason']}."),
              (first == f"beonux-core {tag}", f"The first line of the tag is {first!r}, not 'beonux-core {tag}'."),
              (place and place["status"] in ("identical", "behind"), "The commit of the tag is not on main."))
    return [fault for good, fault in checks if not good] + unchecked(about["object"]["sha"])


def unchecked(commit):
    """The checks that did not pass for this commit as the head of main. Those of another branch say nothing."""
    passed = f"runs?head_sha={commit}&branch=main&event=push&status=success"
    return [f"{check} has not passed for {commit[:12]} on main. Wait for it, or look at why it failed."
            for check in CHECKS if not (ask(f"actions/workflows/{check}/{passed}") or {}).get("total_count")]


def preflight(tag):
    """What speaks against a release with this tag."""
    dated, highlights = section(version())
    faults = tag_faults(tag)
    if not dated:
        faults.append(f"CHANGELOG.md has no dated section for {version()}.")
    # One too many would be left out without a word, and the last one is the warning.
    if not 2 <= len(highlights) <= HIGHLIGHTS:
        faults.append(f"CHANGELOG.md has {len(highlights)} highlights for {version()}, and a release has two to four.")
    return faults


def still_open():
    """Issues and alerts that have to be fixed first."""
    issues = [f"Issue {one['number']} is open: {one['title']}" for one in ask("issues?state=open&per_page=100") if "pull_request" not in one]
    return issues + [f"Dependabot alert {one['number']} is open: {one['security_advisory']['summary']}"
                     for one in ask("dependabot/alerts?state=open&per_page=100")]


def notes(tag, folder):
    """The notes in the order that the standards ask for."""
    _, bullets = section(tag.removeprefix("v"))
    made = ask("releases/generate-notes", "-f", f"tag_name={tag}")["body"]
    changes = re.sub(r"(?s)^<!--.*?-->\s*", "", made).strip()
    changed, _, link = changes.partition("**Full Changelog**")
    text = "\n\n".join(["## Highlights ⭐️", "\n".join(f"* {bullet}" for bullet in bullets), changed.strip(),
                        "## Checksums", "SHA-256 of every asset attached to this release:",
                        f"```text\n{(Path(folder) / 'SHA256SUMS').read_text(encoding='utf-8').strip()}\n```",
                        f"**Full Changelog**{link}"])
    if "\N{EM DASH}" in text:
        raise ValueError("The notes hold an em dash")
    return text


def main():
    """Print the notes, or stop with every reason against a release."""
    match sys.argv[1:]:
        case ["preflight", tag]:
            faults = preflight(tag)
        case ["open"]:
            faults = still_open()
        case ["notes", tag, folder]:
            print(notes(tag, folder))
            faults = []
        case _:
            sys.exit(__doc__)
    if faults:
        sys.exit("\n".join(["No release:", *faults]))


if __name__ == "__main__":
    main()
