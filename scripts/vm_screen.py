"""The screen of the virtual computer over VNC: pictures and a cable that is plugged in."""
import socket
import struct
import time
import zlib

RAW, NEW_SIZE = 0, -223
PICTURE, COLOURS, BELL, CLIPBOARD = range(4)


def png(width, height, points):
    """A PNG file of these points, three bytes each: red, green and blue."""
    rows = b"".join(b"\0" + points[at:at + width * 3] for at in range(0, width * height * 3, width * 3))
    parts = ((b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)), (b"IDAT", zlib.compress(rows)), (b"IEND", b""))
    return b"\x89PNG\r\n\x1a\n" + b"".join(
        struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data)) for kind, data in parts)


class Viewer:
    """Somebody who looks at one screen."""

    def __init__(self, path, timeout=15):
        """Shake hands, and ask for plain points and for news of the size."""
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.handshake(path, timeout)
        except BaseException:
            self.sock.close()
            raise

    def handshake(self, path, timeout):
        """Connect and negotiate the raw picture encoding."""
        self.sock.settimeout(timeout)
        self.sock.connect(path)
        self.take(12)
        self.sock.sendall(b"RFB 003.008\n")
        self.take(self.take(1)[0])
        self.sock.sendall(b"\x01")
        if self.number(4):
            raise RuntimeError("VNC authentication failed")
        self.sock.sendall(b"\x01")
        self.width, self.height = self.number(2), self.number(2)
        self.take(16)
        self.take(self.number(4))
        self.sock.sendall(struct.pack(">BxHii", 2, 2, RAW, NEW_SIZE))

    def close(self):
        """Look away."""
        self.sock.close()

    def take(self, count):
        """So many bytes."""
        data = bytearray()
        while len(data) < count:
            part = self.sock.recv(count - len(data))
            if not part:
                raise RuntimeError("VNC socket closed")
            data.extend(part)
        return bytes(data)

    def number(self, count):
        """The number in so many bytes."""
        return int.from_bytes(self.take(count))

    def plug_in(self, width, height):
        """State the size of this viewer. QEMU then connects the screen, and it stays connected."""
        screen = struct.pack(">IHHHHI", 0, 0, 0, width, height, 0)
        self.sock.sendall(struct.pack(">BxHHBx", 251, width, height, 1) + screen)
        time.sleep(1)

    def screendump(self, path):
        """Save the whole screen as a PNG file."""
        for _ in range(10):
            self.sock.sendall(struct.pack(">BBHHHH", 3, 0, 0, 0, self.width, self.height))
            while (kind := self.number(1)) != PICTURE:
                self.pass_over(kind)
            if points := self.whole_screen():
                with open(path, "wb") as file:
                    file.write(png(self.width, self.height, points))
                return
        raise RuntimeError("Timed out waiting for full VNC frame")

    def pass_over(self, kind):
        """A table of colours, a bell or a text of the clipboard. None is a picture."""
        if kind == COLOURS:
            self.take(3)
            self.take(self.number(2) * 6)
        elif kind == CLIPBOARD:
            self.take(3)
            self.take(self.number(4))
        elif kind != BELL:
            raise RuntimeError(f"Unknown VNC message: {kind}")

    def whole_screen(self):
        """Read the new parts of the screen, and return the points of the one that fills it."""
        self.take(1)
        points = None
        for _ in range(self.number(2)):
            _, _, width, height, way = struct.unpack(">HHHHi", self.take(12))
            if way == NEW_SIZE:
                self.width, self.height = width, height
            elif way == RAW:
                raw = self.take(width * height * 4)
                if (width, height) == (self.width, self.height):
                    points = bytearray(width * height * 3)
                    points[0::3], points[1::3], points[2::3] = raw[2::4], raw[1::4], raw[0::4]
            else:
                raise RuntimeError(f"Unsupported VNC encoding: {way}")
        return points
