"""A release begins only from a good tag, and its notes have the parts that the standards name."""
import importlib.util
import io
import re
import runpy
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("release", ROOT / "scripts/release.py")
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)
CHANGES = "<!-- made by GitHub -->\n\n## What's Changed\n* One by @a in https://x\n\n**Full Changelog**: https://y\n"


class ReleaseTests(unittest.TestCase):
    """GitHub's answers stand here; the version and the change log are written for each test."""

    def setUp(self):
        """A repository that is ready, and a tag that is good."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.root / "mkosi.conf").write_text("ImageVersion=0.0.1\n", encoding="utf-8")
        self.log("2027-01-10")
        self.answers = {
            "git/ref/tags/v0.0.1": {"object": {"type": "tag", "sha": "t"}},
            "git/tags/t": {"message": "beonux-core v0.0.1\n\nMore", "object": {"sha": "c"}, "verification": {"verified": True, "reason": "valid"}},
            "compare/main...c": {"status": "identical"},
            **{self.passed(check): {"total_count": 1} for check in release.CHECKS},
            "issues?state=open&per_page=100": [{"number": 9, "title": "The release", "pull_request": {}}],
            "dependabot/alerts?state=open&per_page=100": [],
            "releases/generate-notes": {"body": CHANGES},
        }
        self.enterContext(patch.object(release, "ROOT", self.root))
        self.enterContext(patch.object(release, "ask", lambda path, *_: self.answers.get(path)))

    @staticmethod
    def passed(check):
        """Where GitHub says how often a check passed for the commit as the head of main."""
        return f"actions/workflows/{check}/runs?head_sha=c&branch=main&event=push&status=success"

    def log(self, date, bullets="### Highlights\n- First.\n- Second.\n"):
        """Write the change log."""
        (self.root / "CHANGELOG.md").write_text(f"# Changelog\n\n## [0.0.1] - {date}\n\n{bullets}\n## [0.0.0] - 2020-01-01\n\n- Old.\n", encoding="utf-8")

    def run_it(self, *words):
        """What the command prints, and why it stops."""
        said, end = io.StringIO(), None
        with patch("sys.argv", ["release.py", *words]), redirect_stdout(said):
            try:
                release.main()
            except SystemExit as stop:
                end = stop.code
        return said.getvalue(), end

    def test_a_good_tag_may_begin_a_release(self):
        """Nothing is printed, and nothing stops."""
        self.assertEqual(self.run_it("preflight", "v0.0.1"), ("", None))

    def test_each_fault_of_a_tag_is_named(self):
        """All of them at once, so that one more try is enough."""
        self.answers["git/tags/t"] = {"message": "v0.0.1", "object": {"sha": "c"}, "verification": {"verified": False, "reason": "unsigned"}}
        self.answers["compare/main...c"] = {"status": "ahead"}
        self.log("Unreleased")
        _, end = self.run_it("preflight", "v0.0.1")
        for part in ("not good: unsigned", "'v0.0.1', not 'beonux-core v0.0.1'", "not on main", "no dated section"):
            with self.subTest(part):
                self.assertIn(part, end)

    def test_a_commit_with_a_check_that_has_not_passed_makes_no_release(self):
        """A commit that a merge brought along was never looked at as the head of main."""
        self.answers[self.passed("lean.yml")] = {"total_count": 0}
        del self.answers[self.passed("codeql.yml")]
        end = self.run_it("preflight", "v0.0.1")[1]
        self.assertEqual(re.findall(r"(\S+) has not passed for c on main", end), ["codeql.yml", "lean.yml"])

    def test_each_check_of_a_release_looks_at_every_commit_of_main(self):
        """One that only some changes start would hold a good release back."""
        for check in release.CHECKS:
            text = (ROOT / ".github/workflows" / check).read_text(encoding="utf-8")
            pushed = re.search(r"(?ms)^  push:\n(.*?)^  \w", text)[1]
            with self.subTest(check):
                self.assertIn("branches: [main", pushed)
                self.assertNotIn("paths", pushed)

    def test_a_tag_that_is_missing_or_of_another_version_is_refused(self):
        """A light tag has no signature at all."""
        self.assertIn("The tag is v0.0.2", self.run_it("preflight", "v0.0.2")[1])
        self.answers["git/ref/tags/v0.0.1"]["object"]["type"] = "commit"
        self.assertIn("no annotated tag", self.run_it("preflight", "v0.0.1")[1])

    def test_open_issues_and_alerts_hold_a_release_back(self):
        """A pull request is no issue, though GitHub lists it among them."""
        self.assertIsNone(self.run_it("open")[1])
        self.answers["issues?state=open&per_page=100"].append({"number": 3, "title": "It breaks"})
        self.answers["dependabot/alerts?state=open&per_page=100"] = [{"number": 5, "security_advisory": {"summary": "A hole"}}]
        self.assertEqual(self.run_it("open")[1], "No release:\nIssue 3 is open: It breaks\nDependabot alert 5 is open: A hole")

    @staticmethod
    def points(count):
        """This many highlights."""
        return "### Highlights\n" + "".join(f"- Point {number}.\n" for number in range(count))

    def test_one_highlight_or_five_make_no_release(self):
        """The fifth was left out without a word, and it was the warning."""
        for count in (1, 5):
            self.log("2027-01-10", self.points(count))
            with self.subTest(count):
                self.assertIn(f"has {count} highlights", self.run_it("preflight", "v0.0.1")[1])

    def test_release_notes_have_their_parts_in_order(self):
        """Every highlight, and nothing from the list of changes or from an older version."""
        self.log("2027-01-10", self.points(4) + "\n### Changes\n- Point 4.\n")
        (self.root / "SHA256SUMS").write_text("ab  image\n", encoding="utf-8")
        said, end = self.run_it("notes", "v0.0.1", str(self.root))
        self.assertIsNone(end)
        parts = ["## Highlights ⭐️\n\n* Point 0.", "* Point 3.\n\n## What's Changed\n* One by @a", "## Checksums\n\nSHA-256 of every asset",
                 "```text\nab  image\n```", "**Full Changelog**: https://y"]
        self.assertEqual(sorted(parts, key=said.index), parts)
        self.assertNotIn("Point 4", said)
        self.assertNotIn("Old", said)

    def test_an_em_dash_never_reaches_the_release_notes(self):
        """The title of a pull request could bring one."""
        self.answers["releases/generate-notes"] = {"body": CHANGES.replace("One", "One \N{EM DASH} two")}
        (self.root / "SHA256SUMS").write_text("ab  image\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "em dash"):
            self.run_it("notes", "v0.0.1", str(self.root))

    def test_the_release_command_explains_itself_when_called_wrongly(self):
        """A wrong word does nothing."""
        with patch("sys.argv", ["release.py"]), self.assertRaisesRegex(SystemExit, "usage: release.py"):
            runpy.run_path(str(ROOT / "scripts/release.py"), run_name="__main__")
        self.assertEqual(self.run_it("publish")[1], release.__doc__)


class AskTests(unittest.TestCase):
    """The line to GitHub."""

    def answer(self, code, said="", wrong=""):
        """What `gh` would do."""
        done = subprocess.CompletedProcess([], code, said, wrong)
        with patch.object(release.subprocess, "run", return_value=done):
            return release.ask("x")

    def test_only_a_missing_thing_counts_as_nothing(self):
        """A refusal must not look like "there are no alerts"."""
        self.assertEqual(self.answer(0, "[1]"), [1])
        self.assertIsNone(self.answer(1, wrong="gh: Not Found (HTTP 404)"))
        with self.assertRaisesRegex(RuntimeError, "HTTP 403"):
            self.answer(1, wrong="gh: Resource not accessible (HTTP 403)")

    def test_the_notes_begin_with_four_different_highlights(self):
        """Two of them stood there twice after two changes met, and a reader sees only the first four."""
        text = (release.ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        shown = text.split("### Highlights\n")[1].split("\n\n")[0].splitlines()
        self.assertEqual(len(shown), release.HIGHLIGHTS)
        self.assertEqual(len({line.split("**: ")[1] for line in shown}), release.HIGHLIGHTS)
        self.assertIn(f"`beonux-v3_{release.version()}.raw.xz`", shown[0])

    def test_this_repository_has_a_version_and_a_change_log_for_it(self):
        """The release reads both from the real files."""
        _, bullets = release.section(release.version())
        self.assertGreater(len(bullets), 0)


if __name__ == "__main__":
    unittest.main()
