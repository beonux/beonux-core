"""The files that let other people check, cite and follow this project, and one page for each decision."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "docs/adr"
PARTS = ["## Context", "## Decision", "## Consequences", "## Evidence"]


def read(name):
    """The text of a file of this repository."""
    return (ROOT / name).read_text(encoding="utf-8")


class CanonicalFilesTests(unittest.TestCase):
    """What the repository standard asks of the core repository."""

    def test_the_citation_has_the_version_of_this_repository(self):
        """A citation of another version would send people to other files."""
        text = read("CITATION.cff")
        version = re.search(r"(?m)^ImageVersion=(.+)$", read("mkosi.conf"))[1]
        self.assertIn(f"\nversion: {version}\n", text)
        self.assertIn("\nrepository-code: https://github.com/beonux/beonux-core\n", text)
        self.assertNotIn("date-released", text, "nothing has been released")

    def test_the_published_key_is_the_one_in_the_image(self):
        """People check a download with this file, and the updater with the other one."""
        self.assertEqual(read("KEYS.asc"), read("mkosi.extra/usr/share/beonux/keys/beonux-release.pub"))

    def test_every_decision_record_has_the_same_parts(self):
        """Somebody who doubts a decision finds the reason and the price in the same place each time."""
        plan = read("docs/IMPLEMENTATION-PLAN.md")
        records = sorted(RECORDS.glob("0*.md"))
        self.assertGreaterEqual(len(records), 10)
        self.assertEqual([record.name[:4] for record in records], [f"{number:04}" for number in range(1, len(records) + 1)])
        for record in records:
            with self.subTest(record.name):
                text = record.read_text(encoding="utf-8")
                self.assertEqual([line for line in text.splitlines() if line.startswith("## ")], PARTS)
                self.assertRegex(text, r"(?m)^- Status: (Accepted|Open|Accepted, not built yet)$")
                self.assertRegex(text, r"(?m)^- Date: 2026-\d\d-\d\d$")
                for number in re.search(r"(?m)^- Plan: (.+)$", text)[1].split(", "):
                    self.assertRegex(plan, rf"(?m)^\| {number} \|", f"{number} is not in the plan")

    def test_the_index_names_every_record(self):
        """A record that nobody can find decides nothing."""
        index = (RECORDS / "README.md").read_text(encoding="utf-8")
        self.assertEqual(sorted(re.findall(r"\]\((0[^)]+\.md)\)", index)), sorted(record.name for record in RECORDS.glob("0*.md")))


if __name__ == "__main__":
    unittest.main()
