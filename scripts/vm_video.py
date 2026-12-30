"""Test Video Player on the running image: two short films, opened as Files opens them."""
import base64
import json
import time
from pathlib import Path

from vm_machine import PATIENCE, Failure
from vm_preview import OPEN, SESSION, WINDOWS, rows

APP = "org.beonux.Video"
# Made by beonux-video for this test, CC0: three bands of colour from edge to edge, and a white square that crosses them.
# The first is H.264 with AAC, the second AV1 with Opus. Both have 640 by 360 points and last 30 seconds.
FILMS = ("vm_stripes.mp4", "vm_stripes.webm")
SIZE = [640, 360]
BANDS = {"red": (192, 48, 48), "green": (48, 160, 80), "blue": (48, 80, 192)}
# The window has round corners, so a band can miss a few rows at both ends.
CORNERS = 16
# One command may have 128 KB.
PIECE = 90_000
RUNNING = "pgrep -f '[b]eonux-video'"


def send(machine, file):
    """Put a file into the home folder of the person, piece by piece, and return its place."""
    place, text = f"/home/beonux/{file.name}", base64.b64encode(file.read_bytes()).decode()
    machine.run(f"rm -f {place}")
    for start in range(0, len(text), PIECE):
        machine.run(f"echo {text[start:start + PIECE]} | base64 -d >> {place}")
    machine.run(f"chown beonux: {place}")
    return place


def height(picture, colour):
    """From the first to the last row of the screen in which this colour is wide enough for a band."""
    plain, each = rows(picture)
    near = lambda point: all(abs(one - other) < 40 for one, other in zip(point, colour))
    found = [at for at, row in enumerate(plain) if sum(map(near, zip(row[::each], row[1::each], row[2::each]))) > 100]
    return found[-1] - found[0] + 1 if found else 0


def hold(machine, app):
    """The key for play and pause, on a keyboard or a headset, holds what this app plays."""
    says = (f"{SESSION} busctl --user get-property org.mpris.MediaPlayer2.{app} /org/mpris/MediaPlayer2 "
            "org.mpris.MediaPlayer2.Player PlaybackStatus | grep -q")
    machine.wait_for(f"{app} to say that it plays", f"{says} Playing", 10)
    machine.press("audioplay")
    machine.wait_for(f"{app} to be held by the key", f"{says} Paused", 10)


def show(machine, name):
    """Open one film. It fills its window, which has the shape of the film."""
    place = send(machine, Path(__file__).with_name(name))
    machine.run(f"{OPEN} {place}")
    machine.wait_for(f"Video Player with {name}", f"{WINDOWS} | grep -q {APP}", 30)
    # The buttons go away after a moment without the pointer.
    time.sleep(6 * PATIENCE)
    shot = f"video-{name.rpartition('.')[2]}"
    machine.screenshot(shot)
    size = next(window["layout"]["window_size"] for window in json.loads(machine.run(WINDOWS)) if window["app_id"] == APP)
    if size != SIZE:
        raise Failure(f"{name}: the window has {size} and not the shape of the film, {SIZE}")
    picture = (machine.results / f"{shot}.png").read_bytes()
    low = {band: tall for band, colour in BANDS.items() if (tall := height(picture, colour)) < SIZE[1] - CORNERS}
    if low:
        raise Failure(f"{name} does not fill its window. Rows with each colour: {low}")
    hold(machine, APP)
    machine.press("ctrl", "w")
    machine.wait_for("the end of Video Player", f"! {RUNNING}", 15)
    machine.run(f"rm {place}")


def expect_video(machine):
    """Both films play without black bars, and nothing of the app stays behind."""
    for name in FILMS:
        show(machine, name)
