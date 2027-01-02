"""vm_machine.py: one computer that is started, asked, typed at and switched off, with a stand-in for QEMU."""

import base64
import re
import subprocess
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

from stand_in_vm import Clock, Monitor, Qemu, Screen, load

vm_machine = load("vm_machine")
Failure = vm_machine.Failure
BLANK, FIRST, SECOND = b"blank", b"a" * 50_000, b"b" * 50_000
START = subprocess.Popen


class TestHost(unittest.TestCase):
    """What this computer offers to the virtual one."""

    def host(self, processor, allowed):
        """The module as it is on such a host, with two render nodes of which some may be used."""
        nodes = [Path("/dev/dri/renderD129"), Path("/dev/dri/renderD128")]
        with (mock.patch("platform.machine", return_value=processor), mock.patch.object(Path, "glob", return_value=nodes),
              mock.patch("os.access", side_effect=lambda path, _: str(path) in allowed)):
            return load("vm_machine")

    def test_a_host_with_kvm_and_graphics_is_used(self):
        """Then nothing takes longer than on a real computer."""
        found = self.host("x86_64", {"/dev/kvm", "/dev/dri/renderD129"})
        self.assertEqual((found.KVM, found.PATIENCE, str(found.RENDER)), (True, 1, "/dev/dri/renderD129"))

    def test_without_them_it_waits_longer(self):
        """Another processor cannot use KVM."""
        for processor, allowed in (("arm64", {"/dev/kvm"}), ("x86_64", set())):
            found = self.host(processor, allowed)
            self.assertEqual((found.KVM, found.PATIENCE, found.RENDER), (False, 8, None))

    def test_the_firmware_and_its_variables_belong_together(self):
        """Half a pair is none."""
        both = {"/usr/share/edk2/x64/OVMF_CODE.4m.fd", "/usr/share/edk2/x64/OVMF_VARS.4m.fd"}
        for there, found in (({"/usr/share/OVMF/OVMF_CODE_4M.fd"}, None), (both | {"/usr/share/OVMF/OVMF_CODE_4M.fd"}, both)):
            with mock.patch.object(Path, "is_file", lambda path, there=there: str(path) in there):
                if found:
                    self.assertEqual(set(map(str, vm_machine.firmware())), found)
                else:
                    self.assertRaisesRegex(FileNotFoundError, "Install OVMF", vm_machine.firmware)

    def test_a_credential_can_be_read_back(self):
        """The guest gets the text byte for byte."""
        flag, value = vm_machine.credential("a.name", "two\nlines")
        self.assertEqual(flag, "-smbios")
        head, _, text = value.partition("a.name=")
        self.assertEqual((head, base64.b64decode(text)), ("type=11,value=io.systemd.credential.binary:", b"two\nlines"))


class TestSilence(unittest.TestCase):
    """What is not said counts only when something was said."""

    def test_a_command_that_fails_or_says_nothing_proves_no_absence(self):
        """The shell itself decides. A pattern may have quotes."""
        for command, holds in (("echo all is well", True), ("printf 'one\\ntwo \"title\":\"Welcome\"\\n'", False),
                               ("no-such-command-here", False), ("true", False), ("echo well; false", False)):
            with self.subTest(command=command):
                asked = vm_machine.silent_on(command, '"title":"Welcome"|dora')
                self.assertEqual(subprocess.run(["bash", "-c", asked], capture_output=True, check=False).returncode == 0, holds)

    def test_no_check_negates_a_whole_pipe(self):
        """`! a | grep b` also holds when `a` fails, so nobody may write it again."""
        for path in sorted(vm_machine.Path(vm_machine.__file__).parent.glob("*vm*.py")):
            with self.subTest(path=path.name):
                found = re.findall(r"""["'& ]! [^&;|`\n]*[|][^|\n]*grep.*""", path.read_text(encoding="utf-8"))
                self.assertEqual(found, [])


class WithMachine(unittest.TestCase):
    """A computer with a small disk. Its root shell does what `guest` says."""

    render = None

    def setUp(self):
        """Put the stand-ins in the place of QEMU, its firmware and the clock."""
        # The script leaves the end of its control socket to Python, which would say so here each time.
        self.enterContext(warnings.catch_warnings())
        warnings.simplefilter("ignore", ResourceWarning)
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.results = self.folder / "results"
        self.results.mkdir()
        for name in ("code", "vars", "image"):
            (self.folder / name).write_bytes(name.encode())
        self.asked, self.answers, self.screens, self.computers = [], {}, [BLANK], []
        self.clock = Clock()
        self.enterContext(mock.patch.multiple(vm_machine, time=self.clock, PATIENCE=0.1, KVM=True, RENDER=self.render,
                                              firmware=lambda: (self.folder / "code", self.folder / "vars")))
        self.enterContext(mock.patch.object(subprocess, "Popen", self.popen))
        self.machine = vm_machine.Machine(self.folder / "image", self.folder, self.results)
        self.addCleanup(self.machine.close)

    def popen(self, command, **given):
        """QEMU is the stand-in. Every other program is itself, without the options that only GNU has to save space."""
        if command[0] != "qemu-system-x86_64":
            return START([word for word in command if not word.startswith(("--sparse=", "--reflink="))], **given)
        self.computers.append(Qemu(command, self.guest, self.screen))
        return self.computers[-1]

    def guest(self, command):
        """The next answer that a test gave for this command, or that it worked. None is silence, EOFError the end."""
        self.asked.append(command)
        given = self.answers.get(command)
        return given.pop(0) if given else (0, "")

    def screen(self):
        """The next picture; the last one stays."""
        return self.screens.pop(0) if len(self.screens) > 1 else self.screens[0]


class TestMachine(WithMachine):
    """Without a graphics card on the host."""

    def test_the_image_is_copied_with_room_to_grow(self):
        """The disk image itself and the firmware's variables are never written."""
        self.assertEqual((self.folder / "image").read_bytes(), b"image")
        self.assertEqual((self.folder / "disk.raw").stat().st_size, 5 + 4 * 1024**3)
        self.assertEqual((self.folder / "vars.fd").read_bytes(), b"vars")

    def test_a_resumed_port_gets_a_new_host_connection(self):
        """Reopening the same QEMU port lets the restarted guest shell see the host again."""
        previous = self.machine.shell = mock.Mock()
        self.machine.starts = 3
        with mock.patch.object(vm_machine, "connect") as connect:
            self.machine.reconnect_shell()
        previous.close.assert_called_once_with()
        connect.assert_called_once_with(self.folder / "shell-3", self.machine.process)
        self.assertIs(self.machine.shell, connect.return_value)

    def test_it_starts_when_its_shell_answers(self):
        """Questions that came too early are lost, and are asked again."""
        self.answers["true"] = [None, None]
        self.machine.start()
        self.assertGreaterEqual(self.asked.count("true"), 4)
        command = " ".join(self.computers[0].command)
        for part in ("-accel kvm -cpu host", f"file={self.folder}/disk.raw", "-display none", "-no-reboot",
                     f"-serial file:{self.results}/serial-1.log", "beonux-test-shell.service="):
            self.assertIn(part, command)
        self.assertNotIn("-vnc", command)

    def test_a_computer_that_does_not_start_is_told(self):
        """It went off, or it is on and never answers."""
        self.answers["true"] = [None] * 99
        with mock.patch.object(Qemu, "poll", return_value=1), self.assertRaisesRegex(Failure, "The system did not start"):
            self.machine.start()
        self.machine.close()
        with (mock.patch.object(self.clock, "monotonic", side_effect=(0, 0, 0, 17, 18.1)),
              self.assertRaisesRegex(Failure, "The system did not start")):
            self.machine.start()
        self.assertEqual(self.asked, ["true"] * 3)

    def test_a_command_gives_its_output(self):
        """Quotes, lines and bytes that are no text come through."""
        self.answers = {"echo 'a b'": [(0, "a b")], "false": [(3, "why\nnot")]}
        self.machine.start()
        self.assertEqual(self.machine.run("echo 'a b'"), "a b")
        self.assertEqual(self.machine.try_run("false"), (3, "why\nnot"))
        self.answers["false"] = [(3, "why\nnot")]
        with self.assertRaisesRegex(Failure, "Exit status 3 from: false\nwhy\nnot"):
            self.machine.run("false")

    def test_a_computer_that_was_never_reached_is_told_and_no_crash(self):
        """The report of a failure asks for the journal, and must not hide the failure itself."""
        with self.assertRaisesRegex(Failure, "never reached"):
            self.machine.try_run("true")

    def test_silence_and_an_end_are_not_the_same(self):
        """A slow system may still answer. One that ended will not."""
        self.machine.start()
        self.answers["slow"] = [None]
        with self.assertRaisesRegex(vm_machine.Silence, "No answer in 0.1 seconds to: slow"):
            self.machine.run("slow", 1)
        self.answers["halt"] = [EOFError]
        with self.assertRaisesRegex(Failure, "The system stopped during: halt") as end:
            self.machine.run("halt")
        self.assertNotIsInstance(end.exception, vm_machine.Silence)

    def test_a_question_to_a_system_that_is_gone_is_a_failure(self):
        """The line is cut before the question arrives, or while the answer is awaited."""
        self.machine.start()
        self.addCleanup(self.machine.shell.close)
        for error in (BrokenPipeError, ConnectionResetError):
            self.machine.shell = mock.Mock(**{"sendall.side_effect": error})
            with self.subTest(error=error), self.assertRaisesRegex(Failure, "The system stopped during: true"):
                self.machine.run("true")

    def test_waiting_ends_when_the_command_works(self):
        """It asks every second, and gives up when the time is over."""
        self.machine.start()
        self.answers["test -e x"] = [(1, "")] * 2
        self.machine.wait_for("x", "test -e x")
        self.assertEqual(self.clock.slept, [1, 1])
        self.answers["test -e x"] = [(1, "")] * 99
        with self.assertRaisesRegex(Failure, "Waited 6.0 seconds in vain for x"):
            self.machine.wait_for("x", "test -e x")
        self.assertEqual(self.clock.slept, [1] * 8)

    def test_a_restart_keeps_the_disk(self):
        """It goes off by itself, and starts with new sockets and a new log."""
        self.machine.start()
        self.machine.restart()
        self.assertEqual((self.machine.starts, len(self.computers)), (2, 2))
        self.assertEqual(self.computers[0].code, 0)
        self.assertIn(f"file={self.folder}/disk.raw", " ".join(self.computers[1].command))
        self.assertIn("serial-2.log", " ".join(self.computers[1].command))
        self.machine.close()
        self.assertEqual((self.computers[1].code, self.machine.process), (-9, None))

    def test_a_second_disk_no_serial_line_and_an_answer(self):
        """The question at the start is answered before the shell is asked, and the computer goes off when told."""
        self.machine.disks, self.machine.serial = [self.folder / "more.raw"], False
        self.machine.start(answer=lambda: self.machine.type("a-b"))
        command = " ".join(self.computers[0].command)
        self.assertRegex(command, "id=disk0,format=raw,file=[^ ]*/disk.raw -device virtio-blk-pci,drive=disk0,logical_block_size=512,.* -drive if=none,id=disk1,format=raw,file=[^ ]*/more.raw -device virtio-blk-pci,drive=disk1,logical_block_size=512,")
        self.assertIn("-serial none", command)
        self.assertIn(f"-chardev file,id=journal,path={self.results}/journal-1.log -device virtserialport,chardev=journal,name=beonux.test.journal", command)
        self.assertIn("beonux-test-journal.service=", command)
        self.assertEqual(self.computers[0].monitor.keys(), [["a"], ["minus"], ["b"], ["ret"]])
        self.machine.power_off()
        self.assertEqual((self.computers[0].code, self.machine.process), (0, None))

    def test_a_usb_key_can_be_the_first_disk(self):
        """The other disks stay where they are."""
        self.machine.disks, self.machine.usb = [self.folder / "more.raw"], True
        self.machine.sector = 4096
        self.machine.start()
        command = " ".join(self.computers[0].command)
        self.assertRegex(command, "if=none,id=key,format=raw,file=[^ ]*/disk.raw -device qemu-xhci -device usb-storage,.*bootindex=0 ")
        self.assertIn("-device virtio-blk-pci,drive=disk0,logical_block_size=4096,physical_block_size=4096", command)
        self.assertEqual(re.findall("id=disk[0-9],format=raw,file=[^ ]*/([a-z.]+)", command), ["more.raw"])
        self.machine.close()

    def test_a_disc_takes_the_place_of_the_first_disk(self):
        """It is the image as it was built, and nobody can write to it."""
        self.machine.disks, self.machine.disc = [self.folder / "more.raw"], True
        self.machine.start()
        command = " ".join(self.computers[0].command)
        self.assertRegex(command, "media=cdrom,readonly=on,format=raw,file=[^ ]*/image -device ide-cd,drive=disc,bootindex=0 ")
        self.assertEqual(re.findall("id=disk[0-9],format=raw,file=[^ ]*/([a-z.]+)", command), ["more.raw"])
        self.machine.close()

    def test_a_computer_without_a_network_has_no_card(self):
        """QEMU gives one by itself when nobody says no."""
        for network, card in ((True, "-nic user,model=virtio-net-pci "), (False, "-nic none ")):
            self.machine.network = network
            self.machine.start()
            self.assertIn(card, " ".join(self.computers[-1].command))
            self.machine.close()

    def test_keys_and_clicks_reach_the_computer(self):
        """Capitals need Shift, and a click is given in thousandths of the screen."""
        self.machine.start()
        self.machine.type("Ab 1")
        self.machine.press("meta_l", "tab", hold=2)
        self.machine.click(500, 1000)
        monitor = self.computers[0].monitor
        self.assertEqual(monitor.keys(), [["shift", "a"], ["b"], ["spc"], ["1"], ["ret"], ["meta_l", "tab"]])
        self.assertEqual([given["hold-time"] for name, given in monitor.given if name == "send-key"], [100] * 5 + [2000])
        move, down, up = [given["events"] for name, given in monitor.given if name == "input-send-event"]
        self.assertEqual([event["data"] for event in move], [{"axis": "x", "value": 16383}, {"axis": "y", "value": 32767}])
        self.assertEqual([event["data"]["down"] for event in down + up], [True, False])

    def test_a_picture_must_show_something_and_hold_still(self):
        """A blank screen that holds still is not enough, nor one that still moves."""
        self.machine.start()
        self.enterContext(mock.patch.object(vm_machine, "PATIENCE", 1))
        self.screens = [BLANK, BLANK, FIRST, SECOND, SECOND]
        self.machine.picture("desktop")
        self.assertEqual((self.results / "desktop.png").read_bytes(), SECOND)
        self.assertEqual(len(self.clock.slept), 4)
        self.screens = [BLANK]
        with self.assertRaisesRegex(Failure, "Nothing was drawn for: desktop"):
            self.machine.picture("desktop")

    def test_a_refusal_and_an_end_of_qemu_are_told(self):
        """With what it said, or where to look."""
        self.machine.start()
        monitor = self.computers[0].monitor
        with mock.patch.object(monitor, "answer", return_value="no such key"), self.assertRaisesRegex(
                Failure, "QEMU refused send-key: .*no such key"):
            self.machine.press("nokey")
        with mock.patch.object(monitor, "answer", side_effect=EOFError), self.assertRaisesRegex(Failure, "QEMU closed its monitor"):
            self.machine.press("a")


class TestMachineWithGraphics(WithMachine):
    """With a render node on the host. Accelerated pictures come over VNC."""

    render = Path("/dev/dri/renderD128")

    def test_pictures_come_over_vnc(self):
        """QEMU is not asked for one."""
        self.machine.start()
        command = " ".join(self.computers[0].command)
        for part in (f"egl-headless,rendernode={self.render}", "virtio-vga-gl", f"-vnc unix:{self.folder}/vnc"):
            self.assertIn(part, command)
        screen = Screen(self.folder / "vnc")
        self.addCleanup(screen.end)
        self.machine.screenshot("shot")
        self.assertTrue((self.results / "shot.png").read_bytes().startswith(b"\x89PNG"))
        self.assertNotIn("screendump", [name for name, _ in self.computers[0].monitor.given])
        self.assertNotIn("head=1", command)

    def test_a_second_screen_has_a_server_of_its_own(self):
        """That is what makes it connected, and where its pictures come from."""
        self.machine.screens = 2
        self.machine.start()
        command = " ".join(self.computers[0].command)
        for part in ("max_outputs=2", "vnc,display=gpu,head=0", f"-vnc unix:{self.folder}/vnc1,display=gpu,head=1"):
            self.assertIn(part, command)
        screen = Screen(self.folder / "vnc1")
        self.addCleanup(screen.end)
        self.machine.screenshot("beside", 1)
        self.assertTrue((self.results / "beside.png").exists())

    def test_a_screen_has_the_size_that_was_asked_for(self):
        """Without a wish the command line stays as it was."""
        plain = self.machine.graphics()
        self.machine.points = (3840, 2400)
        self.assertEqual(self.machine.graphics(), f"{plain},xres=3840,yres=2400")
        self.assertEqual(plain, "virtio-vga-gl,id=gpu,max_outputs=1")

    def test_the_standard_card_uses_its_own_framebuffer(self):
        """Use the same named VNC output when comparing sleep on standard VGA."""
        self.machine.standard_vga = True
        self.assertEqual(self.machine.graphics(), "VGA,id=gpu")

    def test_a_second_screen_is_plugged_in_by_a_viewer_with_a_size(self):
        """QEMU shows a screen as empty until somebody says how large it is."""
        screen = Screen(self.folder / "vnc1")
        self.addCleanup(screen.end)
        self.machine.plug_in(1)
        screen.end()
        self.assertEqual(screen.sizes, [(1280, 800, 1, 0, 0, 0, 1280, 800, 0)])


class TestConnect(unittest.TestCase):
    """QEMU makes its sockets a moment after its start."""

    def setUp(self):
        """A place for the socket."""
        self.path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "monitor"
        self.clock = self.enterContext(mock.patch.object(vm_machine, "time", Clock()))
        self.running = mock.Mock(poll=lambda: None)

    def test_it_tries_until_the_socket_is_there(self):
        """The third time, here."""
        def later(seconds):
            """The socket comes while it waits."""
            self.clock.slept.append(seconds)
            if len(self.clock.slept) == 2:
                self.addCleanup(Monitor(self.path, lambda *_: None).end)

        with mock.patch.object(self.clock, "sleep", later):
            vm_machine.connect(self.path, self.running).close()
        self.assertEqual(self.clock.slept, [0.1, 0.1])

    def test_a_busy_computer_gets_a_minute_to_start(self):
        """On 31 December two tests ended after ten seconds, and nobody could say why."""
        with self.assertRaisesRegex(Failure, "QEMU did not start, exit status None. See qemu.log."):
            vm_machine.connect(self.path, self.running)
        self.assertAlmostEqual(sum(self.clock.slept), 60, delta=0.2)

    def test_a_computer_that_ended_is_told_at_once(self):
        """With its exit status."""
        with self.assertRaisesRegex(Failure, "exit status 1"):
            vm_machine.connect(self.path, mock.Mock(poll=lambda: 1))
        self.assertEqual(self.clock.slept, [])


if __name__ == "__main__":
    unittest.main()
