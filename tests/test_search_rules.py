"""What a person leaves out of the search stays out, however they spell it. Names and rules are made at random."""
import importlib.machinery
import importlib.util
import json
import os
import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

PROGRAM = Path(__file__).resolve().parents[1] / "mkosi.extra/usr/bin/beonux-search"
LETTERS = "abcXYZ019 _-+=,é漢'\"()"
# How somebody can write that the folder NAME of the home folder is not to be read.
LINES = ("{0}", "{0}/", "{0}//", "/{0}", "./{0}", "~/{0}", "~/{0}/", "{home}/{0}", "{home}/{0}/", "{0}/**", "**/{0}", "**/{0}/", "**/{0}/**",
         "/{0}/*", "  {0}  ")
PATHS = LINES[:-1]


def program():
    """The search program, without a compiled copy beside it."""
    loader = importlib.machinery.SourceFileLoader("beonux_search", str(PROGRAM))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader("beonux_search", loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    return module


class SearchRules(unittest.TestCase):
    """The rules of a person against files of a home folder."""

    def setUp(self):
        """A home folder of its own, and the same chances in every run."""
        self.search = program()
        self.chance = random.Random(78)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.enterContext(mock.patch.dict(os.environ, {"HOME": str(self.home), "XDG_CONFIG_HOME": str(self.home / "config")}))

    def name(self):
        """A name for a folder that no rule reads as a pattern, a comment or a hidden one."""
        return "n" + "".join(self.chance.choices(LETTERS, k=self.chance.randint(1, 12))).strip() + "z"

    def read(self, lines="", **policy):
        """The files that search reads, by their place in the home folder."""
        (self.home / ".aiignore").write_text(lines, encoding="utf-8")
        allowed = self.search.allowed_files(self.home, self.search.DEFAULT_POLICY | {"allow_file_read": True} | policy)
        return {str(Path(file).relative_to(self.home)) for file in allowed}

    def test_each_spelling_leaves_the_folder_out_and_no_other(self):
        """In the list of the home folder, and in the permissions."""
        for _ in range(40):
            hidden, other = self.name(), self.name() + "2"
            for folder in (hidden, other):
                (self.home / folder / "deep").mkdir(parents=True, exist_ok=True)
                (self.home / folder / "deep/diary.md").write_text("mine", encoding="utf-8")
            wanted, gone = f"{other}/deep/diary.md", f"{hidden}/deep/diary.md"
            tries = [(line, {"lines": line.format(hidden, home=self.home) + "\n"}) for line in LINES]
            tries += [(path, {"excluded_paths": [path.format(hidden, home=self.home)]}) for path in PATHS]
            for spelling, rule in tries:
                with self.subTest(spelling, name=hidden, where=next(iter(rule))):
                    found = self.read(**rule)
                    self.assertNotIn(gone, found)
                    self.assertIn(wanted, found)

    def test_a_kind_of_file_is_left_out_with_or_without_its_dot(self):
        """Large and small letters are the same there."""
        (self.home / "one.Pfx").touch()
        for ending in (".pfx", "pfx", "PFX"):
            with self.subTest(ending):
                self.assertNotIn("one.Pfx", self.read(excluded_extensions=[ending]))

    def test_a_list_from_another_system_still_counts(self):
        """It can begin with a mark, end its lines in another way, and hold bytes that are no text."""
        strange = os.fsdecode(b"caf\xe9")
        for folder in ("first", "second", strange):
            try:
                (self.home / folder).mkdir()
            except OSError:  # a Mac takes no such name
                continue
            (self.home / folder / "a.md").touch()
        (self.home / ".aiignore").write_bytes(b"\xef\xbb\xbffirst\r\nsecond\r\ncaf\xe9\r\n")
        found = self.search.allowed_files(self.home, self.search.DEFAULT_POLICY | {"allow_file_read": True})
        self.assertEqual([file for file in found if file.endswith("a.md")], [])

    def test_a_list_that_cannot_be_read_leaves_every_file_out(self):
        """It may have named the very file that would be read."""
        (self.home / "a.md").touch()
        (self.home / ".aiignore").mkdir()
        self.assertEqual(self.search.allowed_files(self.home, self.search.DEFAULT_POLICY | {"allow_file_read": True}), [])

    def test_permissions_that_make_no_sense_allow_no_file(self):
        """Any value may stand there, and search goes on without the files."""
        kept = self.home / "config/beonux/ai-policy.json"
        kept.parent.mkdir(parents=True)
        wrong = (None, True, 7, "~/Private", {"a": 1}, [None], [["a"]], ["~/a", 3])
        for key in ("excluded_paths", "excluded_extensions"):
            for value in wrong:
                with self.subTest(key, value=value):
                    kept.write_text(json.dumps({"allow_file_read": True, key: value}), encoding="utf-8")
                    policy = self.search.load_policy()
                    self.assertIs(policy["allow_file_read"], False)
                    self.assertEqual(self.search.allowed_files(self.home, policy), [])
        kept.write_text(json.dumps({"allow_file_read": True, "excluded_paths": ["~/a"]}), encoding="utf-8")
        self.assertIs(self.search.load_policy()["allow_file_read"], True)


if __name__ == "__main__":
    unittest.main()
