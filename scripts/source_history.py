#!/usr/bin/env python3
"""One version of a repository, and the changes that a recipe takes out of its history.

collect-sources.py asks for the version alone: whole histories are many times as large, and servers stop giving them.
"""
import hashlib
import re
import subprocess

from recipe_list import Source


def run(*command):
    """Run a program without a question. Returns what went wrong, or nothing, and what it said."""
    try:
        ended = subprocess.run(command, check=False, capture_output=True, stdin=subprocess.DEVNULL, timeout=600)
    except FileNotFoundError:
        return f"{command[0]} is not on this computer", ""
    except subprocess.TimeoutExpired:
        return f"{command[0]} did not end in ten minutes", ""
    wrong = ended.stderr.decode(errors="replace") or f"{command[0]} failed" if ended.returncode else ""
    return wrong, ended.stdout.decode(errors="replace")


def point_of(source, to):
    """The repository of a source that was taken, and the point in it that the recipe names."""
    point = source.address.partition("#")[2].partition("?")[0].partition("=")[2] or "HEAD"
    return to / f"{source.name}.git", point


def sum_of(there, point, kind):
    """The sum of a repository at one point, reckoned as makepkg does: over the archive that git makes of it."""
    words = ("git", "-C", str(there), "-c", "core.abbrev=no", "archive", "--format=tar", point)
    whole = hashlib.new(kind)
    with subprocess.Popen(words, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as packing:
        while block := packing.stdout.read(1 << 20):
            whole.update(block)
    return whole.hexdigest()


def holds(there, commit):
    """Whether a repository has a commit."""
    return there.is_dir() and not run("git", "-C", str(there), "cat-file", "-e", f"{commit}^{{commit}}")[0]


def fetched(source, there, depth=1):
    """Ask a server for the one version that a source names, and not for its whole history. Says what went wrong."""
    address, _, point = source.address.removeprefix("git+").partition("#")
    kind, _, name = point.partition("?")[0].partition("=")
    asked = {"commit": name, "tag": f"+refs/tags/{name}:refs/tags/{name}", "branch": f"+refs/heads/{name}:refs/heads/{name}"}
    wrong, _ = run("git", "init", "--quiet", "--bare", "--initial-branch=today", str(there))
    return wrong or run("git", "-c", "credential.helper=", "-c", "core.askPass=true", "-C", str(there), "fetch", "--quiet", "--no-tags", f"--depth={depth}",
                        "--", address.partition("?")[0], asked.get(kind, "+HEAD:refs/heads/today"))[0]


def holder_of(commit, sources, to):
    """The repository that has a commit and the one before it. One that stands in no branch is given by its name."""
    for source in sources:
        there, _ = point_of(source, to)
        if not holds(there, f"{commit}^"):
            fetched(Source(source.name, f"{source.address.partition('#')[0]}#commit={commit}"), there, 2)
        # Without the one before it, Git would show the whole repository as the change.
        if holds(there, commit) and holds(there, f"{commit}^"):
            return source
    return None


def commits_taken(recipe):
    """Every commit that a recipe names, when it takes anything out of a history. What a comment names is not taken."""
    said = "\n".join(re.sub(r"(^|\s)#.*", "", line) for line in recipe.splitlines())
    takes = re.search(r"\bgit\b.* (cherry-pick|revert|show|checkout)\b", said)
    return said, dict.fromkeys(re.findall(r"\b[0-9a-f]{40}\b", said)) if takes else {}


def patch_of(commit, said, source, to):
    """Write one change beside the sources. Git writes it itself, since not every text in a repository is UTF-8."""
    there, point = point_of(source, to)
    kept = to / f"{source.name}-{commit}.patch"
    words = ("show", "--first-parent", "-m", "--format=fuller", commit)
    if part := re.search(rf"checkout {commit} -- (\S+)", said):
        words = ("diff", point, commit, "--", part[1])
    run("git", "-C", str(there), words[0], "--binary", "--full-index", f"--output={kept.resolve()}", *words[1:])
    whole = b"diff --git" in kept.read_bytes()
    return kept.name, kept.stat().st_size, "found" if whole else "missing: a change that changes nothing", source.address


def changes_taken(folder, named, to):
    """Keep each commit that a recipe takes out of a history as a patch, for the files of one version lack it."""
    recipe = folder / "PKGBUILD"
    said, commits = commits_taken(recipe.read_text(encoding="utf-8", errors="replace") if recipe.is_file() else "")
    sources = [one for one in named if one.address.startswith("git+")]
    addresses = " ".join(one.address for one in named)  # What an address names is fetched already.
    for commit in (one for one in commits if one not in addresses):
        source = holder_of(commit, sources, to)
        yield patch_of(commit, said, source, to) if source else (f"{commit}.patch", 0, "missing: no repository has this change", "")
