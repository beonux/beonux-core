"""Two builds of one commit are held against each other, file by file."""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/compare-builds.py"
FILES = "755 0:0 17.0 d ./bin \n755 0:0 17.0 f ./bin/a tool \n777 0:0 17.0 l ./bin/b a\n"
SUMS = "aa  ./bin/a tool\n"


def compared(first, second, nested=None):
    """What the script says about two builds, each as its two lists."""
    with tempfile.TemporaryDirectory() as folder:
        places = []
        for name, (files, sums) in (("one", first), ("two", second)):
            place = Path(folder) / name
            place.mkdir()
            (place / "files.txt").write_text(files, encoding="utf-8")
            (place / "sums.txt").write_text(sums, encoding="utf-8")
            if nested:
                (place / "install-files.json").write_text(json.dumps(nested[name]), encoding="utf-8")
            places.append(place)
        done = subprocess.run([sys.executable, SCRIPT, *places], capture_output=True, text=True, check=False)
    return done.returncode, done.stdout


class CompareBuilds(unittest.TestCase):
    """What the script says, and how it ends."""

    def test_two_equal_builds_pass(self):
        """Nothing is named."""
        self.assertEqual(compared((FILES, SUMS), (FILES, SUMS)), (0, "0 files differ\n"))

    def test_each_difference_is_named_with_its_file(self):
        """Another date, another content, another target, and a file that only one of them has."""
        other = FILES.replace("17.0 f", "18.0 f").replace("./bin/b a", "./bin/b c") + "644 0:0 17.0 f ./new \n"
        code, said = compared((FILES, SUMS), (other, "bb  ./bin/a tool\ncc  ./new\n"))
        self.assertEqual((code, said), (1, "date, content: ./bin/a tool\ntarget: ./bin/b\nonly in the second: ./new\n3 files differ\n"))
        self.assertIn("only in the first: ./new", compared((other, "cc  ./new\n"), (FILES, SUMS))[1])

    def test_a_name_with_a_backslash_is_found_in_both_lists(self):
        """sha256sum doubles each backslash of such a name and marks the line with one more. systemd has names like this."""
        files = "644 0:0 17.0 f ./lib/system-systemd\\x2dcryptsetup.slice \n"
        sums = "\\%s  ./lib/system-systemd\\\\x2dcryptsetup.slice\n"
        self.assertEqual(compared((files, sums % "aa"), (files, sums % "aa")), (0, "0 files differ\n"))
        self.assertEqual(compared((files, sums % "aa"), (files, sums % "bb")),
                         (1, "content: ./lib/system-systemd\\x2dcryptsetup.slice\n1 files differ\n"))

    def test_installer_list_keeps_checksums_and_metadata_without_extracting(self):
        """File contents and extended attributes stay out of the public comparison report."""
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as archive:
            item = tarfile.TarInfo("./etc/config")
            item.pax_headers = {"example.key": "an attribute"}
            item.size = 6
            archive.addfile(item, io.BytesIO(b"secret"))
            link = tarfile.TarInfo("./etc/link")
            link.type, link.linkname = tarfile.SYMTYPE, "config"
            archive.addfile(link)
        command = [sys.executable, SCRIPT, "--installer-list"]
        result = subprocess.run(command, input=buf.getvalue(), capture_output=True, check=True)
        entries = json.loads(result.stdout)
        self.assertEqual(entries["./etc/config"]["content"], hashlib.sha256(b"secret").hexdigest())
        self.assertIn("extended headers", entries["./etc/config"])
        self.assertEqual(entries["./etc/link"]["target"], "config")
        self.assertEqual(entries["./etc/link"]["order"], 1)
        self.assertNotIn(b"an attribute", result.stdout)
        self.assertNotIn(b"secret", result.stdout)
        buf.seek(0)
        with tarfile.open(fileobj=buf, mode="a") as archive:
            archive.addfile(link)
        repeated = subprocess.run(command, input=buf.getvalue(), capture_output=True)
        self.assertNotEqual(repeated.returncode, 0)
        self.assertIn(b"Repeated installer archive member", repeated.stderr)

    def test_a_changed_installer_archive_reports_the_member_that_changed(self):
        """New artifacts can explain the nested difference. Older reports still compare normally."""
        path = "./share/beonux/install/files.tar.zst"
        files = f"600 0:0 17.0 f {path} \n"
        a, b = (files, f"aa  {path}\n"), (files, f"bb  {path}\n")
        nested = {"one": {"./etc/file": {"content": "aa"}}, "two": {"./etc/file": {"content": "bb"}}}
        self.assertEqual(compared(a, b, nested), (1, f"inside installer archive: content: ./etc/file\n1 installer members differ\ncontent: {path}\n1 files differ\n"))
        self.assertEqual(compared(a, b), (1, f"content: {path}\n1 files differ\n"))

    def test_the_comparison_says_how_it_is_used(self):
        """Without two folders it explains itself."""
        done = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 1)
        self.assertIn("compare-builds.py FIRST SECOND", done.stderr)


if __name__ == "__main__":
    unittest.main()
