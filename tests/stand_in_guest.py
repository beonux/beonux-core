"""A stand-in for the system inside the virtual computer, for the cases of test-vm.py and the checks of vm_settings.py.

It answers the few questions that need an answer from a small model of the system. Every other command works. A test
breaks one promise at a time, and the case must then fail.
"""

import base64
import json
import re
import sys
import zlib

from stand_in_vm import SCRIPTS

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
import vm_machine  # noqa: E402  the same module that the scripts import

USR = "8484680c-9521-48c6-9c11-b0720656f69e"
# Where the case for a changed system reads: a block well inside the partition, which starts at sector 16.
SECTOR, GOOD = 16 * 512 + 20000 * 4096, b"system" * 100
RECOVERY = "abcdefgh-" * 7 + "abcdefgh"
# The letters that a German keyboard gives for these keys.
LETTERS = {"spc": " ", "slash": "-", "y": "z", "z": "y"}
HELP = "Super+Space, Super+Escape, Super+Q, Bazaar, Software Update"
DESKTOP = {"clockFormat": "auto", "appearance": "dark", "weatherPlace": "London"}

# These four handlers come with the desktop. Browser and mail choices depend on what the person installs.
DEFAULT_APPS = {
    kind: {"default": app, "name": name, "choices": [app] if app else [], "selected": app}
    for kind, app, name in (("x-scheme-handler/https", None, None), ("x-scheme-handler/mailto", None, None),
                            ("image/png", "org.beonux.Preview.desktop", "Preview"), ("video/mp4", "org.beonux.Video.desktop", "Video Player"),
                            ("audio/mpeg", "org.beonux.Music.desktop", "Audio Player"), ("text/plain", "org.beonux.Notepad.desktop", "Notepad"))
}


class Process:
    """The process of a computer that is on until it is told to go off."""

    code = None

    def poll(self):
        """The exit status, or nothing."""
        return self.code

    def wait(self, timeout):
        """It went off as asked."""
        self.code = 0
        return timeout


class Shell:
    """The line to the root shell, for what is sent without waiting for an answer."""

    def __init__(self):
        """Nothing was sent yet."""
        self.sent = []

    def sendall(self, text):
        """Write it down."""
        self.sent.append(text)


STARTED = ("Startup finished in 1.5s (firmware) + 512ms (loader) + 1.250s (kernel) + 2s (initrd) + 1min 3s (userspace) = 1min 8.262s\n"
           "graphical.target reached after 1min 1s in userspace.")


class Guest(vm_machine.Machine):
    """A computer whose own methods are real where they only build on `ask`, `try_run` and `screenshot`."""

    def __init__(self, image, work, results):
        """The system as it is built: one version, no windows but the welcome, and an unsigned-in person."""
        self.image, self.work, self.results = image, work, results
        self.starts, self.asked, self.keys, self.clicks, self.shots, self.broken = 0, [], [], [], [], {}
        self.process, self.shell, self.disk = None, Shell(), work / "disk.raw"
        self.screens, self.points, self.disc, self.usb, self.network = 1, None, False, False, True
        self.disks, self.sector, self.serial, self.asks, self.typed, self.secrets, self.wrong = [], 512, True, False, "", set(), 0
        self.version, self.next, self.tries, self.healthy = "0.0.1", None, 0, {"0.0.1", "0.0.2"}
        self.blessed, self.key, self.site, self.second = {"0.0.1"}, b"", None, b""
        self.windows = [self.window(1, "welcome")]
        self.alerts, self.crashes = [], []
        self.overview, self.held_until, self.look, self.files = False, 0, 0, False
        self.failed, self.gone, self.stops = "", False, 0
        self.aside, self.sign_until, self.wallpaper, self.about = False, 0, "", False
        self.password, self.entry = None, ""
        self.dark, self.controls = True, False
        self.answers = [(re.compile(pattern, re.DOTALL), answer) for pattern, answer in self.model()]

    @staticmethod
    def window(number, app):
        """A window as niri describes it."""
        return {"id": number, "pid": number + 100, "app_id": app, "layout": {"window_size": [1165, 720]}}

    def updates(self):
        """The same for what installs a version, for who may, and for what the system started from."""
        return (
            (r"base64 -d > /etc/systemd/import-pubring", self.trust),
            (r"-out second-(\w+) .*update-key.pem", self.trust_again),
            (r"pkeyutl -sign", lambda command: base64.b64encode(re.search(r"-inkey second-(\w+)", command)[1].encode()).decode()),
            (r"beonux-update --try-once", self.try_update),
            (r"^beonux-upgrade apply|settings-helper version try", lambda command: self.update(once="apply" not in command)),
            (r"settings-helper version back|^beonux-recovery rollback", lambda _: self.go_back()),
            (r"^findmnt -no FSTYPE /$", lambda _: "overlay" if self.disc else "btrfs"),
            (r"sysupdate1.Target Acquire", "Call failed: Access denied"),
        )

    def install_inhibitors(self, _command):
        """The writer releases its logind block once the disk is ready."""
        finished = any("test -e /run/beonux-installed" in word for word in self.asked)
        rows = [] if finished else [["handle-lid-switch:sleep", "Beonux", "Installing", "block", 0, 814]]
        return json.dumps({"data": [rows]})

    def model(self):
        """What a command looks like, and what this system answers: a text, or a function of the command."""
        return (
            (r"echo \$IMAGE_VERSION", lambda _: self.version),
            (r"Manager ListInhibitors$", self.install_inhibitors),
            (r"dms doctor --json$", json.dumps({"summary": {"errors": 0, "warnings": 0, "ok": 1}, "results": [{"status": "ok"}]})),
            (r"^sysctl -n vm", "125"),
            (r"^sysctl -qw .*python3", "2.5 40.0 12 300 1"),
            (r"^command -v coredumpctl", lambda _: (1, "SIGSEGV present /usr/bin/beonux-terminal") if self.crashes else ""),
            (r"kill -s SEGV", lambda _: self.crashes.append("4242") or "4242"),
            (r"^coredumpctl .* list (\d+)$", lambda command: (int(command.split()[-1] not in self.crashes), "")),
            (r"^systemd-analyze blame", "3.012s ldconfig.service"),
            (r"^pgrep -u beonux$", (1, "")),
            (r"/smaps_rollup\|'", "61440 kB\n20480 kB"),
            (r"cat /run/beonux-clock$", "100 350"),
            (r"cgroup.procs", "20480\n15360"),
            (r"smaps_rollup", "2048 /usr/bin/python3\n102400 /usr/bin/quickshell\n1024 python3\n51200 kernel:Slab"),
            (r"^systemctl start beonux-health", lambda _: self.check_health()),
            (r"^cat /var/lib/beonux/failed-version", lambda _: f"{self.failed}\nthe login screen keeps restarting"),
            (r"beonux-update </dev/null", lambda _: f"Version {self.failed} did not start well on this computer."),
            (r"^rm \$\(ls /efi/EFI/Linux", lambda _: setattr(self, "gone", True)),
            (r"sysupdate check-new", lambda _: 0 if self.gone else (1, "")),
            (r"^beonux-upgrade check$", lambda _: f"Version {self.failed} did not pass its trial. It is not offered again."),
            (r"show -p ActiveState --value dms", lambda _: "failed" if self.stops > 4 else "active"),
            (r"kill --signal=KILL dms", lambda _: self.stop_desktop()),
            (r"! grep .*DesktopStopped", lambda _: self.is_told(False)),
            (r"DesktopStopped$", lambda _: self.is_told(True)),
            (r"^systemd-analyze time$", STARTED),
            (r"date \+%s%N", "250"),
            (r"(sudo|ls|cp) --version$", "sudo-rs, or uutils coreutils"),
            (r"^ls /efi/EFI/Linux", lambda _: f"beonux_{self.version}{'' if self.version in self.blessed else '+2-1'}.efi"),
            (r"UDISKS_IGNORE", "\n".join(f"/dev/vda{number}=1" for number in range(7))),
            (r"^lsblk .*PARTLABEL", lambda _: f"_empty\nusr_{self.version}" if not self.next else f"usr_{self.version}\nusr_{self.next}"),
            *self.updates(),
            (r"^bootctl set-oneshot .*0\.0\.2", lambda _: self.blessed.add(self.next)),
            (r"^dd if=/dev/mapper/usr", lambda _: self.read_block()),
            (r"python3 /run/person.py", lambda command: self.install(command)),
            (r"echo (\w+) > \$esp/plain", self.write_plain),
            (r"sha256sum random-seed", lambda _: f"{self.disk.name}  random-seed\n{self.disk.name}  boot-secret-mixin"),
            (r"^.*beonux-assist policy --allow-read (true|false)", self.allow_files),
            (r"ipc call plugins list", lambda _: "beonuxAI [loaded]"),
            (r"beonux-assist ask --json", lambda _: json.dumps({"source": "help", "answer": HELP})),
            (r"beonux-search --scope files", lambda _: json.dumps({"files_allowed": self.files, "results": ["walnut"] * self.files})),
            (r"^sfdisk --json", json.dumps({"partitiontable": {"sectorsize": 512, "partitions": [
                {"type": USR, "name": "_empty", "start": 1}, {"type": USR.upper(), "name": "usr_0.0.1", "start": 16}]}})),
            *self.settings(),
            (r"wallpaper setPair (\S+) \S+$", self.hang),
            (r"wallpaper get$", lambda _: self.wallpaper),
            (r"settings openWith", lambda _: self.open_once("org.beonux.Settings")),
            (r"theme getMode; .* notifications getDoNotDisturb$", lambda _: f"{'dark' if self.dark else 'light'}\nfalse"),
            (r"theme (light|dark)|output Virtual-1", self.take_look),
            (r"cat .*notification_history", lambda _: json.dumps({"notifications": self.alerts})),
            (r"dms blur check", "supported"),
            (r"lock isLocked .*true$", lambda _: (0 if self.password else 1, "")),
            (r"lock isLocked .*false$", lambda _: (1 if self.password else 0, "")),
            (r"settings about Attributions", lambda _: setattr(self, "about", True)),
            (r"^resolvectl --json=short dns$", json.dumps([{"ifname": "eth0", "servers": [{"addressString": "10.0.2.3"}]}])),
            (r"^nft -j -n list table inet beonux_test_dns$", self.dns_destinations),
            (r"cat /run/beonux-names-asked", json.dumps({"question": [{"name": "listening.example.org"}]})),
            *self.desktop(),
        )

    def desktop(self):
        """What the compositor reports and which desktop windows are open."""
        return (
            (r"overview-state", lambda _: json.dumps({"is_open": self.overview})),
            (r"niri msg --json outputs$", json.dumps({"Virtual-1": {"logical": {"scale": 2, "width": 1280, "height": 800}}})),
            (r"niri msg --json focused-window$", lambda _: json.dumps({**self.windows[-1], "pid": 37})),
            (r"org.freedesktop.appearance color-scheme$", "v u 1"),
            (r"gio open|GDK_DEBUG=portals", self.open_preview),
            (r"^for id in .*close-window", lambda _: self.windows.clear()),
            (r"@.host beonux-terminal$", lambda _: self.open_once("org.beonux.Terminal")),
            (r"close-window --id (\d+)$", self.close_window),
            (r"niri msg --json windows$", lambda _: json.dumps(self.windows)),
        )

    @staticmethod
    def settings():
        """What the settings app and GIO tell the signed-in person."""
        return (
            (r"^beonux-system-settings size", "1165 720"),
            (r"file.query_default_handler", json.dumps({name: {"type": kind, "desktop": "org.beonux.Notepad.desktop"} for name, kind in
                (("list.txt", "text/plain"), ("notes.md", "text/markdown"), ("sample.c", "text/x-csrc"), ("sample.py", "text/x-python"),
                 ("sample.sh", "text/x-shellscript"), ("sample.json", "application/json"), ("sample.toml", "application/toml"),
                 ("sample.yaml", "application/yaml"), ("style.css", "text/css"))})),
            (r"Gio.AppInfo.get_all_for_type", json.dumps(DEFAULT_APPS)),
            (r"Atspi.CoordType.WINDOW", json.dumps({"header": [0, 0, 610, 44], "Cancel": [8, 4, 76, 32], "Open": [520, 4, 76, 32]})),
            (r"Atspi.Role.COMBO_BOX", json.dumps(dict(zip(
                ("Web browser", "Mail app", "Picture viewer", "Video player", "Music player", "Text editor"),
                [app["name"] or "No app is installed" for app in DEFAULT_APPS.values()], strict=True)))),
            (r"^beonux-system-settings pages", "wifi\nsound"),
            (r"^beonux-system-settings catalogue", json.dumps(["setting"] * 120)),
            (r"settings values", json.dumps(DESKTOP)),
        )

    def install(self, command):
        """The disk opens with the passphrase and the recovery key from now on."""
        self.secrets = {re.search(r"person.py '([^']+)' \w+ beonux-install", command)[1], RECOVERY}
        return RECOVERY

    def allow_files(self, command):
        """The switch "Read your files"."""
        self.files = command.endswith("true")

    def hang(self, command):
        """The dark look is on, so the first picture shows."""
        self.wallpaper = command.split()[-2]
        return "SUCCESS: Wallpapers set"

    def write_plain(self, command):
        """The partition that starts the computer is not encrypted."""
        with self.disk.open("r+b") as disk:
            disk.seek(5 << 30)
            disk.write(re.search(r"echo (\w+) > \$esp", command)[1].encode())

    def take_keys(self, keys):
        """The start screen shows a dot for each letter, and asks again after a wrong passphrase."""
        if keys == ["backspace"]:
            self.typed = self.typed[:-1]
        elif keys == ["ret"]:
            self.asks = self.typed not in self.secrets
            self.wrong, self.typed = self.wrong + self.asks, ""
        else:
            self.typed += LETTERS.get(keys[0], keys[0])

    def take_secret(self, keys):
        """The start screen or the locked screen hears the keys, or Super and Escape lock the screen."""
        if self.asks:
            self.take_keys(keys)
        elif self.password:
            self.take_password(keys)
        elif keys == ["meta_l", "esc"]:
            self.password = "batterystaple"

    def take_password(self, keys):
        """The locked screen opens for the one password."""
        if keys != ["ret"]:
            self.entry += keys[0]
            return
        if self.entry == self.password:
            self.password = None
        self.entry = ""

    def write_disk(self):
        """A disk that is empty but for the one block that is read."""
        with self.disk.open("wb") as disk:
            disk.seek(SECTOR)
            disk.write(GOOD)

    def read_block(self):
        """The kernel gives a block only when it is the one that was built."""
        with self.disk.open("rb") as disk:
            disk.seek(SECTOR)
            if disk.read(len(GOOD)) == GOOD:
                return ""
        self.write_journal("device-mapper: verity: 254:2: data block 20000 is corrupted")
        return 1, "Input/output error"

    def write_journal(self, line):
        """What the system says, written down outside while there is no serial line."""
        if not self.serial:
            (self.results / f"journal-{self.starts}.log").write_text(f"[   12.345678] beonux kernel: {line}\n", encoding="utf-8")

    def open_once(self, app):
        """One window for each program."""
        if app not in [window["app_id"] for window in self.windows]:
            self.windows.append(self.window(len(self.windows) + 2, app))
        self.draw()

    def take_look(self, command):
        """The dark or the light look, or another size of the screen."""
        if "theme" in command:
            self.dark = command.endswith("dark")
        self.draw()

    def close_window(self, command):
        """The window with the number at the end of the command."""
        self.windows = [window for window in self.windows if str(window["id"]) != command.rsplit(" ", 1)[1]]

    def draw(self):
        """The screen looks different now."""
        self.look += 1

    def trust(self, command):
        """Take over the key for updates."""
        self.key = base64.b64decode(command.split()[1])

    def trust_again(self, command):
        """Take over the key for the second signature."""
        self.second = re.search(r"-out second-(\w+)", command)[1].encode()

    def try_update(self, command):
        """A person reads one sentence. The reason is in the journal, for who asks there."""
        answer = self.update(once=True)
        if answer == "installed":
            return answer
        status, why = answer
        said = "[ERROR] The signature of this update is not right. The update was not installed." if "No public key" in why else "[ERROR] No update."
        return status, f"{said}\n{why}" if "journalctl" in command else said

    def update(self, once):
        """Install what the site offers, if the trusted keys signed it. It gets one start, or three."""
        signed = (self.site / "SHA256SUMS.gpg").read_bytes()
        if signed != b"signed by " + self.key:
            return 3, "gpg: Can't check signature: No public key"
        if "9.0.0-rc1" in (self.site / "SHA256SUMS").read_text(encoding="utf-8"):
            return 4, 'beonux-upgrade check: systemd-sysupdate gave an unknown answer: {"available":"9.0.0-rc1"}'
        if self.second and (self.site / "SHA256SUMS.mldsa").read_bytes() != self.second:
            return 3, "beonux-upgrade apply: the second signature is not right: Signature Verification Failure"
        self.next, self.tries = "0.0.2", 1 if once else 3
        return "installed"

    def go_back(self):
        """The version before is the one that starts from now on."""
        self.blessed.discard(self.next)
        self.tries = 0

    gives_up = 5

    def stop_desktop(self):
        """After so many times a window says so."""
        self.stops += 1
        if self.stops == self.gives_up:
            self.open_once("org.beonux.DesktopStopped")

    def open_preview(self, command):
        """A window with the file. One of the files has a page that lies on its side."""
        self.lying = "turned.pdf" in command
        self.open_once("org.beonux.Preview")

    lying = False

    def is_told(self, wanted):
        """Whether that window is there, or is gone."""
        there = "org.beonux.DesktopStopped" in [window["app_id"] for window in self.windows]
        return (0, "") if there == wanted else (1, "")

    def check_health(self):
        """A healthy version is approved and stays. The other one is noted."""
        if self.version not in self.healthy:
            self.failed = self.version
            return 1, ""
        self.blessed.add(self.version)
        return ""

    def start(self, seconds=180, answer=None):
        """Start the version whose turn it is: the new one while it has tries left or was approved."""
        self.starts += 1
        self.process, self.asks = Process(), bool(self.secrets) and not self.usb and not self.disc
        if answer:
            answer()
        if self.asks:
            raise vm_machine.Failure("The system did not start")
        if self.next in self.blessed or (self.next and self.tries):
            self.version, self.tries = self.next, self.tries - 1
        elif self.next:
            self.version = "0.0.1"

    def restart(self):
        """Off and on."""
        self.start()

    def close(self):
        """Off."""
        self.process = None

    def ask(self, name, **arguments):
        """Take the keys, which show the overview, or what can be done while Super is held."""
        keys = [key["data"] for key in arguments["keys"]]
        self.keys.append(keys)
        self.take_secret(keys)
        if keys == ["ret"] and self.about:
            self.about = False
            self.draw()
        if keys == ["spc"] and self.controls:
            self.dark = not self.dark
        self.controls = keys == ["meta_l", "alt", "spc"] or (self.controls and keys != ["esc"])
        if keys == ["meta_l", "tab"]:
            self.overview = True
        if keys == ["esc"]:
            self.overview = self.aside = False
        if keys == ["meta_l", "alt", "d"]:
            self.aside, self.sign_until = True, vm_machine.time.monotonic() + 1
        if keys in (["ctrl", "p"], ["ctrl", "o"]):
            self.open_once("print")
        closes = {"ret": "org.beonux.DesktopStopped", "esc": "print", "w": "org.beonux.Preview"}
        if keys in (["ret"], ["esc"], ["ctrl", "w"]):
            gone = closes[keys[-1]]
            self.windows = [window for window in self.windows if window["app_id"] != gone]
        if keys == ["meta_l"]:
            self.held_until = vm_machine.time.monotonic() + arguments["hold-time"] / 1000

    def click(self, x, y):
        """The place is noted."""
        self.clicks.append((x, y))
        self.draw()

    def screenshot(self, name, _which=0):
        """A picture that is large enough, and the same as long as nothing changes on the screen."""
        self.shots.append(name)
        held = vm_machine.time.monotonic() < self.held_until
        sign = vm_machine.time.monotonic() < self.sign_until
        said = f"{self.look} {self.overview} {self.aside} {sign} {len(self.typed)};".encode()
        (self.results / f"{name}.png").write_bytes(self.drawn(said, b"held;" if held else b"bar;"))

    def drawn(self, said, above=b"bar;"):
        """A PNG of 160 by 120 points: the state in words, or the four colours when Preview is open."""
        shown = [(above * 480)[:480]] * 7 + [(said * 480)[:480]] * 113
        if "org.beonux.Preview" in [window["app_id"] for window in self.windows]:
            shown = [b"\xff\0\0" * 80 + b"\0\xff\0" * 80] * 60 + [b"\0\0\xff" * 80 + b"\xff\xff\0" * 80] * 60
            shown = shown[::-1] if self.lying else shown
        rows = zlib.compress(b"".join(b"\0" + row for row in shown), 0)
        parts = (b"IHDR", bytes([0, 0, 0, 160, 0, 0, 0, 120, 8, 2, 0, 0, 0])), (b"IDAT", rows), (b"IEND", b"")
        return b"\x89PNG\r\n\x1a\n" + b"".join(len(part).to_bytes(4) + name + part + zlib.crc32(name + part).to_bytes(4) for name, part in parts)

    def dns_destinations(self, _command):
        """The private setting selects a TLS server until the network setting is restored."""
        changes = [command for command in self.asked if "beonux-settings-helper names " in command]
        target = ["1.1.1.1", 6, 853] if changes and changes[-1].endswith("names private") else ["10.0.2.3", 17, 53]
        return json.dumps({"nftables": [{"set": {"elem": [{"concat": target}]}}]})

    def try_run(self, command, seconds=30):
        """A broken promise first, then the model, and otherwise it works."""
        self.asked.append(command)
        for part, answer in self.broken.items():
            if part in command:
                return self.reply(answer, command)
        return next((self.reply(answer, command) for pattern, answer in self.answers if pattern.search(command)), (0, ""))

    @staticmethod
    def reply(answer, command):
        """An answer as a status and a text."""
        found = answer(command) if callable(answer) else answer
        return found if isinstance(found, tuple) else (0, found or "")
