"""vm_keys.py on a stand-in whose windows are terminals that hear the keys."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from test_vm_cases import RUN, WithGuest, vm_keys, vm_screens

Failure = vm_machine.Failure
SIZES = {("ctrl", "shift", "equal"): -8, ("ctrl", "minus"): 8}
# What an image of 1280 points gave on 31 December 2026.
WIDTHS = 770, 1254, 304, 620


class Shell:
    """One tab: its folder, its number, and what is typed in it."""

    def __init__(self, number, folder="/home/beonux"):
        """Nothing is typed yet."""
        self.number, self.folder, self.line, self.answer = number, folder, "", ""


class Desk(Guest):
    """A computer with terminals. A key in `deaf` does nothing; `fault` breaks something else."""

    fault, deaf = None, ()

    def __init__(self, *given):
        """The welcome window is there first."""
        super().__init__(*given)
        self.tabs, self.used, self.count = {2: []}, 2, 0
        self.wide, self.more, self.search, self.chosen, self.board, self.told = 0, 0, False, False, "", ""

    def model(self):
        """The commands of these checks, before those of the others."""
        return (
            (r"--json workspaces$", json.dumps([{"id": 1, "output": vm_screens.FIRST}])),
            (r"--json windows$", lambda _: json.dumps([{"id": window, "workspace_id": 1, "is_focused": window == self.used, "layout": {
                "pos_in_scrolling_layout": [1, 1], "tile_size": [WIDTHS[self.wide % len(WIDTHS)], 700]}} for window in self.tabs])),
            (r"action close-window --id (\d+)$", lambda command: self.shut(int(command.rsplit(" ", 1)[1]))),
            (r"^rm -f /home/beonux/said$", lambda _: setattr(self, "told", "")),
            (r"^cat /home/beonux/said ", lambda _: self.told),
            (r"wl-paste", lambda _: self.board),
            *super().model())

    def open(self, folder="/home/beonux", window=None):
        """A tab in this window, or a new window with one."""
        self.count += 1
        window = window or max(self.tabs) + 1
        self.tabs.setdefault(window, []).append(Shell(self.count, folder))
        self.used, self.more, self.search = self.used if self.fault == "behind" else window, 0, False

    def shut(self, window):
        """The window is gone, and the last of the others hears the keys."""
        del self.tabs[window]
        if self.fault == "both" and len(self.tabs) > 1:
            del self.tabs[max(self.tabs)]
        self.used = max(self.tabs)

    def close_tab(self):
        """The last tab takes its window along."""
        self.tabs[self.used].pop()
        if not self.tabs[self.used]:
            self.shut(self.used)

    def enter(self, shell):
        """The shell runs what was typed."""
        if shell.line.startswith("sleep"):
            return
        line, shell.line = shell.line, ""
        if line in ("sh /home/beonux/say", "sh /home/beonux/say 3") and self.fault != "mute":
            self.told = f"{120 + self.more} {shell.folder} /dev/pts/{shell.number}"
        elif line.startswith("cd "):
            shell.folder = line[3:]
        elif line.startswith("echo "):
            shell.answer = line[5:]

    def ask(self, name, **arguments):
        """The keys go to the terminal in use."""
        keys = tuple(each["data"] for each in arguments["keys"])
        if keys in self.deaf:
            return
        shell = self.tabs[self.used][-1] if self.tabs[self.used] else None
        deeds = {
            ("meta_l", "ret"): self.open, ("meta_l", "n"): self.open,
            ("meta_l", "t"): lambda: self.open("/home/beonux" if self.fault == "home" else shell.folder, self.used),
            ("meta_l", "w"): self.close_tab,
            ("meta_l", "alt", "f"): lambda: setattr(self, "wide", self.wide + 1),
            ("meta_l", "f"): lambda: setattr(self, "search", True), ("esc",): lambda: setattr(self, "search", False),
            ("ctrl", "shift", "up"): lambda: setattr(self, "chosen", True),
            ("meta_l", "c"): lambda: setattr(self, "board", shell.answer if self.chosen else self.board),
            ("meta_l", "v"): lambda: setattr(shell, "line", shell.line + self.board),
            ("ctrl", "0"): lambda: setattr(self, "more", 0), ("ctrl", "c"): lambda: setattr(shell, "line", ""),
        }
        if keys in deeds:
            deeds[keys]()
        elif keys in SIZES:
            self.more += SIZES[keys]
        elif not self.search and keys == ("ret",):
            self.enter(shell)
        elif not self.search:
            shell.line += {"spc": " ", "minus": "-", "slash": "/"}.get(keys[0], keys[0])


class TestKeys(WithGuest):
    """Every key does what the handbook says, and one that does not is named."""

    def desk(self, fault=None, *deaf):
        """A computer with this fault, or without these keys."""
        work = Path(tempfile.mkdtemp(dir=self.folder))
        found = Desk(None, work, work)
        found.fault, found.deaf = fault, deaf
        return found

    def test_all_keys_work_and_every_terminal_is_closed(self):
        """Only the window from before is left, and the search was kept as a picture."""
        desk = self.desk()
        vm_keys.expect_keys(desk)
        self.assertEqual((list(desk.tabs), desk.shots), ([2], ["terminal-search", "terminal-failed", "terminal-stopped-light", "terminal-stopped-dark"]))
        self.assertIn("rm -f /home/beonux/say /home/beonux/said", desk.asked)

    def test_the_picture_of_a_failed_command_waits_for_its_answer(self):
        """The answer of the command before was still there, and the picture showed half a line."""
        desk, told = self.desk(), []
        type_it = desk.type
        with mock.patch.object(desk, "type", side_effect=lambda text, *more: (told.append((text, desk.told)), type_it(text, *more))):
            vm_keys.expect_keys(desk)
        self.assertIn(("sh /home/beonux/say 3", ""), told)

    def test_the_widths_are_those_of_the_settings_that_ship(self):
        """One more there is one more here, and a width that is not there is found."""
        self.assertEqual(vm_keys.shares(), [0.25, 0.5, 0.61803, 1.0])
        with mock.patch.object(vm_keys, "shares", return_value=[0.33, 0.5, 0.61803, 1.0]), self.assertRaisesRegex(Failure, "4 widths"):
            vm_keys.expect_width(self.desk(), 2)

    def test_a_key_that_does_nothing_is_named(self):
        """With what was seen instead."""
        for keys, words in (
                (("meta_l", "ret"), "meta_l [+] ret opened no window"),
                (("meta_l", "alt", "f"), r"4 widths, .* and back, not \[770, 770, 770, 770, 770\]"),
                (("meta_l", "t"), "Super and T should open a tab in /tmp, not /dev/pts/2 in /tmp beside /dev/pts/2"),
                (("meta_l", "w"), "Super and W should close /dev/pts/3 and show /dev/pts/2, not /dev/pts/3"),
                (("meta_l", "n"), "meta_l [+] n opened no window"),
                (("ctrl", "shift", "equal"), r"With 120 columns, Control with [+], 0, - and 0 gave \[120, 120, 128, 120\]"),
                (("ctrl", "0"), r"gave \[112, 112, 120, 120\]"),
                (("meta_l", "f"), "Super and F opened no search: the shell heard the letters"),
                (("ctrl", "c"), "After Control and C: the terminal does not answer"),
                (("esc",), "After Escape in the search: the terminal does not answer"),
                (("meta_l", "c"), "should copy the answer 'sh /home/beonux/say', not ''"),
                (("meta_l", "v"), "After Super and V: the terminal does not answer")):
            with self.subTest(keys), self.assertRaisesRegex(Failure, words):
                vm_keys.expect_keys(self.desk(None, keys))

    def test_a_key_that_does_something_else_is_told(self):
        """A tab in the wrong folder, a second window that closes too, and a window that hears nothing."""
        for fault, words in (("home", "open a tab in /tmp, not /dev/pts/3 in /home/beonux"), ("both", "closed the wrong window too"),
                             ("behind", "opened no window"), ("mute", "A new terminal: the terminal does not answer")):
            with self.subTest(fault), self.assertRaisesRegex(Failure, words):
                vm_keys.expect_keys(self.desk(fault))

    def test_one_broken_key_hides_no_other(self):
        """Both are told, each with a picture, and the terminals are closed all the same."""
        desk = self.desk(None, ("meta_l", "alt", "f"), ("meta_l", "c"))
        with self.assertRaisesRegex(Failure, r"(?s)4 widths.*copy the answer"):
            vm_keys.expect_keys(desk)
        self.assertLessEqual({"keys-width", "keys-copy"}, set(desk.shots))
        self.assertEqual(list(desk.tabs), [2])

    @unittest.skipUnless(sys.platform == "linux", "Needs the script program of Linux")
    def test_the_program_in_the_terminal_tells_three_things(self):
        """Its columns, its folder and its tab, in a real terminal."""
        place = self.folder / "said"
        shell = vm_keys.SCRIPT.replace(vm_keys.SAID, str(place))
        # The other tests have a stand-in for gpg in the place of subprocess.run.
        RUN(["script", "--quiet", "--command", f"cd /tmp && {shell}", "/dev/null"], check=True, stdout=subprocess.DEVNULL)
        self.assertRegex(place.read_text(encoding="utf-8"), r"^\d+ /tmp /dev/pts/\d+\n$")


if __name__ == "__main__":
    unittest.main()
