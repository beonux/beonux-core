"""The text editor answers the shortcuts of the desktop, also when no shell started it.

The window manager hands Super and a letter to a terminal as Control, Shift and that letter. Neovim runs here in a
terminal of its own, as the launcher starts it.
"""
import contextlib
import fcntl
import os
import pty
import shutil
import signal
import struct
import subprocess
import tempfile
import termios
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYS = ROOT / "mkosi.extra/etc/xdg/nvim/plugin/beonux-keys.lua"
RECORDER = ROOT / "tests/lua_lines.lua"


def desktop(letter):
    """What a terminal sends for Super and this letter."""
    return f"\x1b[{ord(letter)};6u"


@unittest.skipUnless(shutil.which("nvim"), "needs Neovim")
class TestEditorKeys(unittest.TestCase):
    """One editor with one file for each test."""

    ran = set()

    def setUp(self):
        """Open a file of two lines."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.file, self.kept = self.home / "note.txt", self.home / "copied"
        self.file.write_text("one\ntwo\n", encoding="utf-8")

    def open(self, *more, name=True):
        """Start it with our keys, and with a clipboard that is a file."""
        clip = (f"let g:clipboard = {{'name': 'file', 'copy': {{'+': ['tee', '{self.kept}'], '*': ['tee', '{self.kept}']}}, "
                f"'paste': {{'+': ['cat', '{self.kept}'], '*': ['cat', '{self.kept}']}}}}")
        ours, theirs = pty.openpty()
        fcntl.ioctl(theirs, termios.TIOCSWINSZ, struct.pack("4H", 24, 80, 0, 0))
        env = {**os.environ, "TERM": "xterm-kitty", "LUA_LINES": f"{self.home}/lines", "LUA_FILE": str(KEYS)}
        self.editor = subprocess.Popen(["nvim", "--clean", "-n", "--cmd", clip, "--cmd", f"luafile {RECORDER}", *more,
                                        "--cmd", f"set rtp^={KEYS.parents[1]}", *([str(self.file)] if name else [])],
                                       stdin=theirs, stdout=theirs, stderr=theirs, env=env, cwd=self.home, start_new_session=True)
        os.close(theirs)
        self.addCleanup(self.close, ours)
        self.terminal, self.shown = ours, b""
        self.watcher = threading.Thread(target=self.watch, daemon=True)
        self.watcher.start()
        end = time.monotonic() + 60
        while b"SetUserVar=beonux_editor=" not in self.shown and time.monotonic() < end:
            time.sleep(0.02)

    def watch(self):
        """Read what it draws, or it would wait, and answer whether the terminal is well."""
        try:
            while part := os.read(self.terminal, 65536):
                self.shown += part
                os.write(self.terminal, b"\x1b[0n" * part.count(b"\x1b[5n") + b"\x1b[?62c" * part.count(b"\x1b[c"))
        except OSError:
            pass

    def close(self, ours):
        """End it, however it is, and what it started. While one of them lives, closing the terminal can wait for ever."""
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(self.editor.pid, signal.SIGKILL)
        self.editor.wait()
        self.watcher.join(5)
        os.close(ours)

    def press(self, *keys):
        """Type these, one after the other. Escape has a code of its own, so it never joins the next key."""
        os.write(self.terminal, "".join("\x1b[27u" if key == "\x1b" else key for key in keys).encode())

    def wait_for(self, wanted, look):
        """Look until this is what there is. The editor needs a moment, and a busy computer needs more of them."""
        end, found = time.monotonic() + 60, None
        while time.monotonic() < end:
            found = look() if callable(look) else look.exists() and look.read_text(encoding="utf-8")
            if found == wanted:
                return
            time.sleep(0.02)
        self.assertEqual(found, wanted)

    def leave(self, how=":qa!\r"):
        """End it as a person does, and keep which lines ran."""
        self.press("\x1b", "\x1b", how)
        self.editor.wait(60)
        type(self).ran |= set(map(int, (self.home / "lines").read_text(encoding="utf-8").split()))

    def text(self):
        """Save, leave, and read the file."""
        self.leave(":wq!\r")
        return self.file.read_text(encoding="utf-8")

    def test_undo_undoes_and_never_stops_the_editor(self):
        """In each way of working, with Control alone too. A stopped editor would never end here."""
        for undo in (desktop("z"), "\x1a"):
            for name, keys in (("reading", ("ix", "\x1b", undo)), ("writing", ("ix", undo)), ("choosing", ("ix", "\x1b", "v", undo))):
                with self.subTest(name, undo=undo):
                    self.open()
                    self.press(*keys)
                    self.assertEqual(self.text(), "one\ntwo\n")

    def test_save_writes_the_file_at_once(self):
        """The file has the text at once."""
        self.open()
        self.press("ix", desktop("s"))
        self.wait_for("xone\ntwo\n", self.file)
        self.press("y")
        self.assertEqual(self.text(), "xyone\ntwo\n", "writing goes on")

    def test_a_new_text_is_asked_for_its_name(self):
        """And stays as it is when the person gives none."""
        self.open(name=False)
        self.press("inew", desktop("s"), "\x1b", desktop("s"), "other.txt\r")
        self.wait_for("new\n", self.home / "other.txt")
        self.leave()

    def test_a_file_that_cannot_be_saved_says_so(self):
        """The editor goes on."""
        self.open("-R")
        self.press("ix", desktop("s"))
        self.wait_for(True, lambda: b"readonly" in self.shown)
        self.leave()

    def test_select_all_copy_and_cut_use_the_clipboard(self):
        """The clipboard is the one of all apps. The terminal itself pastes."""
        self.open()
        self.press(desktop("a"), desktop("c"))
        self.wait_for("one\ntwo\n", self.kept)
        self.press("ggi", desktop("a"), "\x1b", "ggv", desktop("x"))
        self.wait_for("o", self.kept)
        self.assertEqual(self.text(), "ne\ntwo\n")

    def test_find_goes_to_the_word(self):
        """Then the first letters of a word go there."""
        self.open()
        self.press("i", desktop("f"), "two\r", "X")
        self.assertEqual(self.text(), "one\nXtwo\n")

    def test_the_keys_of_the_person_stay(self):
        """What was set before is not changed."""
        self.open("--cmd", "nnoremap <C-S-z> ix<Esc>")
        self.press(desktop("z"))
        self.assertEqual(self.text(), "xone\ntwo\n")

    def test_the_terminal_knows_that_it_shows_the_editor(self):
        """So it leaves these keys to the editor, until that ends."""
        self.open()
        self.assertIn(b"\x1b]1337;SetUserVar=beonux_editor=MQ==\x07", self.shown)
        self.text()
        self.wait_for(True, lambda: b"\x1b]1337;SetUserVar=beonux_editor\x07" in self.shown)

    def test_the_terminal_does_nothing_with_the_editors_keys(self):
        """In a shell Super and S would paste, and Super and Z would scroll."""
        rules = (ROOT / "mkosi.extra/usr/share/beonux/kitty/kitty.conf").read_text(encoding="utf-8")
        for key in "afsxz":
            nothing, editor = f"\nmap kitty_mod+{key} discard_event\n", f"\nmap --when-focus-on var:beonux_editor kitty_mod+{key}\n"
            self.assertIn(nothing, rules)
            self.assertGreater(rules.find(editor), rules.find(nothing))

    @classmethod
    def tearDownClass(cls):
        """Every line of the file ran in one of the tests."""
        lines = enumerate(KEYS.read_text(encoding="utf-8").split("\n"), 1)
        code = {n for n, line in lines if line.strip() and not line.strip().startswith(("--", "end", "}", "local function"))
                and not line.endswith("= function()")}
        if missed := sorted(code - cls.ran):
            raise AssertionError(f"These lines of {KEYS.name} never ran: {missed}")


if __name__ == "__main__":
    unittest.main()
