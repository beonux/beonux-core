#!/usr/bin/env python3
"""Write the manual page of a command and its completions for Bash, Zsh and Fish.

usage: command-files.py PROGRAM FOLDER

Everything comes from what `PROGRAM help` prints, so nothing here has to be kept in step with it.
FOLDER gets man1/, bash/, zsh/ and fish/.
"""
import re
import subprocess
import sys
from pathlib import Path


def read(text):
    """The name and purpose, and the rows of each section as pairs of words and explanation."""
    title, purpose = text.splitlines()[0].split(" - ", 1)
    sections, rows = {}, None
    for line in text.splitlines()[1:]:
        if heading := re.fullmatch(r"(\w+):", line):
            rows = sections.setdefault(heading[1], [])
        elif row := re.fullmatch(r"  (\S.*?)\s{2,}(\S.*)", line):
            rows.append((row[1], row[2]))
        elif line.strip():
            raise ValueError(f"This line of the help was not understood: {line}")
    return title, purpose, sections


def commands(sections, name):
    """Each command with its explanation, without the name of the program."""
    return [(words.removeprefix(f"{name} "), about) for words, about in sections["Usage"]]


def roff(text):
    """Plain words as a manual page writes them."""
    return text.replace("\\", "\\e").replace("-", "\\-")


def manual(title, purpose, sections):
    """The page for `man`."""
    name, version = title.split()
    page = [f'.TH {name.upper()} 1 "" "{name} {version}" "Beonux"', ".SH NAME", f"{name} \\- {roff(purpose)}",
            ".SH SYNOPSIS", f".B {roff(name)}", "command [options]"]
    for heading, rows in (("COMMANDS", commands(sections, name)), ("OPTIONS", sections["Options"])):
        page.append(f".SH {heading}")
        for words, about in rows:
            page += [".TP", f".B {roff(words)}", roff(about)]
    return "\n".join(page) + "\n"


def first_words(rows):
    """The first word of each row, once, with its explanation."""
    found = {}
    for words, about in rows:
        found.setdefault(words.split()[0], about)
    return found


def bash(name, words, options):
    """Bash offers the words alone."""
    return (f"complete -W '{' '.join([*words, *options])}' {name}\n")


def zsh(name, words, options):
    """Zsh shows the explanation beside each word."""
    rows = [f"    '{word}:{about}'" for word, about in {**words, **options}.items()]
    return "\n".join([f"#compdef {name}", "local -a words_of_it", "words_of_it=(", *rows, ")", f"_describe '{name}' words_of_it", ""])


def fish(name, words, options):
    """So does Fish, and it offers a command only as the first word."""
    rows = [f"complete -c {name} -f -n __fish_use_subcommand -a {word} -d '{about}'" for word, about in words.items()]
    rows += [f"complete -c {name} -f -l {word.removeprefix('--')} -d '{about}'" for word, about in options.items()]
    return "\n".join(rows) + "\n"


def files(text):
    """Every file by its place."""
    title, purpose, sections = read(text)
    name = title.split()[0]
    words, options = first_words(commands(sections, name)), first_words(sections["Options"])
    if "'" in "".join([*words.values(), *options.values()]):
        raise ValueError("An apostrophe in the help would end a text in the completions")
    return {f"man1/{name}.1": manual(title, purpose, sections), f"bash/{name}": bash(name, words, options),
            f"zsh/_{name}": zsh(name, words, options), f"fish/{name}.fish": fish(name, words, options)}


def main():
    """Ask the program for its help in English and write the files."""
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    text = subprocess.run([sys.argv[1], "help", "--lang", "en-GB"], check=True, capture_output=True, text=True).stdout
    for place, content in files(text).items():
        path = Path(sys.argv[2]) / place
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
