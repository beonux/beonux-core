"""One virtual computer that runs a built image: start it, look at its screen, type, click and run commands."""
import base64
import hashlib
import json
import os
import platform
import re
import shlex
import shutil
import socket
import subprocess
import time
from pathlib import Path

from vm_screen import Viewer

PORT = "beonux.test"
KVM = platform.machine() == "x86_64" and os.access("/dev/kvm", os.R_OK | os.W_OK)
# Without KVM the guest is emulated, and everything in it takes far longer.
PATIENCE = 1 if KVM else 8
# niri only draws on accelerated graphics. QEMU offers them through a render node
# of this host; the kernel module vgem makes one where there is no graphics card.
RENDER = next((path for path in sorted(Path("/dev/dri").glob("renderD*"))
               if os.access(path, os.R_OK | os.W_OK)), None)

# The port reads as closed until QEMU has reported the host's side of it, which
# ends the shell. So start it again whenever it ends.
SHELL_UNIT = f"""[Unit]
ConditionPathExists=!/etc/initrd-release
DefaultDependencies=no
After=systemd-remount-fs.service systemd-tmpfiles-setup-dev.service
StartLimitIntervalSec=0
[Service]
Restart=always
RestartSec=200ms
ExecStart=/usr/bin/bash -c 'exec /usr/bin/bash <>/dev/virtio-ports/{PORT} >&0 2>&1'
"""
# The login screen and the desktop write why they did or did not load here.
INTERFACE_LOG = "/run/user/*/quickshell/by-id/*/*.log"
SHELL_WANTED = "[Unit]\nWants=beonux-test-shell.service beonux-test-names.service beonux-test-journal.service\n"
# Every name that is looked up, from the start of the computer on. What the resolver remembers is gone once the clock is set.
NAMES = "/run/beonux-names-asked"
NAMES_UNIT = f"""[Unit]
ConditionPathExists=!/etc/initrd-release
DefaultDependencies=no
After=systemd-resolved.service
StartLimitIntervalSec=0
[Service]
Restart=always
RestartSec=200ms
StandardError=null
ExecStart=/bin/sh -c 'exec resolvectl monitor --json=short >>{NAMES}'
"""
# Without a serial line nobody would know why a start stopped half way, so the journal is written down outside, from
# the start system on. It is sent again from its beginning whenever the port was not ready.
JOURNAL_UNIT = f"""[Unit]
DefaultDependencies=no
After=systemd-journald.socket
StartLimitIntervalSec=0
[Service]
Restart=always
RestartSec=500ms
StandardError=null
ExecStart=/bin/sh -c 'test -c /dev/virtio-ports/{PORT}.journal && exec journalctl -b -f -n all -o short-monotonic >/dev/virtio-ports/{PORT}.journal'
"""


class Failure(Exception):
    """The image did not do what it promises."""


class Silence(Failure):
    """The system did not answer in time."""


def silent_on(command, pattern):
    """A condition for the shell: this command works, says something, and no line of it has the pattern.

    `! command | grep pattern` holds as well when the command fails, or does not exist.
    """
    return f"said=$({command}) && test -n \"$said\" && ! grep -E -e {shlex.quote(pattern)} <<< \"$said\""


def firmware():
    """Find a paired OVMF firmware image and writable variables template."""
    for prefix, code, variables in (
        ("/usr/share/OVMF", "OVMF_CODE_4M.fd", "OVMF_VARS_4M.fd"),
        ("/usr/share/edk2/x64", "OVMF_CODE.4m.fd", "OVMF_VARS.4m.fd"),
    ):
        pair = (Path(prefix, code), Path(prefix, variables))
        if all(path.is_file() for path in pair):
            return pair
    raise FileNotFoundError("Install OVMF with the x86-64 4 MB firmware and variables")


def credential(name, text):
    """Pass one systemd credential to the guest through its firmware tables."""
    value = base64.b64encode(text.encode()).decode()
    return ["-smbios", f"type=11,value=io.systemd.credential.binary:{name}={value}"]


def connect(path, process):
    """Connect to a socket that QEMU is about to create. A busy computer may take a while; a QEMU that ended will not come."""
    end = time.monotonic() + 60
    while True:
        try:
            link = socket.socket(socket.AF_UNIX)
            link.connect(str(path))
            return link
        except OSError:
            link.close()
        if process.poll() is not None or time.monotonic() > end:
            raise Failure(f"QEMU did not start, exit status {process.poll()}. See qemu.log.")
        time.sleep(0.1)


def journal_to(path):
    """Write the journal of the guest into this file, while it runs."""
    return ["-chardev", f"file,id=journal,path={path}", "-device", f"virtserialport,chardev=journal,name={PORT}.journal",
            *credential("systemd.extra-unit.beonux-test-journal.service", JOURNAL_UNIT)]


class Machine:
    """One computer. Its disk and firmware variables last from one start to the next."""

    def __init__(self, image, work, results):
        self.image, self.work, self.results = image, work, results
        self.starts = 0
        self.process = self.shell = self.monitor = None
        self.disk = work / "disk.raw"
        self.disks, self.serial = [], True  # more disks, and whether there is a serial line
        self.sector = 512  # how many bytes the other disks read at once: 4096 in a Mac and in some PCs
        self.usb = False  # whether the first disk is a USB stick, which a person then chooses in the start menu
        self.disc = False  # whether the computer starts the image from a disc drive, and has no first disk
        self.network = True  # whether there is a network card
        self.standard_vga = False  # compare sleep on a Bochs framebuffer with the usual accelerated card
        self.screens = 1
        self.points = None  # the points of the first screen across and down, or what QEMU takes by itself
        self.guard = ()  # what a firmware with Secure Boot asks of QEMU
        self.more = ()  # more words for QEMU
        subprocess.run(["cp", "--sparse=always", "--reflink=auto", str(image), str(self.disk)], check=True)
        os.truncate(self.disk, image.stat().st_size + 4 * 1024**3)
        self.code, variables = firmware()
        self.variables = work / "vars.fd"
        shutil.copyfile(variables, self.variables)

    def start(self, seconds=180, answer=None):
        """Switch the computer on, let `answer` reply to its questions, and wait for its root shell."""
        self.power_on()
        if answer:
            answer()
        self.wait_for_shell(seconds)
        # Of parts that wait for each other systemd leaves one out, another one each time: once it was the first account.
        self.run(silent_on("journalctl -b -q --no-pager -o cat _PID=1", "ordering cycle"))

    def wait_for_shell(self, seconds):
        """Repeat a small probe while the guest opens its command port after boot or wake."""
        end = time.monotonic() + seconds * PATIENCE
        while True:
            # Whatever is sent before the shell is ready can be lost, so keep asking.
            try:
                self.try_run("true", 2)
                break
            except Silence:
                if self.process.poll() is not None or time.monotonic() > end:
                    raise Failure("The system did not start") from None
        # The answers to earlier questions come first, and end here.
        self.run("true")

    def graphics(self):
        """The graphics card for QEMU, with the size of the screen when one is wanted."""
        if self.standard_vga:
            return "VGA,id=gpu"
        card = f"virtio-vga-gl,id=gpu,max_outputs={self.screens}" if RENDER else "virtio-vga"
        return card + (",xres={},yres={}".format(*self.points) if self.points else "")

    def drives(self):
        """What QEMU starts from: a USB stick, a disc or the first disk. The other disks follow."""
        first, disks = [], self.disks
        if self.usb:
            first = ["-drive", f"if=none,id=key,format=raw,file={self.disk}", "-device", "qemu-xhci",
                     "-device", "usb-storage,drive=key,removable=on,bootindex=0"]
        elif self.disc:
            first = ["-drive", f"if=none,id=disc,media=cdrom,readonly=on,format=raw,file={self.image}",
                     "-device", "ide-cd,drive=disc,bootindex=0"]
        else:
            disks = [self.disk, *disks]
        size = f"logical_block_size={self.sector},physical_block_size=4096"
        return first + [word for at, disk in enumerate(disks) for word in (
            "-drive", f"if=none,id=disk{at},format=raw,file={disk}", "-device", f"virtio-blk-pci,drive=disk{at},{size}")]

    def power_on(self):
        """Switch the computer on."""
        self.starts += 1
        log = self.results / f"serial-{self.starts}.log"
        sockets = {name: self.work / f"{name}-{self.starts}" for name in ("shell", "monitor")}
        qemu = [
            "qemu-system-x86_64", "-machine", "q35,smm=on" if self.guard else "q35", *self.guard, *self.more, "-accel", "kvm" if KVM else "tcg,thread=multi",
            "-cpu", "host" if KVM else "max", "-smp", "4", "-m", "4096",
            "-drive", f"if=pflash,format=raw,readonly=on,file={self.code}",
            "-drive", f"if=pflash,format=raw,file={self.variables}",
            *self.drives(),
            "-nic", "user,model=virtio-net-pci" if self.network else "none", "-device", "virtio-rng-pci",
            "-display", f"egl-headless,rendernode={RENDER}" if RENDER else "none",
            "-vga", "none", "-device", self.graphics(), "-no-reboot",
            "-serial", f"file:{log}" if self.serial else "none",
            "-device", "virtio-serial",
            "-chardev", f"socket,id=shell,path={sockets['shell']},server=on,wait=off",
            "-device", f"virtserialport,chardev=shell,name={PORT}",
            *([] if self.serial else journal_to(self.results / f"journal-{self.starts}.log")),
            "-qmp", f"unix:{sockets['monitor']},server=on,wait=off",
            # Accelerated pictures can only be read over VNC.
            *(["-device", "virtio-tablet-pci"] if RENDER else []),
            *(word for which in range(self.screens if RENDER else 0)
              for word in ("-vnc", f"unix:{self.work / 'vnc'}{which or ''},display=gpu,head={which}")),
            *credential("systemd.extra-unit.beonux-test-shell.service", SHELL_UNIT),
            *credential("systemd.extra-unit.beonux-test-names.service", NAMES_UNIT),
            *credential("systemd.unit-dropin.sysinit.target", SHELL_WANTED),
        ]
        with (self.results / "qemu.log").open("a") as errors:
            self.process = subprocess.Popen(qemu, stdin=subprocess.DEVNULL, stdout=errors, stderr=errors)
        self.shell = connect(sockets["shell"], self.process)
        self.monitor = connect(sockets["monitor"], self.process).makefile("rw")
        self.ask("qmp_capabilities")

    def reconnect_shell(self):
        """Notify the guest of a new connection after its virtio ports resume."""
        self.shell.close()
        self.shell = connect(self.work / f"shell-{self.starts}", self.process)

    def ask(self, name, **arguments):
        """Send QEMU one command and wait until it is done."""
        self.monitor.write(json.dumps({"execute": name, "arguments": arguments}) + "\n")
        self.monitor.flush()
        for line in self.monitor:
            answer = json.loads(line)
            if "error" in answer:
                raise Failure(f"QEMU refused {name}: {answer['error']}")
            if "return" in answer:
                return answer["return"]
        raise Failure("QEMU closed its monitor. See qemu.log.")

    def plug_in(self, which, size=(1280, 800)):
        """Connect one more screen of the graphics card. Only the first one is there from the start."""
        viewer = Viewer(f"{self.work / 'vnc'}{which}")
        try:
            viewer.plug_in(*size)
        finally:
            viewer.close()

    def screenshot(self, name, which=0):
        """Save what the screen shows, or another one with accelerated pictures."""
        if RENDER:
            viewer = Viewer(f"{self.work / 'vnc'}{which or ''}")
            try:
                viewer.screendump(str(self.results / f"{name}.png"))
            finally:
                viewer.close()
            return
        self.ask("screendump", filename=str(self.results / f"{name}.png"), format="png")

    def picture(self, name, seconds=60, least=40_000):
        """Wait until the screen shows more than plain colour and holds still, and save it. A plain window packs into less."""
        path = self.results / f"{name}.png"
        end = time.monotonic() + seconds * PATIENCE
        before = b""
        while time.monotonic() < end:
            self.screenshot(name)
            now = path.read_bytes()
            # A blank screen, or one with only text, packs into a few kilobytes.
            if len(now) > least and now == before:
                return
            before = now
            time.sleep(1)
        raise Failure(f"Nothing was drawn for: {name}")

    def click(self, x, y):
        """Click at a place given in thousandths of the screen's width and height."""
        at = [{"type": "abs", "data": {"axis": axis, "value": value * 32767 // 1000}}
              for axis, value in (("x", x), ("y", y))]
        self.ask("input-send-event", events=at)
        for down in (True, False):
            time.sleep(0.3)
            self.ask("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": down}}])

    def type(self, text):
        """Type on the keyboard, then press Enter."""
        for char in text + "\n":
            keys = {"\n": ["ret"], " ": ["spc"], "-": ["minus"], "/": ["slash"]}.get(char, [char.lower()])
            keys = ["shift", *keys] if char.isupper() else keys
            self.press(*keys)

    def press(self, *keys, hold=0.1):
        """Press keys together for `hold` seconds, by the names that qemu has for them, and go on at once."""
        known = [{"type": "qcode", "data": key} for key in keys]
        self.ask("send-key", keys=known, **{"hold-time": round(hold * 1000)})
        time.sleep(0.1)

    def try_run(self, command, seconds=30):
        """Run a command as root and return its exit status and output."""
        mark = hashlib.sha256(os.urandom(16)).hexdigest()[:16]
        line = f"bash -c {shlex.quote(command)} </dev/null; printf '\\n{mark} %d\\n' $?\n"
        if self.shell is None:
            raise Failure("The computer was never reached.")
        self.shell.settimeout(seconds * PATIENCE)
        text = b""
        try:
            self.shell.sendall(line.encode())
            while not (found := re.search(rf"\n{mark} (\d+)\n".encode(), text)):
                part = self.shell.recv(65536)
                if not part:
                    raise Failure(f"The system stopped during: {command}")
                text += part
        except TimeoutError:
            raise Silence(f"No answer in {seconds * PATIENCE} seconds to: {command}") from None
        except (BrokenPipeError, ConnectionResetError):
            raise Failure(f"The system stopped during: {command}") from None
        return int(found[1]), text[:found.start()].decode(errors="replace").strip()

    def run(self, command, seconds=30):
        """Run a command as root that must work, and return its output."""
        status, output = self.try_run(command, seconds)
        if status:
            raise Failure(f"Exit status {status} from: {command}\n{output}")
        return output

    def wait_for(self, what, command, seconds=60):
        """Wait until a command works."""
        end = time.monotonic() + seconds * PATIENCE
        while time.monotonic() < end:
            if self.try_run(command)[0] == 0:
                return
            time.sleep(1)
        raise Failure(f"Waited {seconds * PATIENCE} seconds in vain for {what}")

    def restart(self):
        """Restart the way a person would, and wait for the root shell."""
        self.shell.sendall(b"systemctl reboot\n")
        self.process.wait(timeout=120 * PATIENCE)
        self.close()
        self.start()

    def power_off(self):
        """Shut down the way a person would."""
        self.shell.sendall(b"systemctl poweroff\n")
        self.process.wait(timeout=120 * PATIENCE)
        self.close()

    def close(self):
        """Switch the computer off."""
        if self.process:
            self.process.kill()
            self.process.wait()
            for link in (self.shell, self.monitor):
                if link:
                    link.close()
            self.process = None
