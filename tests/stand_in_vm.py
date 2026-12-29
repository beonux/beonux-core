"""Stand-ins for a virtual computer: QEMU's control socket, the root shell on its port, and its screen over VNC.

Nothing is started but threads of the test. The sockets speak just as much as the scripts ask for.
"""

import importlib.util
import json
import re
import shlex
import socketserver
import struct
import sys
import threading
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
QUESTION = re.compile(r"(bash -c .*?) </dev/null; printf '\\n(\w{16}) %d\\n' \$\?\n", re.DOTALL)


def load(name):
    """A script as a module, also when its name cannot be imported. The scripts import each other by name."""
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Clock:
    """Stands in for the time module: sleeping takes no time, and is written down."""

    def __init__(self):
        """Start at a round number."""
        self.now, self.slept = 1_000_000.0, []

    def sleep(self, seconds):
        """Go on at once, that much later."""
        self.now += seconds
        self.slept.append(seconds)

    def monotonic(self):
        """The seconds since some moment."""
        return self.now

    time = monotonic


class Socket(socketserver.ThreadingUnixStreamServer):
    """A socket with a function that talks to everybody who connects."""

    daemon_threads = True

    def __init__(self, path, talk):
        """Listen at once, so that nobody has to wait for it."""
        class Handler(socketserver.StreamRequestHandler):
            """One connection."""

            # Name asked for by socketserver.
            def handle(self):
                """Talk until one side ends. The other side may be gone before the end."""
                try:
                    talk(self)
                except (BrokenPipeError, ConnectionResetError):
                    return

        super().__init__(str(path), Handler)
        threading.Thread(target=self.serve_forever, args=(0.01,), daemon=True).start()

    def end(self):
        """Stop listening."""
        self.shutdown()
        self.server_close()


class Monitor(Socket):
    """QEMU's control socket. `answer` gets each command and its arguments, and may return an error or raise EOFError."""

    def __init__(self, path, answer):
        """Keep the commands that were given."""
        self.answer, self.given = answer, []
        super().__init__(path, self.talk)

    def talk(self, line):
        """A greeting first, then for each command an event that nobody asked for, and the answer."""
        line.wfile.write(b'{"QMP": {"version": {}}}\n')
        for request in line.rfile:
            asked = json.loads(request)
            name, arguments = asked["execute"], asked.get("arguments", {})
            self.given.append((name, arguments))
            try:
                error = self.answer(name, arguments)
            except EOFError:
                return
            said = {"error": {"class": "GenericError", "desc": error}} if error else {"return": {}}
            line.wfile.write(b'{"event": "RTC_CHANGE"}\n' + json.dumps(said).encode() + b"\n")

    def keys(self):
        """The keys that were pressed together, one entry for each time."""
        return [[key["data"] for key in given["keys"]] for name, given in self.given if name == "send-key"]


class Qemu:
    """Stands in for the QEMU process. Its shell gives each command to `guest`, which returns a status and the
    output, None to stay silent, or EOFError to end."""

    def __init__(self, command, guest, screen):
        """Open the sockets that the command line names. `screen` returns the bytes of a picture."""
        self.command, self.guest, self.screen = command, guest, screen
        self.off, self.code = threading.Event(), None
        given = " ".join(command)
        self.shell = Socket(re.search(r"id=shell,path=([^,]+)", given)[1], self.answer_shell)
        self.monitor = Monitor(re.search(r"-qmp unix:([^,]+)", given)[1], self.answer_monitor)

    def answer_shell(self, line):
        """Read what is typed until it is a whole question, and answer it. Ending the computer needs no answer."""
        text = ""
        while part := line.request.recv(65536).decode():
            text += part
            if text.startswith("systemctl "):
                self.end(0)
                return
            while found := QUESTION.match(text):
                text = text[found.end():]
                answer = self.guest(shlex.split(found[1])[2])
                if answer is EOFError:
                    return
                if answer is None:
                    continue
                status, output = answer
                line.wfile.write(f"{output}\n{found[2]} {status}\n".encode())

    def answer_monitor(self, name, arguments):
        """Save a picture when asked."""
        if name == "screendump":
            Path(arguments["filename"]).write_bytes(self.screen())

    def end(self, code):
        """The computer is off."""
        self.code = code
        self.off.set()

    def poll(self):
        """The exit status, or nothing while it runs."""
        return self.code

    def kill(self):
        """Pull the plug."""
        self.end(-9 if self.code is None else self.code)

    def wait(self, timeout=10):
        """Wait until it is off."""
        if not self.off.wait(timeout):
            raise TimeoutError("the stand-in was never switched off")
        self.shell.end()
        self.monitor.end()
        return self.code


def update(*areas):
    """A message with new parts of the screen: x, y, width, height, encoding and pixels of each."""
    return struct.pack(">BxH", 0, len(areas)) + b"".join(struct.pack(">HHHHi", *area[:5]) + area[5] for area in areas)


def whole(width, height, colour=(1, 2, 3)):
    """A message with the whole screen in one colour, sent as blue, green, red and a byte of nothing."""
    red, green, blue = colour
    return update((0, 0, width, height, 0, bytes((blue, green, red, 0)) * width * height))


class Screen(Socket):
    """The screen over VNC. Each time a picture is asked for, the next of `messages` is sent; the last one stays."""

    def __init__(self, path, *messages, size=(4, 3), refused=0):
        """Keep what the visitor does with the pointer."""
        self.messages, self.size, self.refused = list(messages) or [whole(*size)], size, refused
        self.pointer, self.asked, self.sizes = [], [], []
        super().__init__(path, self.talk)

    def talk(self, line):
        """The greeting without a password, then pictures and clicks until the visitor leaves."""
        read, write = line.rfile.read, line.wfile.write
        write(b"RFB 003.008\n")
        read(12)
        write(b"\x01\x01")
        read(1)
        write(struct.pack(">I", self.refused))
        read(1)
        write(struct.pack(">HH16xI", *self.size, 4) + b"QEMU")
        read(12)
        while kind := read(1):
            if kind == b"\x05":
                self.pointer.append(struct.unpack(">BHH", read(5)))
                continue
            if kind == b"\xfb":
                self.sizes.append(struct.unpack(">xHHBxIHHHHI", read(23)))
                continue
            self.asked.append(struct.unpack(">BHHHH", read(9))[3:])
            write(self.messages.pop(0) if len(self.messages) > 1 else self.messages[0])
