"""Automated module for `tests/test_ai_search.py`."""
import json
import os
import subprocess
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

    def test_search_respects_exclusions_and_aiignore(self):
        """Run `test_search_respects_exclusions_and_aiignore`."""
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
        res = subprocess.run(["zsh", "-n", str(ZSH_WIDGET)], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_the_assistant_comes_from_its_own_repository(self):
        """A second copy here would hide the packaged one."""
        copies = [str(path) for name in ("beonux-assist", "beonux-ai*", "BeonuxAI", "95-beonux-ai-env.sh") for path in (ROOT / "mkosi.extra").rglob(name)]
        self.assertEqual(copies, [])
        self.assertIn("\n    beonux-ai\n", (ROOT / "mkosi.conf").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
