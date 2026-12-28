"""The rules of scripts/check_plan.py, each on a small plan made here."""

import contextlib
import datetime as dt
import io
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_plan  # noqa: E402

TODAY = dt.date(2026, 12, 20)


def scorecard(key, names, last=""):
    """A scorecard in which every category has 8."""
    rows = [f"| {name} | x | 8 |" for name in names]
    return "\n".join([f"| {key} | Name | Score |", "| --- | --- | --- |", *rows, last or "| Average | | **8.0** |"])


def plan(**changes):
    """A right plan. A change replaces the text of a section, such as s6, or of the part above them."""
    head = ("| Field | Value |\n| --- | --- |\n| Baseline | `beonux/thing` at `abc` |\n| As of | 2026-12-10 |\n"
            f"| Next review | 2026-12-30 |\n\n{scorecard('Category', check_plan.ENGINEERING)}")
    texts = {f"s{number}": "One line.\nAnother line." for number in range(1, 15)}
    texts |= {
        "head": head,
        "s2": "### Made\n\n| ID | Decision | Record |\n| --- | --- | --- |\n| D1 | this | docs/adr/1.md |",
        "s5": scorecard("#", check_plan.REPOSITORY),
        "s6": "| ID | Severity | Provenance | Fixed By |\n| --- | --- | --- | --- |\n| F1 | High | Read | P0.1 |",
        "s7": ("| Item | Mark | State |\n| --- | --- | --- |\n| P0.1 First | Kept | Open |\n| P0.2 Old | Cut | Done |\n\n"
               "#### P0.1. First\n\nAs D1 says.\n\n### Release Map\n\nP0.1"),
    } | changes
    parts = [f"## {n}. {title}\n\n{texts[f's{n}']}\n" for n, title in enumerate(check_plan.SECTIONS, 1)]
    return "\n".join(["# thing - Plan\n", texts["head"], "", *parts])


class TestPlanRules(unittest.TestCase):
    """A right plan has no errors, and one change gives the one error it should."""

    def errors(self, level="standard", **changes):
        """What the check says about the plan with these changes."""
        return check_plan.check(plan(**changes), TODAY, level)

    def test_the_right_plan_passes_at_every_level(self):
        """The other tests change this one."""
        for level in ("incubator", "standard", "core"):
            self.assertEqual(self.errors(level), [], level)

    def test_the_top_must_name_the_repository_and_the_dates(self):
        """Without the table there is nothing to compare the title with."""
        card = scorecard("Category", check_plan.ENGINEERING)
        self.assertEqual(self.errors(head=card), ["the Baseline field does not name `owner/repo`",
                                                  "As of and Next review must both be ISO dates (YYYY-MM-DD)"])
        late = plan().replace("2026-12-30", "2027-02-01")
        self.assertEqual(check_plan.check(late, TODAY),
                         ["Next review 2027-02-01 is more than 30 days after As of 2026-12-10"])

    def test_the_sections_keep_their_order_and_titles(self):
        """A section with another name is found."""
        (error,) = check_plan.section_errors(check_plan.parse(plan().replace("## 9. Not to Build", "## 9. Ideas")))
        self.assertIn("(9, 'Ideas')", error)

    def test_labels_come_from_the_fixed_lists(self):
        """An unknown word and an empty cell."""
        table = "| Severity | Provenance |\n| --- | --- |\n| Huge | |"
        self.assertEqual(sorted(self.errors(s13=f"{table}\nMore.")), [
            "Provenance '' is not one of Verified, Read, Claimed, Inferred, Unverified",
            "Severity 'Huge' is not one of Critical, High, Medium, Low",
        ])

    def test_every_finding_leads_to_an_item(self):
        """An item that does not exist, none at all, and the two allowed cases."""
        rows = "| F1 | P9.9 |\n| F2 | P1.7, P0.1 |\n| F3 | nobody |\n| F4 | wrong premise |\n| F5 | P0.2 |"
        found = self.errors(s6=f"| ID | Fixed By |\n| --- | --- |\n{rows}\n\n| ID | Note |\n| --- | --- |\n| F9 | none |")
        self.assertEqual(found, ["F1: names no plan item", "F2: fixed by unknown item P1.7", "F3: names no plan item"])

    def test_an_open_item_has_a_part_of_its_own_and_a_release(self):
        """A finished one needs neither."""
        table = "| Item | Mark | State |\n| --- | --- | --- |\n| P0.1 First | Kept | Next |\n| P0.2 Old | Cut | Done |"
        self.assertEqual(self.errors(s7=table), ["P0.1 (Next) has no detail block", "P0.1 (Next) is not in the release map"])

    def test_a_decision_must_be_listed(self):
        """Section 7 names one that section 2 does not know."""
        text = plan().replace("As D1 says.", "As D7 says.")
        self.assertEqual(check_plan.check(text, TODAY), ["D7 is named in section 7 but not listed in section 2"])

    def test_scores_are_whole_numbers_with_their_mean(self):
        """What is not measured is left out of the mean."""
        names = check_plan.REPOSITORY
        good = scorecard("#", names)
        for old, new, error in (
            ("| C1 | x | 8 |", "| C1 | x | n/a |", None),
            ("| C1 | x | 8 |", "| C1 | x | 8/10 |", None),
            ("| C1 | x | 8 |", "| C1 | x | 11 |", "scores must be whole numbers from 0 to 10 or n/a, found ['11']"),
            ("| 8 |", "| n/a |", "no category is scored"),
            ("| C2 |", "| C9 |", f"scorecard categories are {('C1', 'C9', *names[2:])}, expected {names}"),
            ("**8.0**", "**9.0**", "average shown 9.0, mean of the scores is 8.0"),
            ("\n| Average | | **8.0** |", "", "scorecard has no Average row"),
        ):
            with self.subTest(error=error, new=new):
                self.assertIn(old, good)
                self.assertEqual(self.errors(s5=good.replace(old, new)), [error] if error else [])

    def test_both_scorecards_must_be_there(self):
        """One in the head, one in section 5."""
        head = plan().partition("## 1.")[0].partition("| Category")[0].partition("\n")[2]
        self.assertEqual(self.errors(head=head, s5="Later.\nMaybe."), [
            "the header has no Engineering Scorecard table", "section 5 has no Repository Standard table"])

    def test_the_depth_follows_how_much_the_repository_matters(self):
        """An incubator may shorten most sections, and one that does not apply says so."""
        self.assertEqual(self.errors("standard", s8="Short."), ["section 8 has one line; a standard plan writes every section"])
        self.assertEqual(self.errors("incubator", s8="Short."), [])
        self.assertEqual(self.errors("incubator", s10="Short."), ["section 10 is required in full, even for an incubator"])
        self.assertEqual(self.errors("standard", s8="This section does not apply: no risks."), [])
        self.assertEqual(self.errors("core", s2=plan().partition("## 2. Decisions\n\n")[2].partition("\n\n## 3.")[0]
                                     .replace("docs/adr/1.md", "a chat")), ["D1: a core plan links an ADR"])

    def test_the_program_prints_each_error_and_fails(self):
        """As make check calls it."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "plan.md"
            path.write_text(plan(s8="Short."), encoding="utf-8")
            args = ["check_plan.py", str(path), "--today", "2026-12-20", "--compliance", str(Path(folder) / "none.yml")]
            said = io.StringIO()
            with (mock.patch.object(sys, "argv", args), contextlib.redirect_stdout(said),
                  self.assertRaises(SystemExit) as end):
                runpy.run_path(str(SCRIPTS / "check_plan.py"), run_name="__main__")
        self.assertEqual(end.exception.code, 1)
        self.assertEqual(said.getvalue(), f"plan: {path}: section 8 has one line; a standard plan writes every section\n")


if __name__ == "__main__":
    unittest.main()
