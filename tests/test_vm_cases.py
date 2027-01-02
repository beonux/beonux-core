"""The cases of test-vm.py pass on a system that keeps every promise, and fail when one is broken."""

import contextlib
import hashlib
import http.client
import http.server
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

from stand_in_guest import GOOD, SECTOR, Guest, vm_machine
from stand_in_vm import SCRIPTS, Clock, load

test_vm = load("test-vm")
vm_agent, vm_controls, vm_desktop, vm_documents, vm_failed, vm_guard, vm_keys, vm_lock, vm_portals, vm_preview, vm_refusals, vm_screens, vm_settings, vm_sun, vm_text, vm_times = (
    sys.modules[f"vm_{name}"] for name in ("agent", "controls", "desktop", "documents", "failed", "guard", "keys", "lock", "portals", "preview", "refusals", "screens", "settings", "sun", "text", "times"))
Failure, vm_memory = vm_machine.Failure, sys.modules["vm_memory"]
# What a case asks although it goes on whatever the answer is.
ANY_ANSWER = ("niri msg action quit",)
RUN = subprocess.run


class QuickServer(http.server.ThreadingHTTPServer):
    """The script's server, which stops at once when a test is over."""

    def serve_forever(self, poll_interval=0.01):
        """Look often whether it should stop."""
        super().serve_forever(poll_interval)


class WithGuest(unittest.TestCase):
    """One computer with the made-up system, one release for it, and a clock that does not wait."""

    def setUp(self):
        """Put the stand-ins in place. The host has a graphics card."""
        # The script leaves the end of the files it sums up to Python, which would say so here each time.
        self.enterContext(warnings.catch_warnings())
        warnings.simplefilter("ignore", ResourceWarning)
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.clock = Clock()
        for module in (test_vm, vm_agent, vm_desktop, vm_documents, vm_failed, vm_guard, vm_keys, vm_lock, vm_memory, vm_portals, vm_preview, vm_refusals, vm_screens, vm_settings, vm_text, vm_times, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=self.clock, PATIENCE=1))
        self.enterContext(mock.patch.object(test_vm, "RENDER", Path("/dev/dri/renderD128")))
        self.enterContext(mock.patch.object(http.server, "ThreadingHTTPServer", QuickServer))
        self.quantum = self.enterContext(mock.patch.object(test_vm, "expect_quantum_safe"))
        self.enterContext(mock.patch.object(test_vm, "expect_fair_count"))
        self.without_disk = self.enterContext(mock.patch.object(test_vm, "expect_stop_without_disk"))
        # The place where it is noon moves on, so two runs of a case would not ask the same.
        self.enterContext(mock.patch.object(vm_sun, "time", mock.Mock(time=lambda: 0)))
        self.gpg = []
        self.enterContext(mock.patch.object(test_vm.subprocess, "run", self.sign))
        self.enterContext(mock.patch.object(test_vm.subprocess, "check_output", self.sign))
        self.said = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.said))

    def sign(self, command, **_):
        """Stands in for gpg: the public key of a folder is its name, and a signature says whose it is."""
        self.gpg.append(command)
        name = Path(command[command.index("--homedir") + 1]).name.encode()
        if "--detach-sign" in command:
            Path(command[command.index("--output") + 1]).write_bytes(b"signed by " + name)
        return name

    def guest(self, name="guest", **broken):
        """A new computer, whose answers to some commands are others."""
        work = self.folder / name
        work.mkdir()
        found = Guest(None, work, work)
        found.broken = broken
        return found

    def release(self, name="work"):
        """Version 0.0.2 in a folder, and the site that offers it."""
        build, work = self.folder / f"{name}-build", self.folder / name
        for folder in (build, work):
            folder.mkdir()
        for file in ("beonux_0.0.2.efi", "beonux_0.0.2.usr.0a1b.raw.zst", "beonux_0.0.2.usr-verity.0a1b.raw.zst",
                     "beonux_0.0.2.raw.zst", "beonux_0.0.2.manifest"):
            (build / file).write_text(file, encoding="utf-8")
        found = test_vm.Release(build, work)
        self.addCleanup(found.server.server_close)
        self.addCleanup(found.server.shutdown)
        return found

    def run_case(self, case, name="guest", broken=None):
        """Run a case on a new computer and return that."""
        guest = self.guest(name)
        guest.broken = broken or {}
        guest.write_disk()
        release = self.release(f"{name}-release") if case in ("update", "rollback", "trial") else None
        if release:
            guest.site = release.site
        if case in ("rollback", "trial"):
            guest.healthy = {"0.0.1"}
        test_vm.CASES[case](guest, release)
        return guest

    def fails(self, case, words, broken):
        """The case fails for the reason that fits the broken promise."""
        name = f"{case}-{len(list(self.folder.iterdir()))}"
        with self.subTest(case=case, words=words), self.assertRaisesRegex(Failure, words):
            self.run_case(case, name, broken)


class TestEveryPromise(WithGuest):
    """No command of a case may fail unnoticed."""

    def check(self, case):
        """Run the case once, then once for each of its commands with that one failing."""
        # The site has another port each time, so a command counts up to its address.
        asked = dict.fromkeys(command.partition("10.0.2.2")[0] for command in self.run_case(case).asked)
        silent = []
        for number, command in enumerate(asked):
            if any(part in command for part in ANY_ANSWER) or command == "pgrep -u beonux":
                continue
            try:
                self.run_case(case, f"{number}", {command: (1, "broken")})
            except Failure:
                continue
            silent.append(command)
        return asked, silent

    def test_the_sign_in_case_asks_and_stops_at_a_failure(self):
        """Every command that fails there stops the case."""
        asked, silent = self.check("signin")
        self.assertGreater(len(asked), 70)
        self.assertEqual(silent, [])

    def test_the_tamper_case_ends_with_a_refusal(self):
        """The last command there must fail, so it is not tried here."""
        _, silent = self.check("tamper")
        self.assertEqual(silent, [])

    def test_the_update_case_is_refused_once_and_then_works(self):
        """The first try must be refused, and the second must work."""
        _, silent = self.check("update")
        self.assertEqual(silent, [])

    def test_the_rollback_case_fails_only_on_the_new_version(self):
        """The check of the login screen fails there on purpose, on the new version only."""
        _, silent = self.check("rollback")
        self.assertEqual(silent, [])


class TestSignIn(WithGuest):
    """What the first sign-in types, sees and refuses."""

    def test_what_is_typed_and_photographed(self):
        """The public password opens nothing. The person's own one does, also after a change."""
        guest = self.run_case("signin")
        typed = "".join("\n" if keys == ["ret"] else keys[-1] for keys in guest.keys if keys[-1] not in ("tab", "esc", "meta_l"))
        self.assertEqual(typed.split(), ["wronghorse", *["beonux"] * 4, "abcdefg", "correcthorse", "correcthouse", "correcthorse",
                                         "correcthorse", "backspace", "dteaspcspcspcyz", "ixszsaciwpwendwendwendwwendwwrong", "beonux",
                                         "wopwtsqcorrecthorse", "batterystaple",
                                         "wrongpassword", "batterystaple", "spcterminal"])
        shots = list(dict.fromkeys(guest.shots))
        self.assertEqual(shots[:7], ["greeter", "wrong", "same-again", "greeter-again", "new-password", "too-short", "slip"])
        self.assertLessEqual({"empty", "first-pill", "window", "settings", "settings-attributions", "notepad", "overview", "pill", "desktop", "shortcut-sign", "settings-light", "signed-out", "locked", "unlocked",
                              "wallpaper-balloon", "wallpaper-gold", "wallpaper-jetty", "wallpaper-beonux", "preview-heic", "preview-print", "text-file", "desktop-stopped"}, set(shots))
        self.assertEqual((guest.results / "window-size").read_text(encoding="utf-8"), "1165 720\n")
        self.assertEqual((guest.results / "settings-pages").read_text(encoding="utf-8"), "wifi\nsound\n")
        self.assertIn("Memory with an idle desktop", self.said.getvalue())
        self.assertIn("   100.0 MB  quickshell\n    50.0 MB  kernel:Slab\n     3.0 MB  python3 ×2: 2.0, 1.0\n", self.said.getvalue())
        self.assertEqual(len((guest.results / "memory").read_text(encoding="utf-8").splitlines()), 4)
        times = (guest.results / "times").read_text(encoding="utf-8").splitlines()
        self.assertRegex(times[0], "^Virtual computer, 4 processors, 4 GB, (KVM|emulated), on ")
        self.assertEqual([line.split("  ")[-1] for line in times[1:]], [
            *["from the password to the desktop"] * 2, "from Return in the launcher to the window of an app"])

    def test_services_that_nobody_uses_do_not_run(self):
        """Homes that can be carried away come after 0.0.1."""
        guest = mock.Mock(results=Path(tempfile.mkdtemp()))
        self.addCleanup(shutil.rmtree, guest.results)
        guest.run.side_effect = ["free", "9000 /usr/lib/systemd/systemd-homed\n50 /usr/bin/sh", "== kernel"]
        with self.assertRaisesRegex(Failure, "Nobody uses these programs, and they run: systemd-homed"):
            vm_memory.report(guest)
        self.assertIn("systemd-homed", (guest.results / "memory").read_text(encoding="utf-8"), "the list is kept")
        self.assertEqual((guest.results / "memory-inside").read_text(encoding="utf-8"), "== kernel\n")

    def test_it_needs_a_graphics_card(self):
        """Without one the desktop would never be drawn."""
        with mock.patch.object(test_vm, "RENDER", None):
            self.fails("signin", "This needs a render node", {})

    def test_each_wrong_answer_has_its_reason(self):
        """The system works, but says something it should not."""
        for words, broken in (
            ("The desktop opened after: wrong", {"pgrep -u beonux": (0, "42")}),
            ("Something listens on the network:\ntcp 0.0.0.0:22", {"ss -Htulnp": "tcp 0.0.0.0:22"}),
            ("The image lacks parts that computers need:\nsound: firmware cirrus/", {"modinfo": "sound: firmware cirrus/"}),
            ("Looking for updates needs a password: Access denied", {"CheckNew": "Access denied"}),
            (r"Files would show partitions of the system: \['/dev/vda3='\]", {"UDISKS_IGNORE": "/dev/vda2=1\n/dev/vda3="}),
            (r"Files would show partitions of the system: \['/dev/vda2=1'\]", {"UDISKS_IGNORE": "/dev/vda2=1"}),
            ("import-pubring", {"-name 'import-pubring": (1, "")}),
            ("Another program than beonux-upgrade may install", {"Acquire": "sto"}),
            ("Return did not open the list of everybody", {"about Attributions": ""}),
            ("Nobody heard which names", {"cat /run/beonux-names-asked": ""}),
            ("The boot check ended with status 1:\ngreetd failed", {
                "systemctl start beonux-health": (1, ""), "systemctl --failed": "greetd failed"}),
            ("The launcher would find only 2 settings", {"catalogue": "[1, 2]"}),
            ("does not tell the values of its settings: ''", {"settings values": ""}),
            (r"The desktop shows '/old.png' and not balloon-dark.jpg", {"wallpaper get": "/old.png"}),
            ("does not know this, so a key does nothing:\nno action of ours", {"niri validate": "no action of ours"}),
            ("the letters in the notepad", {"grep -qx tea": (1, "")}),
            ("System Settings should be 900 wide", {"beonux-system-settings size": "900 556"}),
        ):
            self.fails("signin", words, broken)

    def test_a_window_too_many_is_seen(self):
        """Terminal with two windows, and System Settings with none or two."""
        two = '[{"id": 1, "layout": {}}, {"id": 2, "layout": {}}]'
        guest = self.guest("two", **{"niri msg --json windows": two})
        with self.assertRaisesRegex(Failure, "One window was opened, but the window manager has 2"):
            test_vm.show_a_window(guest)
        self.fails("signin", "System Settings has 0 windows", {"settings openWith": ""})

    def test_an_alert_that_nobody_asked_for_is_seen(self):
        """A new system asks for nothing."""
        guest = self.guest()
        guest.alerts = [{"appName": "Shop", "summary": "Buy now"}]
        with self.assertRaisesRegex(Failure, "interrupts the person: .*Shop: Buy now"):
            vm_settings.expect_calm(guest)

    def test_a_clock_that_goes_on_is_no_change(self):
        """A minute passes between two pictures, or a cursor blinks. Nothing else happens, whatever is pressed."""
        for check, words in ((vm_settings.expect_desktop, "did not show the desktop"), (vm_settings.expect_pill, "nothing was offered")):
            guest = self.guest(check.__name__)

            def tick(name, guest=guest):
                """The clock in the bar is another one each time, and so is one point below it."""
                guest.look += 1
                points = (b"\7" * 140 * 3 + bytes([guest.look]) * 20 * 3) * 7 + b"\7" * 160 * 3 * 112 + b"\7" * 159 * 3 + bytes([guest.look]) * 3
                (guest.results / f"{name}.png").write_bytes(sys.modules["vm_screen"].png(160, 120, points))

            with (mock.patch.multiple(guest, screenshot=tick, picture=tick), self.subTest(words=words),
                  self.assertRaisesRegex(Failure, words)):
                check(guest)

    def test_windows_that_stay_aside_are_seen(self):
        """Escape has to bring them back, and not only change something."""
        guest = self.guest("stay")
        press = guest.press
        with (mock.patch.object(guest, "press", lambda *keys: None if keys == ("esc",) else press(*keys)),
              self.assertRaisesRegex(Failure, "Escape did not bring the windows back")):
            vm_settings.expect_desktop(guest)

    def test_a_tile_that_space_does_not_use_is_seen(self):
        """The answer of the desktop was kept in a file, and nobody compared it."""
        guest = self.guest("tile")
        vm_controls.expect_controls(guest)
        self.assertEqual((guest.results / "controls-keys").read_text(encoding="utf-8"), "After 3 times Tab and one Space: dark false became light false\n")
        for name, said in (("still", "dark\nfalse"), ("silent", "")):
            with self.subTest(name=name), self.assertRaisesRegex(Failure, "Space changed nothing in the control centre"):
                vm_controls.expect_controls(self.guest(name, **{"theme getMode": said}))

    def test_a_person_who_was_not_removed_is_seen(self):
        """Asked for two people at once, getent also ends with an error when only one of them is missing."""
        guest = self.guest()
        vm_settings.expect_people(guest)
        command = next(command for command in guest.asked if "! test -e /home/dora" in command)
        for left in ("", "dora", "nadia", "dora nadia"):
            getent = f'getent() {{ shift; for name; do [[ " {left} " == *" $name "* ]] || return 2; done; }}; '
            with self.subTest(left=left):
                self.assertEqual(RUN(["bash", "-c", getent + command], check=False).returncode == 0, not left)

    def test_files_are_found_only_after_leave(self):
        """Files read before that, and a search that finds nothing after it, both fail."""
        guest = self.guest("files")
        vm_settings.expect_files(guest)
        self.assertEqual((guest.files, list(dict.fromkeys(guest.shots))), (False, ["files-closed", "files-open"]))
        for name, words, files in (("early", "before a person allows it", '{"files_allowed": true}'),
                                   ("none", "not found after it was allowed", '{"files_allowed": false, "results": []}')):
            with self.assertRaisesRegex(Failure, words):
                vm_settings.expect_files(self.guest(f"files-{name}", **{"beonux-search": files}))

    def test_the_launcher_must_know_the_assistant(self):
        """The image once had it in a folder where the shell did not look, and switched off."""
        for told in ("No plugins available", "beonuxAI [disabled]"):
            with self.subTest(told=told), self.assertRaisesRegex(Failure, "cannot ask the assistant"):
                vm_settings.expect_help(self.guest(told[:4], **{"plugins list": told}))

    def test_the_assistant_must_know_beonux(self):
        """A model that answers, and a sheet that names another key, both fail."""
        for source, answer in (("local-llm", "Super+Space"), ("help", "Tap the app drawer.")):
            told = json.dumps({"source": source, "answer": answer})
            with self.subTest(source=source), self.assertRaisesRegex(Failure, "How do I open an app"):
                vm_settings.expect_help(self.guest(f"help-{source}", **{"beonux-assist ask": told}))

    def test_the_overview_must_open_change_nothing_and_close(self):
        """And what can be done with a window is offered only while Super is held."""
        shown, changed = "Super and Tab did not show all windows, or changed them", iter(range(9))
        for words, broken in (
            (shown, {"overview-state": '{"is_open": false}'}),
            (shown, {"niri msg --json windows": lambda _: f'[{{"layout": {{"at": {next(changed)}}}}}]'}),
            ("Escape did not leave the overview", {"overview-state": '{"is_open": true}'}),
            ("does not soften", {"dms blur check": "unsupported"}),
        ):
            with self.subTest(words=words), self.assertRaisesRegex(Failure, words):
                vm_settings.expect_overview(self.guest(f"overview-{len(list(self.folder.iterdir()))}", **broken))
        # Where a window stands is not said while all are shown, and is no change.
        places = iter(["[8, 42]", "null"])
        window = '[{"layout": {"tile_size": [610, 700], "tile_pos_in_workspace_view": %s}}]'
        guest = self.guest("place", **{"niri msg --json windows": lambda _: window % next(places)})
        self.assertEqual(vm_settings.shapes(guest), vm_settings.shapes(guest))
        guest = self.guest("pill")
        with (mock.patch.object(guest, "press"), self.assertRaisesRegex(Failure, "nothing was offered for the window")):
            vm_settings.expect_pill(guest)

    def test_the_desktop_must_show_and_so_must_the_shortcut(self):
        """No key at all, and a window manager that tells nobody of the key, both fail."""
        guest = self.guest("desktop")
        with mock.patch.object(guest, "press"), self.assertRaisesRegex(Failure, "did not show the desktop"):
            vm_settings.expect_desktop(guest)
        with mock.patch.object(guest, "press", lambda *keys: setattr(guest, "aside", "esc" not in keys)):
            with self.assertRaisesRegex(Failure, "was not shown"):
                vm_settings.expect_desktop(guest)


class TestUpdates(WithGuest):
    """An update, one from a stranger, one that is broken, and a changed disk."""

    def test_the_site_offers_what_an_update_needs(self):
        """The parts and the boot file with their sums, but not the whole disk. A key is dated yesterday."""
        release = self.release()
        names = {"beonux_0.0.2.efi", "beonux_0.0.2.usr.0a1b.raw.zst", "beonux_0.0.2.usr-verity.0a1b.raw.zst"}
        self.assertEqual(release.version, "0.0.2")
        link = http.client.HTTPConnection("127.0.0.1", release.server.server_port)
        self.addCleanup(link.close)
        with contextlib.redirect_stderr(io.StringIO()):
            link.request("GET", "/SHA256SUMS")
            sums = dict(reversed(line.split()) for line in link.getresponse().read().decode().splitlines())
        self.assertEqual(sums, {name: hashlib.sha256(name.encode()).hexdigest() for name in names})
        self.assertEqual(release.sign("somebody"), b"somebody")
        self.assertEqual((release.work / "somebody").stat().st_mode & 0o777, 0o700)
        self.assertEqual(len(self.gpg), 3)
        for command in self.gpg:
            self.assertEqual(command[command.index("--faked-system-time") + 1], f"{int(self.clock.now) - 86400}!")

    def test_the_new_version_starts_and_stays_until_a_person_goes_back(self):
        """The one from a stranger is refused first."""
        guest = self.run_case("update")
        self.assertEqual((guest.version, guest.starts, guest.key), ("0.0.1", 7, b"trusted-at-last"))
        for signer in ("a stranger", "a stranger the second time", "a stranger with an odd version"):
            self.assertIn(f"Refused an update signed by {signer}\n", self.said.getvalue())
        times = (guest.results / "times").read_text(encoding="utf-8")
        for what in ("an update", "a plain restart", "going back", "a choice in the start menu", "keeping the version chosen by hand",
                     "the way back of the recovery"):
            self.assertRegex(times, rf" s  {what}, until the sign-in screen\n")

    def test_an_update_that_goes_wrong_is_seen(self):
        """Each step has its own reason."""
        for words, broken in (
            ("An update signed by a stranger was not refused", {"beonux-update --try-once": "installed"}),
            ("The second place for a system is not empty", {"PARTTYPE,PARTLABEL": "usr_0.0.1\nusr_0.0.2"}),
            ("signed by a stranger the second time was not refused", {"-out second-trusted": ""}),
            ("refused, but not for its signature:\nno room", {"beonux-update --try-once": (1, "no room")}),
            ("refused, but not for its signature", {"beonux-update --try-once": (1, "No public key, made in the future")}),
            # Run 52569755336 took these words for a refusal, though no signature had arrived.
            ("refused, but not for its signature:\nNo public key. The second signature of this update is not right.", {
                "beonux-update --try-once": (1, "No public key. The second signature of this update is not right.")}),
            ("Expected 0.0.2 to start, found 0.0.1", {"echo $IMAGE_VERSION": "0.0.1"}),
            ("the update is still on trial", {"ls /efi/EFI/Linux": "beonux_0.0.2+2-1.efi"}),
        ):
            self.fails("update", words, broken)

    def test_an_update_that_does_not_stay_is_seen(self):
        """It started once, and the old system is back after it was kept."""
        old, new = "0.0.1", "0.0.2"
        for words, seen in (
            ("The update did not stay after it was kept", [old]),
            ("The version before did not come back", [new, new]),
            ("chosen for one start did not start", [new, old, old]),
            ("started by hand could not be kept", [new, old, new, old]),
            ("The recovery said that it went back, and did not", [new, old, new, new, new]),
        ):
            found = iter([old, new, new, *seen])
            self.fails("update", words, {"echo $IMAGE_VERSION": lambda _, found=found: next(found)})

    def test_a_broken_update_is_given_up(self):
        """Three tries, then the old system with its files."""
        guest = self.run_case("rollback")
        self.assertEqual((guest.version, guest.starts), ("0.0.1", 5))
        self.assertEqual(self.said.getvalue().count("the broken update was not approved"), 3)
        for words, version in (("Attempt 1 of 3 started 0.0.1", "0.0.1"), ("Expected 0.0.1 to return, found 0.0.2", None)):
            found = iter(["0.0.1"])
            self.fails("rollback", words, {"echo $IMAGE_VERSION": lambda _, found=found, v=version: next(found, v or "0.0.2")})
        self.fails("rollback", "The broken update was approved", {"ls /efi/EFI/Linux": "beonux_0.0.2.efi"})

    def test_a_broken_version_is_tried_once(self):
        """Then the old one is back, and stays."""
        guest = self.run_case("trial")
        self.assertEqual((guest.version, guest.starts), ("0.0.1", 4))
        for words, versions in (("Expected 0.0.2 to start, found 0.0.1", ("0.0.1", "0.0.1")),
                                ("Expected 0.0.1 to start, found 0.0.2", ("0.0.1", "0.0.2", "0.0.2"))):
            found = iter(versions)
            self.fails("trial", words, {"echo $IMAGE_VERSION": lambda _, found=found: next(found)})

    def test_a_changed_block_is_refused(self):
        """The whole sector is changed on the disk, and the kernel must refuse it, at the start or when it is read."""
        guest = self.run_case("tamper")
        self.without_disk.assert_called_once_with(guest)
        self.assertIn("The changed block was refused: Input/output error", self.said.getvalue())
        self.assertEqual(guest.shell.sent, [b"systemctl poweroff\n"])
        with guest.disk.open("rb") as disk:
            disk.seek(SECTOR)
            self.assertEqual(disk.read(len(GOOD)), bytes(byte ^ 0xFF for byte in GOOD[:512]) + GOOD[512:])
        self.fails("tamper", "A changed block was read as if nothing had happened", {"dd if=/dev/mapper/usr": ""})

    def test_a_changed_system_may_also_not_start(self):
        """That is as good a refusal, if the kernel named the changed block."""
        self.stop_at_second_start(self.guest(), "device-mapper: verity: 254:2: data block 20000 is corrupted")
        self.assertIn("The changed block was refused: the system did not start: no root shell", self.said.getvalue())

    def test_another_fault_at_the_start_is_no_refusal(self):
        """A full disk, a QEMU that ends or another bad block once passed as well."""
        for name, line in (("silent", None), ("full", "No space left on device"), ("other", "verity: 254:2: data block 200001 is corrupted")):
            with self.subTest(line=line), self.assertRaisesRegex(Failure, "refused no changed block, .*did not start: no root shell"):
                self.stop_at_second_start(self.guest(name), line)

    def stop_at_second_start(self, guest, line):
        """Run the case on a computer that starts once. The second time it may say a line, and gives no shell."""
        guest.write_disk()
        start = guest.start

        def only_once():
            """The first start works."""
            start()
            if guest.starts == 2:
                if line:
                    guest.write_journal(line)
                raise Failure("no root shell")

        with mock.patch.object(guest, "start", only_once):
            test_vm.case_tamper(guest, None)


class TestProgram(WithGuest):
    """The program around the cases."""

    def run_main(self, *args, case=None):
        """Run it with one computer of ours. Returns how it ended and what it printed."""
        made = []

        def computer(image, work, results):
            """Remember the computer, to look at it later."""
            made.append(Guest(image, work, results))
            return made[-1]

        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        ended = None
        with (mock.patch.object(test_vm, "Machine", computer), mock.patch.dict(test_vm.CASES, {"signin": case} if case else {}),
              mock.patch.object(sys, "argv", ["x", *map(str, args)]), contextlib.redirect_stdout(out),
              mock.patch.dict("os.environ", {"TMPDIR": str(self.folder)})):
            try:
                test_vm.main()
            except SystemExit as end:
                ended = end.code
        out.flush()
        self.computer = made[0]
        return ended, out.buffer.getvalue().decode()

    def test_a_case_that_passes_says_how_long_it_took(self):
        """The computer is off afterwards, and its results are kept."""
        self.release("next")

        def case(machine, release):
            """Two starts in twelve seconds."""
            machine.start()
            machine.start()
            self.clock.sleep(12)
            self.addCleanup(release.server.server_close)
            self.addCleanup(release.server.shutdown)
            self.assertEqual(release.version, "0.0.2")

        ended = self.run_main("signin", "disk.raw", self.folder / "a/results", "--next", self.folder / "next-build", case=case)
        self.assertEqual(ended, (None, "PASS signin in 12s, 2 start(s)\n"))
        self.assertIsNone(self.computer.process)
        self.assertEqual((self.computer.image, self.computer.results),
                         (Path("disk.raw").resolve(), (self.folder / "a/results").resolve()))

    def test_a_case_that_fails_keeps_what_the_system_says(self):
        """A picture and the journal, or why there is none."""
        results = self.folder / "results"
        for answer, kept in (((0, "greetd died"), "greetd died"), (Failure("silence"), "No answer: silence\n")):
            def case(machine, _release, answer=answer):
                """Fail while the computer is on."""
                machine.start()
                machine.try_run = mock.Mock(side_effect=[answer])
                raise Failure("no desktop")

            self.assertEqual(self.run_main("signin", "disk.raw", results, case=case), ("FAIL signin: no desktop", ""))
            self.assertEqual((results / "journal.log").read_text(encoding="utf-8"), kept)
            self.assertEqual(self.computer.shots, ["failure"])
            self.assertIsNone(self.computer.process)

    def test_a_screen_that_cannot_be_read_hides_no_failure(self):
        """The journal is kept, and the program ends with the failure of the case."""
        results = self.folder / "results"
        for error in (RuntimeError("VNC socket closed"), OSError("timed out"), Failure("QEMU closed its monitor")):
            def case(machine, _release, error=error):
                """Fail with a screen that gives no picture."""
                machine.start()
                machine.try_run = mock.Mock(return_value=(0, "greetd died"))
                machine.screenshot = mock.Mock(side_effect=error)
                raise Failure("no desktop")

            with self.subTest(error=error):
                self.assertEqual(self.run_main("signin", "disk.raw", results, case=case),
                                 ("FAIL signin: no desktop", f"No picture of the failure: {error}\n"))
                self.assertEqual((results / "journal.log").read_text(encoding="utf-8"), "greetd died")
                (results / "journal.log").unlink()

    def test_a_computer_that_is_off_is_not_asked(self):
        """There is no screen and no journal then."""
        ended, _ = self.run_main("signin", "disk.raw", self.folder / "results", case=mock.Mock(side_effect=Failure("off")))
        self.assertEqual((ended, self.computer.shots), ("FAIL signin: off", []))

    def test_an_update_needs_a_newer_build(self):
        """The program says so before it starts anything."""
        done = RUN([sys.executable, SCRIPTS / "test-vm.py", "rollback", "disk.raw", self.folder / "results"],
                   capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 2)
        self.assertIn("rollback needs --next", done.stderr)
        self.assertFalse((self.folder / "results").exists())


if __name__ == "__main__":
    unittest.main()
