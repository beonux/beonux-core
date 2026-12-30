"""Test Audio Player on the running image: one song, opened as Files opens it."""
from vm_preview import OPEN, SESSION, WINDOWS

APP = "org.beonux.Music"
SONG = "/home/beonux/Music/Quiet.wav"
# Half a minute of a quiet tone, made on the spot.
MAKE = ("import math, struct, wave; song = wave.open('{}', 'wb'); song.setparams((1, 2, 48000, 0, 'NONE', '')); "
        "second = b''.join(struct.pack('<h', round(900 * math.sin(math.tau * 440 * at / 48000))) for at in range(48000)); "
        "[song.writeframes(second) for _ in range(30)]; song.close()")
PLAYS = f"{SESSION} pw-dump | tr -d '[:space:]' | grep -q '\"media.class\":\"Stream/Output/Audio\"'"
SAYS = (f"{SESSION} busctl --user get-property org.mpris.MediaPlayer2.{APP} /org/mpris/MediaPlayer2 "
        "org.mpris.MediaPlayer2.Player PlaybackStatus | grep -q")
RUNNING = "pgrep -f '[b]eonux-music'"


def expect_music(machine):
    """The song is heard, a media key holds it, its window is shown, and nothing of the app stays behind."""
    machine.run("install -d -o beonux -g beonux /home/beonux/Music")
    machine.run(f"python3 -c \"{MAKE.format(SONG)}\" && chown beonux: {SONG}")
    machine.run(f"{OPEN} {SONG}")
    machine.wait_for("Audio Player", f"{WINDOWS} | grep -q {APP}", 30)
    machine.wait_for("the sound of Audio Player", PLAYS, 15)
    machine.picture("music")
    # The key of a keyboard or a headset that holds the song.
    machine.wait_for("a song that plays", f"{SAYS} Playing", 10)
    machine.press("audioplay")
    machine.wait_for("the song to be held by its key", f"{SAYS} Paused", 10)
    machine.press("ctrl", "w")
    machine.wait_for("the end of Audio Player", f"! {RUNNING}", 15)
    machine.run(f"rm {SONG}")
