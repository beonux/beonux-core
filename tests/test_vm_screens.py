"""vm_screens.py and its case: the editor, and the keys across two screens, on a stand-in with two rows of windows."""
import json
import sys
import unittest
from unittest import mock

from stand_in_guest import Guest, vm_machine
from test_vm_cases import WithGuest, test_vm, vm_screens

vm_offline = sys.modules["vm_offline"]
Failure = vm_machine.Failure
ONE, TWO = vm_screens.FIRST, vm_screens.SECOND


class Desk(Guest):
    """A computer with two screens. Windows stand in a row on each, and the arrows go from one to the next."""

    fault = None

    def __init__(self, *given):
        """The welcome is the only window at first, and no other row has any."""
        super().__init__(*given)
        self.rows, self.on, self.used, self.now, self.home, self.wide = {ONE: [], TWO: []}, [ONE], None, ONE, {}, 0
        self.left, self.apart = ONE, []

    def plug_in(self, which):
        """The second screen is there from now on."""
        if self.fault != "plug":
            self.on.append((ONE, TWO)[which])
        if self.fault != "still":
            self.draw()

    def model(self):
        """The commands of this case, before those of the others."""
        return (
            (r"displays.kdl$", self.choose),
            (r"--json outputs$", self.outputs),
            (r"output Virtual-2 position set -5000 0$", lambda _: setattr(self, "left", TWO)),
            (r"--json workspaces$", lambda _: json.dumps([{"id": n, "output": name.strip()} for n, name in enumerate(self.rows)])),
            (r"action focus-monitor (\S+)$", self.go_to),
            (r"--class org.beonux.Terminal.Screen(\d)$", self.add),
            (r"action focus-window --id (\d+)$", lambda command: setattr(self, "used", int(command.rsplit(" ", 1)[1]))),
            (r"output Virtual-2 (on|off)$", self.switch),
            (r"--json windows$", lambda _: json.dumps(self.told())),
            *super().model())

    def choose(self, command):
        """One row across both screens, or one for each. The second time that they part is after the one row."""
        self.apart.append("false" in command)
        if self.fault == "swallowed" and self.apart.count(True) == 2:
            self.rows[TWO].pop()

    def outputs(self, _):
        """Where each screen is: 1280 wide, side by side."""
        gap = 100 if self.fault == "gap" else 0
        return json.dumps({name: {"logical": {"x": 0 if name == ONE else 1280 if self.left == ONE else -1280 - gap, "width": 1280}}
                           for name in self.on})

    def told(self):
        """Every window as niri describes it."""
        one = self.apart[-1:] == [False]
        wide = 600.4 + self.wide - (one and self.fault == "narrow")
        return [{"id": window, "workspace_id": 0 if one and self.fault == "short" else n, "is_focused": window == self.used, "layout": {
            "pos_in_scrolling_layout": [at, 1], "tile_size": [wide, 700]}}
                for n, row in enumerate(self.rows.values()) for at, window in enumerate(row, 1)]

    def go_to(self, command):
        """The screen where the next window opens."""
        self.now = ONE if self.fault == "first" else command.rsplit(" ", 1)[1]

    def add(self, _):
        """A window at the right end."""
        window = 2 + sum(map(len, self.rows.values()))
        self.rows[self.now].append(window)

    def switch(self, command):
        """Windows of a screen that is off are on the other one, and go home."""
        if command.endswith("off"):
            self.on, self.home = [ONE], {} if self.fault == "off" else dict.fromkeys(self.rows[TWO])
            self.rows = {ONE: self.rows[ONE], TWO: [] if self.home else self.rows[TWO]}
            self.rows[f"{ONE} "] = list(self.home)
        else:
            self.on, self.rows = [ONE, TWO], {ONE: self.rows[ONE], TWO: [] if self.fault == "lost" else list(self.home)}
            if self.fault == "lost":
                self.rows[ONE] = self.rows[ONE] + list(self.home)

    def ask(self, name, **arguments):
        """The arrows with Super and Alt, and with Control."""
        *held, key = [each["data"] for each in arguments["keys"]]
        if key not in ("left", "right") or self.fault == "deaf":
            super().ask(name, **arguments)
            return
        line = [window for screen in sorted(self.on, key=lambda name: name != self.left) for window in self.rows[screen]]
        at = line.index(self.used)
        if "ctrl" not in held:
            self.used = line[max(0, min(len(line) - 1, at + (1 if key == "right" else -1)))]
            self.wide += self.fault == "wide"
        elif self.fault != "alone":
            here, there = (ONE, TWO) if key == "right" else (TWO, ONE)
            self.rows[here].remove(self.used)
            self.rows[there].insert(0 if key == "right" else len(self.rows[there]), self.used)


class TestScreens(WithGuest):
    """The keys go across, a window goes along, and one screen fewer loses nothing."""

    def desk(self, fault=None, **broken):
        """A computer with this fault."""
        work = self.folder / f"desk-{len(list(self.folder.iterdir()))}"
        work.mkdir()
        found = Desk(None, work, work)
        found.fault, found.broken = fault, broken
        return found

    def test_the_case_of_two_screens_comes_to_the_end(self):
        """It signs in, opens four windows and comes to the end."""
        desk = self.desk()
        with mock.patch.object(test_vm, "close_welcome"), mock.patch.object(vm_screens, "expect_agent") as agent, \
                mock.patch.object(vm_screens, "expect_guard") as guard, \
                mock.patch.object(vm_screens, "expect_video") as video, mock.patch.object(vm_screens, "expect_daily_apps") as daily, mock.patch.object(test_vm, "expect_keys") as keys, \
                mock.patch.object(test_vm, "expect_dot_ai") as talk:
            test_vm.case_screens(desk, None)
        agent.assert_called_once_with(desk)
        guard.assert_called_once_with(desk)
        video.assert_called_once_with(desk)
        daily.assert_called_once_with(desk)
        keys.assert_called_once_with(desk)
        talk.assert_called_once_with(desk, "correcthorse")
        self.assertEqual((desk.screens, desk.rows), (2, {ONE: [2, 3], TWO: [4, 5]}))
        self.assertLessEqual({"greeter", "displays-one", "displays-two", "screen-1", "screen-2", "one-screen", "one-row", "one-row-beside", "left"}, set(desk.shots))
        self.assertEqual(desk.apart, [True, False, True])
        self.assertFalse(desk.network, "the very first sign-in, without a network")
        self.assertTrue((desk.results / "distrobox-create.log").is_file())
        self.assertTrue((desk.results / "distrobox-reopen.log").is_file())
        steps = [i for i, command in enumerate(desk.asked) if "bash /home/beonux/beonux-test-distrobox.sh" in command]
        self.assertEqual(len(steps), 2)
        self.assertTrue(any("niri msg action quit" in command for command in desk.asked[steps[0]:steps[1]]))
        with mock.patch.object(test_vm, "RENDER", None), self.assertRaisesRegex(Failure, "needs a render node"):
            test_vm.case_screens(desk, None)

    def test_a_failed_rootless_container_keeps_its_transcript(self):
        """The disconnected trial must report the failing command even before the desktop checks run."""
        desk = self.desk(**{"bash /home/beonux/beonux-test-distrobox.sh": (1, "could not create the container")})
        with self.assertRaisesRegex(Failure, "could not create the container"):
            vm_offline.expect_local_container(desk)
        self.assertEqual((desk.results / "distrobox-create.log").read_text(), "could not create the container\n")

    def test_an_offer_over_the_window_is_a_fault(self):
        """The title lay under it, and the test was green."""
        guest = self.guest("over")
        drawn = guest.drawn
        with (mock.patch.object(guest, "drawn", lambda said, above: drawn(said + above, above)),
              self.assertRaisesRegex(Failure, "lies over the window")):
            sys.modules["vm_settings"].expect_pill(guest)

    def test_a_first_sign_in_with_a_network_card_proves_nothing(self):
        """The case says so, instead of passing with a network."""
        desk = self.desk(**{vm_offline.CARDS: (0, "/sys/class/net/ens3/device")})
        with mock.patch.object(test_vm, "close_welcome"), self.assertRaisesRegex(Failure, "no network card, and has .*ens3"):
            test_vm.case_screens(desk, None)

    def test_each_fault_of_two_screens_is_told(self):
        """With where the windows are."""
        for fault, words in (("first", "opens on the screen in use"), ("deaf", "Two screens: from window 2 the keys"),
                             ("wide", "Two screens: the windows were at"), ("alone", "With Control, window 3 should be in use"),
                             ("off", "One screen is off, and the windows"), ("lost", "second screen is back, but"),
                             ("short", "The row should end on Virtual-2 and begin on Virtual-1"),
                             ("narrow", "The row changed a window"), ("swallowed", "With a row for each screen again"),
                             ("gap", "should end where the first one starts"),
                             ("still", "did not notice the second screen: 0 of 120 rows changed")):
            with self.subTest(fault), self.assertRaisesRegex(Failure, words):
                vm_screens.expect_screens(self.desk(fault))
        with self.assertRaisesRegex(Failure, r"has two screens, and the window manager \['Virtual-1'\]"):
            vm_screens.expect_screens(self.desk("plug"))

    @mock.patch.object(vm_screens, "expect_daily_apps")
    @mock.patch.object(vm_screens, "expect_video")
    @mock.patch.object(vm_screens, "expect_guard")
    @mock.patch.object(vm_screens, "expect_agent")
    def test_no_command_fails_unnoticed(self, *_):
        """Each one stops the case."""
        whole = self.desk()
        vm_screens.expect_screens(whole)
        for command in dict.fromkeys(whole.asked):
            with self.subTest(command), self.assertRaises(Failure):
                vm_screens.expect_screens(self.desk(**{command: (1, "broken")}))


class TestEditor(WithGuest):
    """Undo and Save in the editor."""

    def test_what_is_pressed(self):
        """A letter is saved, undone, and saved again; then all is copied."""
        guest = self.guest()
        vm_screens.expect_editor(guest)
        self.assertEqual(guest.keys, [["i"], ["x"], ["meta_l", "s"], ["meta_l", "z"], ["meta_l", "s"], ["meta_l", "a"], ["meta_l", "c"]])
        self.assertEqual(guest.shots, ["editor"])


if __name__ == "__main__":
    unittest.main()
