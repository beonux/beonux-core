"""The small checks of make check and of the image build, each on pages and tables made here."""

import ast
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
FENCE = "```"
DIAGRAM = f"""# Page

{FENCE}mermaid
%%{{init: {{}}}}%%
flowchart TB
  a --> b
{FENCE}

**Figure 1. How a reaches b.**
Legend: blue.
Terms & units: none.
"""
EFI, ROOT = "C12A7328-F81F-11D2-BA4B-00A0C93EC93B", "4F68BCE3-E8CD-4DB1-96E7-FBCAF984B709"
SLOTS = {
    "usr": ("8484680C-9521-48C6-9C11-B0720656F69E", "usr", 4 * 1024**3),
    "usr-verity": ("77FF5F63-E7B6-4633-ACF4-1565B864C0E6", "hash", 40 * 1024**2),
    "usr-verity-sig": ("E7BB33FB-06CF-4E81-8273-E543B413E2E2", "sig", 16 * 1024),
}
UUID = "11111111-2222-3333-4444-555555555555"


class Checks(unittest.TestCase):
    """Each check runs as a program in a folder of its own."""

    def setUp(self):
        """Make the folder."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def write(self, name, text):
        """Write one file."""
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_check(self, script, *args):
        """The exit status of a check in the folder, and what it says."""
        done = subprocess.run([sys.executable, SCRIPTS / script, *args], cwd=self.folder,
                              capture_output=True, text=True, check=False)
        return done.returncode, done.stderr.strip()

    def refused(self, script, reason):
        """The check fails and gives this reason."""
        self.assertEqual(self.run_check(script), (1, reason))


class TestDiagrams(Checks):
    """check-diagrams.py reads every page of the repository."""

    def setUp(self):
        """One good page, and the pin of the standards."""
        super().setUp()
        self.write(".standards-version", f"v0.0.27\n{'a' * 40}\n")
        self.write("docs/page.md", DIAGRAM)

    def test_a_page_that_follows_the_standard_passes(self):
        """Pages of other projects and hidden folders are not read."""
        for folder in ("node_modules", "target", ".git"):
            self.write(f"{folder}/other.md", "┌──┐\n")
        self.assertEqual(self.run_check("check-diagrams.py"), (0, ""))

    def test_every_fault_is_named_with_its_page(self):
        """Kind, border, caption, drawn boxes and an open end."""
        faulty = DIAGRAM.replace("flowchart TB", "pie").replace("a --> b", "style a stroke-dasharray: 5")
        self.write("docs/page.md", faulty.replace("Legend: blue.", "+----+"))
        self.write("open.md", f"{FENCE}mermaid\nflowchart TB\n")
        self.assertEqual(self.run_check("check-diagrams.py"), (1, "\n".join((
            "docs/page.md: diagram 1 is not a kind the standard names",
            "docs/page.md: diagram 1 has a dashed border",
            "docs/page.md: diagram 1 lacks 'Legend:' below it",
            "docs/page.md: a box is drawn with characters; use Mermaid",
            "open.md: a diagram has no end",
        ))))

    def test_the_pin_names_a_release_and_its_commit(self):
        """A branch name is no pin."""
        self.write(".standards-version", "main\n")
        self.refused("check-diagrams.py", ".standards-version needs a release and its commit")


class TestReadme(Checks):
    """check-readme.py on a page with everything it asks for."""

    def setUp(self):
        """Write a README with the headings that the check itself lists."""
        super().setUp()
        tree = ast.parse((SCRIPTS / "check-readme.py").read_text(encoding="utf-8"))
        headings = next(ast.literal_eval(node.value) for node in tree.body
                        if isinstance(node, ast.Assign) and node.targets[0].id == "EXPECTED")
        images = [f'<img src="https://img.shields.io/{n}" alt="badge {n}">' for n in range(7)]
        images.append('<img src="https://cloudcdn.pro/beonux/demo-1200-0.0.1.webp" alt="the desktop">')
        links = "[in](#quick-start) [file](docs/COMPARISON.md) [web](https://beonux.org)"
        self.page = "\n".join(["# beonux-core", *images, links, *(f"\n## {title}" for title in headings)])
        self.write("README.md", self.page)
        self.write("docs/BENCHMARKS.md", "[up](../README.md#install) [web](https://beonux.org) [here](#top)\n")
        self.write("docs/COMPARISON.md", "Nothing to link.\n")

    def test_a_whole_page_passes(self):
        """Links in the page, to files and to the web are fine."""
        self.assertEqual(self.run_check("check-readme.py"), (0, ""))

    def test_each_fault_is_refused(self):
        """One change at a time, with the reason that the check gives."""
        demo = "demo-1200-0.0.1.webp"
        for old, new, reason in (
            ("## License", "## Licence", "Check the heading order against README-TEMPLATE.md"),
            ("# beonux-core", "# {{PROJECT}}", "Unfilled template field"),
            ("#quick-start", "#slow-start", "Missing README target #slow-start"),
            ("docs/COMPARISON.md", "docs/NONE.md", "Missing README target docs/NONE.md"),
            (' alt="badge 3"', "", "Check logo, badges, demo and alternative text"),
            ("https://img.shields.io/3", "https://example.org/3", "Unexpected image source for badge 3"),
            (demo, "still.webp", "The desktop tour belongs above Contents"),
        ):
            with self.subTest(reason=reason):
                self.assertIn(old, self.page)
                self.write("README.md", self.page.replace(old, new))
                self.assertEqual(self.run_check("check-readme.py"), (1, reason))

    def test_a_guide_with_a_dead_link_is_refused(self):
        """The guides are read too."""
        self.write("docs/COMPARISON.md", "[gone](gone.md#part)\n")
        self.refused("check-readme.py", "Missing link in docs/COMPARISON.md to gone.md#part")


class TestCoverage(Checks):
    """coverage.py on a small repository with one program and one test."""

    def test_a_line_that_never_runs_is_named(self):
        """The test starts the program, so it is measured. The number that is asked for decides."""
        self.write("tool", "#!/usr/bin/env python3\nimport sys\ndef more():\n    return 1\nprint(len(sys.argv))\n")
        test = self.write("tests/test_tool.py", "import subprocess, sys, unittest\nclass T(unittest.TestCase):\n"
                          "    def test_it(self):\n        subprocess.run([sys.executable, 'tool'], check=True)\n")
        subprocess.run(["git", "init", "-q", self.folder], check=True)
        subprocess.run(["git", "-C", self.folder, "add", "."], check=True)
        for floor, status in (("100", 1), ("70", 0)):
            done = subprocess.run([sys.executable, SCRIPTS / "coverage.py", floor, self.folder],
                                  capture_output=True, text=True, check=False)
            self.assertEqual(done.returncode, status, done.stderr)
            self.assertIn("[coverage] tool: 1 of 4 lines never run: [4]\n", done.stdout)
            self.assertIn(f"[coverage] 75.00% of 4 lines, at least {floor}% needed\n", done.stdout)
        test.write_text(test.read_text(encoding="utf-8").replace("'tool'", "'is-not-there'"), encoding="utf-8")
        done = subprocess.run([sys.executable, SCRIPTS / "coverage.py", "0", self.folder], capture_output=True, check=False)
        self.assertEqual(done.returncode, 1, "a test that fails always counts")


class TestImageLayout(Checks):
    """check-image-layout.py on the partition table of a made-up image."""

    def setUp(self):
        """A right table, with one filled and one empty slot for each part of the system."""
        super().setUp()
        self.parts = [{"type": EFI, "name": "esp", "size": 1024**3 // 512}, {"type": ROOT, "name": "root", "size": 1}]
        for kind, (guid, label, size) in SLOTS.items():
            for name in (f"{label}_0.0.1", "_empty"):
                self.parts.append({"type": guid, "name": name, "size": size // 512, "uuid": UUID, "attrs": "GUID:60"})
            self.write(f"beonux_0.0.1.{kind}.{UUID.replace('-', '')}.raw.zst", "payload")
        self.table = {"label": "gpt", "sectorsize": 512, "partitions": self.parts}
        self.write("beonux_0.0.1.manifest", json.dumps({"config": {"version": "0.0.1"}}))

    def check(self):
        """Run the check on the table as it is now."""
        self.write("layout.json", json.dumps({"partitiontable": self.table}))
        return self.run_check("check-image-layout.py", "beonux_0.0.1.manifest", "layout.json")

    def test_the_right_table_passes(self):
        """Nothing is said."""
        self.assertEqual(self.check(), (0, ""))

    def test_a_table_for_arm_passes_only_as_one_for_arm(self):
        """systemd finds the partitions by types that differ between the processors."""
        types = runpy.run_path(str(SCRIPTS / "check-image-layout.py"))["TYPES"]
        other = dict(zip(types["x86-64"], types["arm64"], strict=True))
        for part in self.parts:
            part["type"] = other.get(part["type"].lower(), part["type"])
        self.assertEqual(self.check()[0], 1)
        self.assertEqual(self.run_check("check-image-layout.py", "beonux_0.0.1.manifest", "layout.json", "--processor", "arm64"), (0, ""))

    def test_each_wrong_table_is_refused(self):
        """One change at a time. The third part is the filled slot of /usr, the fourth is the empty one."""
        for change, reason in (
            (lambda: self.table.update(label="dos"), "Expected a GPT disk"),
            (lambda: self.parts[3].update(name="usr_0.0.0"), "Expected one populated and one empty usr partition"),
            (lambda: self.parts[2].update(size=8), "Unexpected usr slot size"),
            (lambda: self.parts[3].update(attrs="GUID:60,63"), "A usr slot is hidden from systemd (NoAuto)"),
            (lambda: self.parts[3].update(attrs="LegacyBIOSBootable GUID:63"), "A usr slot is hidden from systemd (NoAuto)"),
            (lambda: self.parts[0].update(size=8), "Expected a 1 GiB EFI system partition"),
            (lambda: self.parts.append(self.parts[1]), "Expected one writable root partition"),
        ):
            with self.subTest(reason=reason):
                kept = json.dumps(self.table)
                change()
                status, said = self.check()
                self.assertEqual((status, said.splitlines()[-1]), (1, f"ValueError: {reason}"))
                self.table = json.loads(kept)
                self.parts = self.table["partitions"]

    def test_the_efi_sector_size_is_read_from_the_built_image(self):
        """The GPT uses 512-byte blocks even when the formatter made a 4096-byte FAT."""
        self.parts[0]["start"] = 8
        self.write("layout.json", json.dumps({"partitiontable": self.table}))
        disk = self.folder / "candidate.raw"
        boot = bytearray(512)
        boot[510:] = bytes.fromhex("55aa")
        for size in (4096, 512):
            with self.subTest(size=size):
                boot[11:13] = size.to_bytes(2, "little")
                disk.write_bytes(bytes(4096) + boot)
                done = subprocess.run([sys.executable, SCRIPTS / "check-image-layout.py", "--disk", disk,
                                       "beonux_0.0.1.manifest", "layout.json"], cwd=self.folder,
                                      capture_output=True, text=True, check=False)
                self.assertEqual(done.returncode, int(size != 512))
                self.assertIn(f"EFI system partition uses {size} bytes per FAT sector", done.stdout + done.stderr)
        disk.write_bytes(bytes(4096))
        self.assertIn("Missing FAT boot sector", self.run_check("check-image-layout.py", "--disk", disk,
                                                               "beonux_0.0.1.manifest", "layout.json")[1])

    def test_a_missing_or_empty_update_is_refused(self):
        """An update without its files could never be installed."""
        payload = self.write(f"beonux_0.0.1.usr.{UUID.replace('-', '')}.raw.zst", "")
        self.assertIn(f"Missing update payload {payload.name}", self.check()[1])
        payload.unlink()
        self.assertIn(f"Missing update payload {payload.name}", self.check()[1])


if __name__ == "__main__":
    unittest.main()
