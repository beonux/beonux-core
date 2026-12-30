"""scripts/ecosystem.py: one list of every repository, the same in every README."""
import contextlib
import importlib.util
import io
import json
import runpy
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("ecosystem", ROOT / "scripts/ecosystem.py")
ecosystem = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ecosystem)

LIST = ("Start with the [website](https://a) now.\n\n| Component | Purpose | Use case |\n| :--- | :--- | :--- |\n"
        "| [one](https://a/one) | The first. | Try |\n| [two](https://a/two) | The second. | Use |\n")
OLD = ("Start with the [site](https://b).\n\n| Area | Repository | What |\n| --- | --- | --- |\n| Try | [one](https://a/one) | Old. |\n")


def page(inside):
    """A README with this in its section."""
    return f"# One\n\n## Before\n\nText.\n\n---\n\n## The one ecosystem\n\n{inside}\n---\n\n## After\n\n| Area | Repository |\n| - | - |\n"


class TestList(unittest.TestCase):
    """The list in the README of this repository, and in others."""

    def test_this_repository_shows_the_list(self):
        """Each name once, with its own address."""
        text = ecosystem.wanted()
        self.assertIn(text, (ROOT / "README.md").read_text(encoding="utf-8"))
        listed = ecosystem.names(text)
        self.assertEqual(len(listed), len(set(listed)))
        for name in listed:
            self.assertIn(f"| [{name}](https://github.com/beonux/{name}) |", text)

    def test_the_old_list_is_replaced_and_the_rest_stays(self):
        """Own words before and after it, and tables of other sections."""
        before, after = page(f"Own words.\n\n{OLD}\nMore.\n"), page(f"Own words.\n\n{LIST}\nMore.\n")
        self.assertEqual(ecosystem.with_list(before, LIST), after)
        self.assertEqual(ecosystem.with_list(after, LIST), after)

    def test_a_section_without_a_list_gets_one_at_its_end(self):
        """And a README without the section is told."""
        self.assertEqual(ecosystem.with_list(page("Own words.\n"), LIST), page(f"Own words.\n\n{LIST}\n").replace("\n\n\n---", "\n\n---"))
        with self.assertRaisesRegex(SystemExit, "No section"):
            ecosystem.with_list("# One\n", LIST)


class TestOnline(unittest.TestCase):
    """What GitHub has, compared with the list."""

    def faults(self, repositories, pages, text=LIST):
        """With these repositories, and these READMEs by branch and name."""
        def get(address):
            """The page at this address, or nothing."""
            if address.startswith("https://api.github.com/"):
                return json.dumps([{"name": name, "archived": name == "past", "size": size, "default_branch": "main"}
                                   for name, size in repositories.items()])
            name, _, rest = address.removeprefix("https://raw.githubusercontent.com/beonux/").partition("/")
            return pages.get((name, rest), "")
        return ecosystem.faults("night", text, get)

    def test_nothing_is_wrong(self):
        """One shows it on the branch, the other in its profile on main. An archived one needs no line."""
        pages = {("one", "night/README.md"): page(LIST), ("one", "main/README.md"): "old", ("two", "main/profile/README.md"): page(LIST)}
        self.assertEqual(self.faults({"one": 1, "two": 1, "past": 1}, pages), [])
        self.assertEqual(self.faults({"one": 1, "two": 0}, pages), [], "an empty one has no README yet")

    def test_an_archived_repository_may_stay_in_the_list(self):
        """Nobody can change its README any more, so the old list in it is no fault."""
        past = LIST.replace("two", "past")
        pages = {("one", "night/README.md"): page(past), ("past", "main/README.md"): page(OLD)}
        self.assertEqual(self.faults({"one": 1, "past": 1}, pages, past), [])

    def test_each_fault_is_told(self):
        """A new repository, one that is gone, and a README with another list."""
        self.assertEqual(self.faults({"one": 1, "three": 1}, {("one", "night/README.md"): page(OLD)}), [
            "three is public, and not in docs/ECOSYSTEM.md", "two is in docs/ECOSYSTEM.md, and not public",
            "The README of one does not show the list"])

    def test_a_missing_page_is_empty_and_another_error_is_one(self):
        """Only "not found" says that there is none."""
        with mock.patch.object(ecosystem.urllib.request, "urlopen", return_value=io.BytesIO("é".encode())):
            self.assertEqual(ecosystem.fetch("https://a"), "é")
        for code, asked in ((404, 1), (403, 1), (503, 3)):
            fault = urllib.error.HTTPError("https://a", code, "no", None, None)
            with (self.subTest(code), mock.patch.object(ecosystem.time, "sleep"),
                  mock.patch.object(ecosystem.urllib.request, "urlopen", side_effect=fault) as server):
                with contextlib.nullcontext() if code == 404 else self.assertRaises(urllib.error.HTTPError):
                    self.assertEqual(ecosystem.fetch("https://a"), "")
                self.assertEqual(server.call_count, asked)


class TestMain(unittest.TestCase):
    """The three commands."""

    def setUp(self):
        """A repository with the list and an old README."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.root / "docs").mkdir()
        (self.root / "docs/ECOSYSTEM.md").write_text(f"# All\n<!-- list -->\n{LIST}<!-- end -->\n", encoding="utf-8")
        (self.root / "README.md").write_text(page(OLD), encoding="utf-8")
        self.enterContext(mock.patch.object(ecosystem, "ROOT", self.root))
        self.enterContext(mock.patch.object(ecosystem, "wanted", lambda: LIST))

    def test_check_write_and_check_again(self):
        """The first check fails, and the last one says how many there are."""
        with self.assertRaisesRegex(SystemExit, "does not show the list"):
            ecosystem.main(["check"])
        ecosystem.main(["write", str(self.root)])
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            ecosystem.main(["check"])
        self.assertEqual(said.getvalue(), "The list has 2 repositories.\n")

    def test_it_starts_as_a_program(self):
        """As the Makefile starts it."""
        with mock.patch.object(sys, "argv", ["ecosystem.py", "check"]), contextlib.redirect_stdout(io.StringIO()) as said:
            runpy.run_path(ecosystem.__file__, run_name="__main__")
        self.assertRegex(said.getvalue(), r"The list has \d+ repositories")

    def test_the_branch_is_handed_on_and_other_words_are_refused(self):
        """The branch is handed on."""
        with mock.patch.object(ecosystem, "faults", return_value=["a", "b"]) as asked, self.assertRaisesRegex(SystemExit, "a\nb"):
            ecosystem.main(["online", "night"])
        asked.assert_called_once_with("night", LIST)
        for words in ([], ["write"], ["other"]):
            with self.subTest(words), self.assertRaisesRegex(SystemExit, "Keep one list"):
                ecosystem.main(words)


if __name__ == "__main__":
    unittest.main()
