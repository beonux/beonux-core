#!/usr/bin/env python3
"""Every text of the installer has a French one, and the table holds no others."""

import re
import unittest
from pathlib import Path

CRATE = Path(__file__).resolve().parents[1] / "cli/beonux-install"
# A sentence, a question or a part of one. Programs, paths and options look different.
FOR_PEOPLE = re.compile(
    r"(?:[A-Z][a-z]* .*|[A-Z][a-z]+)[.:?]|\{\} .*[a-z]{2}.*\.|(?:is|cannot) (?:not a|only|written|be|smaller|in) [a-z0-9 GB]+"
)
# Several sentences that are found one by one.
JOINED = re.compile(r"(?<=\.) (?:Nothing was changed\.|Write the USB key again\.)(?: \{\})?")


def texts():
    """The texts between quotes in the program, without its tests, and with {} for each gap."""
    for file in sorted(set((CRATE / "src").glob("*.rs")) - {CRATE / "src/install_tests.rs"}):
        source = file.read_text(encoding="utf-8").split("#[cfg(test)]")[0]
        source = re.sub(r"^\s*//.*$", "", source, flags=re.MULTILINE).replace("'\"'", "")
        for found in re.findall(r'"((?:[^"\\]|\\.)*)"', source, re.DOTALL):
            text = re.sub(r"\{[^{}]*\}", "{}", re.sub(r"\\\n\s*", "", found))
            yield from text.split("\\n")


def table():
    """English and French."""
    lines = (CRATE / "languages/fr.txt").read_text(encoding="utf-8").splitlines()
    return dict(line.split(" = ", 1) for line in lines if not line.startswith("#"))


class InstallWordsTests(unittest.TestCase):
    """What a person reads while Beonux is installed."""

    def test_english_and_french_have_the_same_texts(self):
        """A new text without a French one fails here, and so does one that is gone."""
        said = {text for text in (JOINED.sub("", text) for text in texts()) if FOR_PEOPLE.fullmatch(text)}
        said = {f"{{}} {text}" if text.startswith(("is ", "cannot ")) else text for text in said}
        # Rows of numbers, a sentence with one part or two, and two sentences that follow others.
        said -= {"{} {}."}
        said |= {"{} GB", "  {}  {}  {} GB", "  {}  {}  {} GB  {}", "{} is ready for {} ({}, {})."}
        said |= {"Write the USB key again.", "Nothing was changed."}
        self.assertEqual(sorted(said ^ set(table())), [])

    def test_a_gap_stays_a_gap(self):
        """Nothing that the computer puts in may be lost."""
        for english, french in table().items():
            self.assertEqual(english.count("{}"), french.count("{}") + french.count("{*}"), english)


if __name__ == "__main__":
    unittest.main()
