"""Automated module for `tests/test_ai_search.py`."""
import contextlib
import json
import os
import sqlite3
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

    def run_search(self, *args):
        """What the program prints for these arguments, with a desktop whose clipboard knows four entries."""
        dms = self.home / ".bin/dms"
        dms.parent.mkdir(exist_ok=True)
        dms.write_text(f"#!{sys.executable}\n" + """import json, sys
assert sys.argv[1:3] + sys.argv[4:7] == ["clipboard", "search", "--text", "--json", "--limit"], sys.argv
words = [word for word in ("a walnut", "nothing", "WALNUT", "walnuts") if sys.argv[3].lower() in word.lower()]
print(json.dumps({"entries": [{"preview": word} for word in words[:int(sys.argv[7])]]}))
""", encoding="utf-8")
        dms.chmod(0o755)
        env = self.env() | {"PATH": f"{dms.parent}{os.pathsep}{os.environ['PATH']}"}
        return subprocess.check_output([sys.executable, SEARCH_BIN, *args, "--root", self.home], text=True, env=env)

    def program(self, name, shown):
        """Give the person a program with this menu entry."""
        entry = self.home / f".local/share/applications/{name}.desktop"
        entry.parent.mkdir(parents=True, exist_ok=True)
        entry.write_text(f"[Desktop Entry]\nType=Application\nName={shown}\nName[de]=Nuss\n", encoding="utf-8")
        return entry

    def test_programs_are_found_by_name_and_by_file(self):
        """The scope leaves the files and the clipboard out. An entry whose program is gone keeps its file name."""
        self.allow()
        (self.home / "notes/walnut.md").write_text("walnut", encoding="utf-8")
        entry = self.program("org.example.nuts", "Walnut Board")
        self.assertEqual(self.run_search("walnut", "--scope", "apps"), f"[app] Walnut Board \u2014 {entry}\n")
        gone = entry.with_name("chestnut.desktop")
        gone.symlink_to("nowhere")
        self.assertEqual(self.run_search("chestnut", "--scope", "apps"), f"[app] chestnut \u2014 {gone}\n")

    def test_the_clipboard_is_searched_in_any_case_up_to_the_limit(self):
        """Its entries have no place to show."""
        self.assertEqual(self.run_search("walnut", "--scope", "clipboard"),
                         "[clipboard] a walnut\n[clipboard] WALNUT\n[clipboard] walnuts\n")
        found = json.loads(self.run_search("Walnut", "--json", "--limit", "2"))
        self.assertEqual([item["title"] for item in found["results"]], ["a walnut", "WALNUT"])

    def test_the_limit_holds_when_more_files_are_found(self):
        """The desktop asks for as many as it can show."""
        self.allow()
        for number in range(6):
            (self.home / f"notes/walnut-{number}.md").write_text("walnut", encoding="utf-8")
        self.assertEqual(json.loads(self.run_search("walnut", "--json", "--limit", "3"))["count"], 3)

    def test_the_index_can_be_made_without_a_question(self):
        """The program says where it is, for a person and for a program. A question of spaces finds nothing."""
        index = self.home / ".local/share/beonux/search.db"
        self.assertEqual(self.run_search("--reindex"), f"Indexed: {index}\n")
        self.assertEqual(json.loads(self.run_search("--reindex", "--json")), {"indexed": str(index)})
        self.assertEqual(self.run_search("  "), "")

    def test_a_damaged_index_is_made_again(self):
        """Search must not stay empty after a full disk or a crash."""
        self.allow()
        index = self.home / ".local/share/beonux/search.db"
        index.parent.mkdir(parents=True)
        index.write_bytes(b"this is no database, and it is long enough to be refused" * 40)
        self.assertEqual(self.found("roadmap"), ["notes/roadmap.md"])

    def test_an_index_without_its_table_finds_nothing_until_it_is_made_again(self):
        """Its mark is right, so only the question shows the damage. Search does not stop with an error."""
        self.program("nuts", "Walnut Board")
        self.assertIn("Walnut Board", self.run_search("walnut", "--scope", "apps"))
        with contextlib.closing(sqlite3.connect(self.home / ".local/share/beonux/search.db")) as index:
            index.execute("DROP TABLE items_fts")
        self.assertEqual(self.run_search("walnut", "--scope", "apps"), "")
        self.assertIn("Walnut Board", self.run_search("walnut", "--scope", "apps", "--reindex"))

    def test_a_home_without_a_list_of_its_own_is_searched(self):
        """Few people write an .aiignore."""
        self.allow()
        (self.home / ".aiignore").unlink()
        self.assertEqual(sorted(self.found("roadmap")), ["ignored_dir/roadmap_secret.md", "notes/roadmap.md"])

    def test_a_question_that_is_no_search_finds_nothing(self):
        """A lone quotation mark, as while a person is still typing."""
        self.program("nuts", "Walnut Board")
        self.assertEqual(json.loads(self.run_search('"', "--scope", "apps", "--json"))["results"], [])

    def test_a_file_that_may_not_be_read_is_found_by_its_name(self):
        """Its text stays closed, and search goes on."""
        self.allow()
        (self.home / "notes/walnut.md").write_text("chestnut", encoding="utf-8")
        (self.home / "notes/walnut.md").chmod(0)
        self.assertEqual((self.found("walnut"), self.found("chestnut")), (["notes/walnut.md"], []))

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

    def test_the_launcher_hears_whether_files_may_be_read(self):
        """Nothing found and not allowed to look are two things, and a word that starts with a dash is a word."""
        def answer(*words):
            """What the launcher gets."""
            command = [sys.executable, str(SEARCH_BIN), "--scope", "files", "--json", "--limit", "20", "--", *words]
            return json.loads(subprocess.run(command, env=self.env(), capture_output=True, text=True, check=True).stdout)
        self.assertEqual((answer("roadmap")["files_allowed"], answer("roadmap")["results"]), (False, []))
        self.allow()
        self.assertEqual((answer("--limit")["files_allowed"], answer("--limit")["results"]), (True, []))

    def test_the_text_of_a_password_file_is_never_kept(self):
        """Its name is enough to find it. The same goes for a link, which may lead to a closed folder."""
        self.allow()
        (self.home / "notes/my passwords.txt").write_text("walnut", encoding="utf-8")
        (self.home / ".ssh/config.txt").write_text("walnut", encoding="utf-8")
        (self.home / "notes/link.txt").symlink_to(self.home / ".ssh/config.txt")
        self.assertEqual(self.found("walnut"), [])
        self.assertNotIn(b"walnut", (self.home / ".local/share/beonux/search.db").read_bytes())
        self.assertEqual((self.found("passwords"), self.found("link")), (["notes/my passwords.txt"], ["notes/link.txt"]))

    def test_a_name_comes_before_a_text(self):
        """Who types a word most often wants the file of that name."""
        self.allow()
        (self.home / "notes/a.md").write_text("walnut " * 50, encoding="utf-8")
        (self.home / "notes/walnut.md").write_text("tree " * 400, encoding="utf-8")
        self.assertEqual(self.found("walnut"), ["notes/walnut.md", "notes/a.md"])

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

    def test_zsh_can_read_the_widget(self):
        """Run `test_zsh_can_read_the_widget`."""
        res = subprocess.run(["zsh", "-n", str(ZSH_WIDGET)], check=False, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_the_assistant_comes_from_its_own_repository(self):
        """A second copy here would hide the packaged one."""
        copies = [str(path) for name in ("beonux-assist", "beonux-ai*", "BeonuxAI", "95-beonux-ai-env.sh") for path in (ROOT / "mkosi.extra").rglob(name)]
        self.assertEqual(copies, [])
        self.assertIn("\n    beonux-ai\n", (ROOT / "mkosi.conf").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
