"""An app from the store, as a person gets one on the first day: found, installed, opened, and in the launcher.

It needs Flathub, which is not ours, so a failure here stops no image."""
import time

from vm_machine import PATIENCE, Failure
from vm_preview import WINDOWS
from vm_times import SESSION, note, sign_in

PASSWORD = "correcthorse"
STORE = "io.github.kolunmi.Bazaar"
# Small, and with the runtime that most apps of Flathub share.
APP = "org.gnome.Calculator"
# On the same runtime, so little is left to load.
PAGE = "org.gnome.clocks"
MENU = "/var/lib/flatpak/exports/share/applications"
OPEN = "systemd-run --quiet --collect -p ExitType=cgroup --user --machine=beonux@.host gio launch"


def keep(machine, name, command):
    """Write down what the system says, for whoever reads the results."""
    said = machine.run(command)
    (machine.results / name).write_text(said + "\n", encoding="utf-8")
    return said


def open_entry(machine, entry, app):
    """Open an app by its menu entry, as the launcher does, and wait for its window."""
    # gio ends at once. Without ExitType the app would end with it.
    machine.run(f"{OPEN} {entry}")
    machine.wait_for(f"the window of {app}", f"{WINDOWS} | grep -q {app}", 60)


def store(machine, _release):
    """The person installs a calculator without a command, as far as a test can: the store's own window is a picture."""
    machine.start()
    machine.wait_for("the login screen", "systemctl is-active -q greetd")
    machine.wait_for("the end of the start", "systemctl is-system-running | grep -qE 'running|degraded'", 60)
    machine.run(f"echo beonux:{PASSWORD} | chpasswd")
    sign_in(machine, PASSWORD)
    machine.wait_for("the welcome", f"{WINDOWS} | grep -q Welcome", 30)
    machine.run(f"{SESSION} niri msg action close-window")
    shops = keep(machine, "store-remotes", f"{SESSION} flatpak remotes --columns=name,url,options")
    open_entry(machine, f"/usr/share/applications/{STORE}.desktop", STORE)
    # It reads the list of apps from Flathub first.
    time.sleep(30 * PATIENCE)
    machine.picture("store")
    if "flathub" not in shops:
        raise Failure("The store has no shop: Flathub is not set up")
    begin = time.monotonic()
    machine.run(f"{SESSION} flatpak install --noninteractive -y flathub {APP}", 900)
    note(machine, f"to install {APP} with everything it needs", begin)
    keep(machine, "store-apps", f"{SESSION} flatpak list --columns=application,version,size")
    open_entry(machine, f"{MENU}/{APP}.desktop", APP)
    machine.picture("store-app")
    machine.press("meta_l", "spc")
    time.sleep(2 * PATIENCE)
    for letter in "calcul":
        machine.press(letter)
    time.sleep(2 * PATIENCE)
    machine.picture("store-launcher")
    machine.press("esc")
    look_at_a_page(machine)


def look_at_a_page(machine):
    """The page of a second app in the store's own window, opened by a link as from a website. Nobody presses Install yet."""
    machine.run(f"{SESSION} xdg-open appstream://{PAGE}")
    time.sleep(10 * PATIENCE)
    machine.picture("store-page")
    for step in range(1, 4):
        machine.press("tab")
        machine.picture(f"store-page-{step}")
