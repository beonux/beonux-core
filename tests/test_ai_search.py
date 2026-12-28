"""Automated module for `tests/test_ai_search.py`."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEARCH_BIN = ROOT / "mkosi.extra" / "usr" / "bin" / "beonux-search"
ZSH_WIDGET = ROOT / "mkosi.extra" / "etc" / "zsh" / "beonux-shift-tab.zsh"


class TestBeonuxAISearch(unittest.TestCase):
    """Test suite `TestBeonuxAISearch`."""
    def setUp(self):
        """Run `setUp`."""
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        (self.home / "notes").mkdir()
        (self.home / "notes" / "roadmap.md").write_text("Beonux AI notes", encoding="utf-8")
        (self.home / ".ssh").mkdir()
        (self.home / ".ssh" / "id_ed25519").write_text("PRIVATE", encoding="utf-8")
        (self.home / "secret.key").write_text("KEY", encoding="utf-8")
        (self.home / ".aiignore").write_text("ignored_dir/\n", encoding="utf-8")
        (self.home / "ignored_dir").mkdir()
        (self.home / "ignored_dir" / "roadmap_secret.md").write_text("hidden", encoding="utf-8")

    def tearDown(self):
        """Run `tearDown`."""
        self.tmp.cleanup()

    def env(self):
        """Run `env`."""
        return dict(
            os.environ,
            HOME=str(self.home),
            XDG_CONFIG_HOME=str(self.home / ".config"),
            XDG_DATA_HOME=str(self.home / ".local" / "share"),
        )

    def allow(self, allowed=True):
        """A person turns reading on or off."""
        policy = self.home / ".config/beonux/ai-policy.json"
        policy.parent.mkdir(parents=True, exist_ok=True)
        policy.write_text(json.dumps({"allow_file_read": allowed}), encoding="utf-8")

    def found(self, word):
        """The files that search finds, by their place."""
        out = subprocess.check_output(
            ["python3", str(SEARCH_BIN), word, "--scope", "files", "--root", str(self.home), "--json"],
            text=True,
            env=self.env(),
        )
        return [item["rel"] for item in json.loads(out)["results"]]

    def test_no_file_is_read_before_a_person_allows_it(self):
        """A new account has no permissions file. Settings shows the switch off then, so search reads nothing."""
        self.assertEqual(self.found("roadmap"), [])
        index = self.home / ".local/share/beonux/search.db"
        self.assertNotIn(b"Beonux AI notes", index.read_bytes())
        self.allow()
        self.assertEqual(self.found("roadmap"), ["notes/roadmap.md"])
        self.allow(False)
        self.assertEqual(self.found("roadmap"), [])
        self.assertNotIn(b"Beonux AI notes", index.read_bytes())

    def test_search_knows_the_files_as_they_are_now(self):
        """A new file, a changed one and one that is gone, without being told."""
        self.allow()
        self.assertEqual(self.found("walnut"), [])
        note = self.home / "notes/tree.md"
        note.write_text("walnut", encoding="utf-8")
        self.assertEqual(self.found("walnut"), ["notes/tree.md"])
        note.write_text("chestnut", encoding="utf-8")
        self.assertEqual((self.found("walnut"), self.found("chestnut")), ([], ["notes/tree.md"]))
        note.unlink()
        self.assertEqual(self.found("chestnut"), [])
        kept = list((self.home / ".local/share/beonux").iterdir())
        self.assertEqual([path.name for path in kept], ["search.db"], "nothing is left lying about")
        self.assertEqual(kept[0].stat().st_mode & 0o777, 0o600)

    def test_every_kind_of_rule_leaves_files_out(self):
        """By place, by ending in any case, by pattern, and in .aiignore by name or place."""
        (self.home / ".aiignore").write_text("# mine\nignored_dir/\n*.log.txt\nnotes/one.md\n", encoding="utf-8")
        places = ["Private/a.md", "project/node_modules/b.md", "c.KEY", "notes/d.log.txt", "notes/one.md",
                  "ignored_dir/e.md", "Privately/f.md", "notes/one.md.txt"]
        for place in places:
            (self.home / place).parent.mkdir(parents=True, exist_ok=True)
            (self.home / place).write_text("walnut", encoding="utf-8")
        self.allow()
        policy = self.home / ".config/beonux/ai-policy.json"
        rules = {"allow_file_read": True, "excluded_paths": ["~/Private", "**/node_modules/**"]}
        policy.write_text(json.dumps(rules), encoding="utf-8")
        self.assertEqual(sorted(self.found("walnut")), ["Privately/f.md", "notes/one.md.txt"])

    def test_search_goes_on_without_a_clipboard(self):
        """The clipboard's program may be missing."""
        out = subprocess.check_output(
            [sys.executable, str(SEARCH_BIN), "roadmap", "--root", str(self.home), "--json"],
            text=True,
            env=self.env() | {"PATH": str(self.home)},
        )
        self.assertEqual([i for i in json.loads(out)["results"] if i["kind"] != "app"], [])

    def test_a_pipe_or_a_broken_link_does_not_stop_search(self):
        """Opening a pipe would wait for ever."""
        self.allow()
        os.mkfifo(self.home / "notes/pipe.txt")
        (self.home / "notes/gone.txt").symlink_to("nowhere")
        (self.home / "notes/walnut.txt").write_text("walnut", encoding="utf-8")
        self.assertEqual(self.found("walnut"), ["notes/walnut.txt"])

    def test_search_respects_exclusions_and_aiignore(self):
        """Run `test_search_respects_exclusions_and_aiignore`."""
        self.allow()
        out = subprocess.check_output(
            ["python3", str(SEARCH_BIN), "roadmap", "--scope", "files", "--root", str(self.home), "--json"],
            text=True,
            env=self.env(),
        )
        data = json.loads(out)
        self.assertTrue(Path(data["db"]).name == "search.db" and Path(data["db"]).exists())
        paths = [r["rel"] for r in data["results"]]
        self.assertIn("notes/roadmap.md", paths)
        self.assertNotIn("ignored_dir/roadmap_secret.md", paths)

    def test_search_blocks_keys_and_ssh(self):
        """Run `test_search_blocks_keys_and_ssh`."""
        self.allow()
        out = subprocess.check_output(
            ["python3", str(SEARCH_BIN), "secret", "--scope", "files", "--root", str(self.home), "--json"],
            text=True,
            env=self.env(),
        )
        self.assertEqual(json.loads(out)["count"], 0)

    def test_search_obeys_the_permissions(self):
        """No file is read when the person turned that off."""
        policy = self.home / ".config/beonux/ai-policy.json"
        policy.parent.mkdir(parents=True)
        # A comma too many, as a person may type it, must not open the files again.
        for saved in ('{"allow_file_read": false}', '{"allow_file_read": false,}', '{"allow_file_read": "false"}', "[]"):
            with self.subTest(saved=saved):
                policy.write_text(saved, encoding="utf-8")
                out = subprocess.check_output(
                    ["python3", str(SEARCH_BIN), "roadmap", "--scope", "files", "--root", str(self.home),
                     "--reindex", "--json"],
                    text=True,
                    env=self.env(),
                )
                self.assertEqual(json.loads(out)["count"], 0)

    def test_shift_tab_zsh_syntax(self):
        """Run `test_shift_tab_zsh_syntax`."""
        res = subprocess.run(["zsh", "-n", str(ZSH_WIDGET)], check=False, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_the_assistant_comes_from_its_own_repository(self):
        """A second copy here would hide the packaged one."""
        copies = [str(path) for name in ("beonux-assist", "beonux-ai*", "BeonuxAI", "95-beonux-ai-env.sh") for path in (ROOT / "mkosi.extra").rglob(name)]
        self.assertEqual(copies, [])
        self.assertIn("\n    beonux-ai\n", (ROOT / "mkosi.conf").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
