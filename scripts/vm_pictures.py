"""Take the pictures for the website, the handbook and the press room on the running image: real apps with sample files.

Everything that is shown is made on the computer under test, from the photos and the programs that the image has. The
sources are in vm_pictures.md. Nothing goes into the image. A scene that does not come up is named, and the others go on.
"""
import json
import shlex
import time
from collections import namedtuple

import vm_times
from vm_documents import document
from vm_machine import PATIENCE, Failure
from vm_preview import OPEN, SESSION, wait_for_windows, write
from vm_video import hold

# Twice as many points as an app is told, as on the screen of a good laptop. The pictures are read over VNC, and
# QEMU cuts off what is below row 2160 (VNC_MAX_HEIGHT), so a higher screen would lose its dock.
SIZE, SCALE = (3456, 2160), 2
# The shape of a display on a desk. The website sets one empty desktop into such a display.
WIDE = (3840, 2160)
# Where the pointer rests, in thousandths of the screen: at the lower edge, beside the dock and not in a corner, as the
# corners do something. Only its tip is on the screen there. At a side its whole length was.
REST = (250, 1000)
# How the list, the photo and the folder share the screen, in hundredths. The rest is the gaps between them.
SHARES = (26, 38, 32)
HOME, PHOTOS = "/home/beonux", "/usr/share/beonux/wallpapers"
SAMPLES = f"{HOME}/.cache/samples"
# Each photo of Beonux is the cover of one album. All names are made up.
ALBUMS = {
    "balloon": ("First Light", "Sandbags", "Above the Valley", "A Soft Landing"),
    "peak": ("High Ground", "Thin Air", "Snow Line", "The Long Way Down"),
    "peacock": ("Blue and Green", "Feathers", "The Garden Wall", "One Bright Eye"),
    "gold": ("Late Sun", "Tall Grass", "Long Shadows", "The Last Hour"),
    "boat": ("Slow Water", "Two Oars", "The Dog Knows", "Nothing on the Line"),
    "jetty": ("Before the Rain", "Wooden Boards", "Far Hills", "First Drops"),
}
# Nobody sees the day or the hour of the test, and no picture is older than the next one.
MOMENT = "2027-01-12 10:09:00"
CALL = f"{SESSION} dms ipc call"
MESSAGE = f"{SESSION} niri msg"

# One of the fonts that every reader of PDF files has, with the signs of French.
FONT = "/Resources<</Font<</F<</Type/Font/Subtype/Type1/BaseFont/Helvetica/Encoding/WinAnsiEncoding>>>>>>"

Words = namedtuple("Words", "locale folder photos list_name list_text search plan_name plan")
LANGUAGES = {
    "en": Words("en_GB.UTF-8", "Pictures",
                {"balloon": "First-Light", "peak": "High-Ground", "peacock": "Blue-and-Green", "gold": "Late-Sun",
                 "boat": "Slow-Water", "jetty": "Before-the-Rain"},
                "Weekend-at-the-lake.txt",
                "Weekend at the lake\n\nPack\n- Rain jacket\n- Walking boots\n- Torch\n- Camera\n\nBefore we go\n- Water the plants\n"
                "- Charge the camera\n- Save the map\n", "system settings", "Plan-for-the-lake.pdf",
                (("A weekend at the lake", "Friday", "18:10  Train to the lake", "20:30  Supper by the water", "Saturday",
                  "07:00  Out in the boat", "13:00  Lunch on the jetty", "16:00  Walk to the hills"),
                 ("On the way home", "Sunday", "10:00  One last swim", "14:20  Train home"))),
    "fr": Words("fr_FR.UTF-8", "Images",
                {"balloon": "Premier-soleil", "peak": "Au-sommet", "peacock": "Le-paon", "gold": "Soleil-couchant",
                 "boat": "Sur-le-lac", "jetty": "Avant-la-pluie"},
                "Week-end-au-lac.txt",
                "Week-end au lac\n\nÀ emporter\n- Veste de pluie\n- Chaussures de marche\n- Lampe\n- Appareil photo\n\nAvant de partir\n"
                "- Arroser les plantes\n- Charger l’appareil photo\n- Enregistrer la carte\n", "paramètres système", "Programme-du-lac.pdf",
                (("Un week-end au lac", "Vendredi", "18:10  Train vers le lac", "20:30  Dîner au bord de l’eau", "Samedi",
                  "07:00  Sortie en barque", "13:00  Déjeuner sur le ponton", "16:00  Marche vers les collines"),
                 ("Le retour", "Dimanche", "10:00  Dernière baignade", "14:20  Train du retour"))),
}


def as_person(command):
    """A command of the person in front of the screen, in their own folders."""
    return f"{SESSION} bash -c {shlex.quote(command)}"


def make_photos(words):
    """The six photos under names that a person would give them in this language, in the folder that it has for them."""
    return " && ".join([f"mkdir -p ~/{words.folder}",
                        *(f"cp {PHOTOS}/{name}-light.jpg ~/{words.folder}/{title}.jpg" for name, title in words.photos.items())])


def one_tab(words):
    """What Notepad keeps for a person who closed its empty note: one tab with the list."""
    tab = {"id": 1, "title": words.list_name, "filePath": f"{HOME}/{words.list_name}", "isTemporary": False,
           "lastModified": "2027-01-12T10:09:00.000Z", "cursorPosition": 0, "scrollPosition": 0}
    return json.dumps({"version": 1, "currentTabIndex": 0, "tabs": [tab]}).encode()


def make_album(number, name, title, *songs):
    """Three songs of a quiet tone, with their tags and the photo as the cover."""
    cover = f"{SAMPLES}/{name}.jpg"
    steps = [f"mkdir -p {SAMPLES} ~/Music",
             f"ffmpeg -v error -y -i {PHOTOS}/{name}-light.jpg -vf crop=ih:ih,scale=1000:1000 -frames:v 1 {cover}"]
    for track, song in enumerate(songs, 1):
        steps.append(
            f"ffmpeg -v error -y -f lavfi -i sine=frequency={110 * number + 55 * track}:duration={150 + 17 * number + 9 * track} -i {cover} "
            f"-map 0 -map 1 -af volume=0.1 -c:a flac -c:v copy -disposition:v attached_pic -metadata title='{song}' "
            f"-metadata album='{title}' -metadata artist=Beonux -metadata track={track} ~/Music/{name}-{track}.flac")
    return " && ".join(steps)


def make_film():
    """Forty seconds in which the view moves slowly over the photo of the boat."""
    return ("mkdir -p ~/Videos && ffmpeg -v error -y -loop 1 -framerate 25 "
            f"-i {PHOTOS}/boat-light.jpg -vf \"scale=2400:1350,crop=1920:1080:x='t*11':y=135,format=yuv420p\" "
            "-t 40 -c:v libx264 -preset veryfast ~/Videos/Slow-Water.mp4")


def sheet(title, *lines):
    """One A4 page of the plan: a title on a dark ground, the days large and the hours below them."""
    def words(text, size, up):
        """A line of text. Signs beyond ASCII are written as numbers."""
        signs = "".join(char if char.isascii() else f"\\{char.encode('cp1252')[0]:03o}" for char in text)
        return f"BT /F {size} Tf 60 {up} Td ({signs}) Tj ET"

    drawn = ["0.12 0.12 0.25 rg 0 642 595 200 re f 1 1 1 rg", words(title, 38, 690), "0.12 0.12 0.25 rg"]
    up = 600
    for line in lines:
        size = 16 if line[0].isdigit() else 24
        up -= 2 * size
        drawn.append(words(line, size, up))
    return 595, 842, "\n".join(drawn), FONT


def make_samples(machine):
    """Songs and a film in the folders of the person."""
    for command in (*(make_album(number, name, *words) for number, (name, words) in enumerate(ALBUMS.items(), 1)), make_film()):
        machine.run(as_person(command), 300)


def set_clock(machine):
    """Stop the clock from following the network, and set it."""
    machine.run(f"timedatectl set-ntp false && date -s '{MOMENT}'")


def set_size(machine, size):
    """Give the screen this many points, and twice as many as an app is told."""
    machine.run(f"{MESSAGE} output Virtual-1 mode {size[0]}x{size[1]} && {MESSAGE} output Virtual-1 scale {SCALE}")


def clear(machine):
    """An empty desktop: no window, no panel, and the pointer out of the way."""
    machine.press("esc")
    machine.run(f"for id in $({MESSAGE} --json windows | grep -oE '\"id\":[0-9]+' | cut -d: -f2); "
                f"do {MESSAGE} action close-window --id $id; done")
    wait_for_windows(machine, 0, "The empty desktop")
    machine.click(*REST)


def show(machine, *files):
    """Open these files the way Files does, one window beside the other."""
    for number, file in enumerate(files, 1):
        machine.run(f"{OPEN} {HOME}/{file}")
        wait_for_windows(machine, number, file)
        time.sleep(3 * PATIENCE)


def share_the_screen(machine, shares):
    """Give the windows these hundredths of the screen, from the last to the first, which is then in use.

    By messages and not by keys: a key comes over the screen's line, and a message sent after it can arrive before it.
    """
    orders = [f"{MESSAGE} action set-column-width {share}%" for share in reversed(shares)]
    machine.run(f" && {MESSAGE} action focus-column-left && ".join(orders))


def desktop(_machine, _words):
    """What a person sees after the first sign-in."""


def launcher(machine, words):
    """The launcher finds an app by its name. The whole name, as a part of it finds single settings too."""
    machine.run(f"{CALL} spotlight openQuery {shlex.quote(words.search)}")


def controls(machine, _words):
    """The control centre."""
    machine.run(f"{CALL} control-center open")


def settings(machine, _words):
    """System Settings with the page for the look."""
    machine.run(f"{CALL} settings openWith appearance")
    wait_for_windows(machine, 1, "System Settings")


def files(machine, words):
    """Files with the photos."""
    show(machine, words.folder)


def photo(machine, words):
    """One photo in Preview, and not the one that the film shows."""
    show(machine, f"{words.folder}/{words.photos['peacock']}.jpg")


def plan(machine, words):
    """A PDF of two pages in Preview."""
    show(machine, words.plan_name)


def terminal(machine, words):
    """The terminal, after one command that anybody can read."""
    machine.run("systemd-run --quiet --collect --user --machine=beonux@.host beonux-terminal")
    wait_for_windows(machine, 1, "The terminal")
    time.sleep(3 * PATIENCE)
    machine.type(f"ls {words.folder}")


def music(machine, _words):
    """Audio Player with six albums. A song that is held keeps its clock still."""
    show(machine, "Music/boat-1.flac")
    hold(machine, "org.beonux.Music")


def film(machine, _words):
    """Video Player with a film that is held."""
    show(machine, "Videos/Slow-Water.mp4")
    hold(machine, "org.beonux.Video")


def into_the_row(machine):
    """The two players float over the other windows. This key puts them beside those, as a person can."""
    machine.press("meta_l", "alt", "ret")


def songs(machine, words):
    """Audio Player in the row."""
    music(machine, words)
    into_the_row(machine)


def cinema(machine, words):
    """Video Player in the row."""
    film(machine, words)
    into_the_row(machine)


def trip(machine, words):
    """Three windows for one weekend: the list, a photo and the folder it came from."""
    show(machine, words.list_name, f"{words.folder}/{words.photos['jetty']}.jpg", words.folder)
    share_the_screen(machine, SHARES)


def overview(machine, words):
    """All windows at once. The desktop below has one too: an empty one is a dark field that says nothing."""
    trip(machine, words)
    machine.run(f"{MESSAGE} action focus-workspace-down && {OPEN} {HOME}/{words.plan_name}")
    wait_for_windows(machine, 4, words.plan_name)
    time.sleep(3 * PATIENCE)
    machine.run(f"{MESSAGE} action focus-workspace-up")
    time.sleep(PATIENCE)
    machine.press("meta_l", "tab")


def wide(machine, _words):
    """The empty desktop on a display that is wider than the screen of a laptop."""
    set_size(machine, WIDE)
    # The screen grew to the right, so the pointer goes to its place again.
    time.sleep(PATIENCE)
    machine.click(*REST)


SCENES = (desktop, launcher, controls, settings, files, photo, plan, terminal, music, film, songs, cinema, trip, overview, wide)


def take(machine, scene, words, name):
    """One scene on an empty desktop, and its picture. Return why there is none."""
    try:
        clear(machine)
        scene(machine, words)
        time.sleep(2 * PATIENCE)
        machine.picture(name)
    except (Failure, OSError, RuntimeError) as reason:
        # What was on the screen by then is no picture of this scene.
        (machine.results / f"{name}.png").unlink(missing_ok=True)
        return f"{name}: {str(reason).splitlines()[0]}"
    return None


def take_twice(machine, *scene):
    """A window can be late once. The second try is no secret: the file `again` names it, and why."""
    if not (first := take(machine, *scene)):
        return None
    with (machine.results / "again").open("a", encoding="utf-8") as file:
        file.write(f"{first}\n")
    return take(machine, *scene)


def take_all(machine, language):
    """Every scene in this language, in the dark and in the light look."""
    words = LANGUAGES[language]
    machine.run(as_person(make_photos(words)))
    write(machine, words.list_name, words.list_text.encode())
    machine.run(as_person("mkdir -p ~/.local/state/dms"))
    write(machine, ".local/state/dms/notepad-session.json", one_tab(words))
    write(machine, words.plan_name, document([sheet(*page) for page in words.plan]))
    lost = []
    for look in ("dark", "light"):
        set_size(machine, SIZE)
        machine.run(f"{CALL} theme {look}")
        lost += [take_twice(machine, scene, words, f"{scene.__name__}-{look}-{language}") for scene in SCENES]
    machine.run(f"rm -r {HOME}/{words.list_name} {HOME}/{words.plan_name} {HOME}/{words.folder}")
    return [reason for reason in lost if reason]


def expect_pictures(machine, password):
    """All scenes in both languages. The missing ones are named in the file `missing`, and then the job is red."""
    make_samples(machine)
    # What the first window says about itself was seen, and is no part of these pictures.
    machine.run(as_person("mkdir -p ~/.local/state/beonux && touch ~/.local/state/beonux/pill-shown"))
    lost = []
    for language, words in LANGUAGES.items():
        machine.run(f"echo LANG={words.locale} > /etc/locale.conf")
        vm_times.restart(machine, f"the change to {language}")
        set_clock(machine)
        vm_times.sign_in(machine, password)
        lost += take_all(machine, language)
    (machine.results / "missing").write_text("".join(f"{reason}\n" for reason in lost), encoding="utf-8")
    if lost:
        raise Failure(f"{len(lost)} of {len(SCENES) * 2 * len(LANGUAGES)} pictures are missing:\n" + "\n".join(lost))
