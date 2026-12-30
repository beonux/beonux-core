"""The desktop of a new account: its store for passwords, its files, and its first window."""
import json
import time

from vm_machine import PATIENCE, Failure, silent_on


def version(machine):
    """Return the version that is running."""
    return machine.run(". /usr/lib/os-release; echo $IMAGE_VERSION")


def expect_closed_files(machine):
    """Nobody but root changes a file of the system, whoever built it."""
    machine.run("found=$(find /etc /usr -xdev -type f,d -perm /022); echo \"$found\"; test -z \"$found\"")


def expect_open_store(machine):
    """The password typed at sign-in has opened the store for saved passwords, once and for this account only."""
    login = "org.freedesktop.secrets /org/freedesktop/secrets/collection/login org.freedesktop.Secret.Collection"
    machine.wait_for("the store for saved passwords",
                     "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host "
                     f"busctl --user get-property {login} Locked | grep -qx 'b false'", 20)
    machine.run('test "$(pgrep -xc -f ".*gnome-keyring-daemon.*" -u beonux)" = 1')
    machine.run('! pgrep -f gnome-keyring-daemon -u greeter')


def expect_hidden_system(machine):
    """Files must not offer the six system partitions, nor the /usr that is made of them, as disks to open."""
    # lsblk names /dev/mapper/usr under each of its two partitions, so every path is taken once.
    found = machine.run("for part in $(lsblk -rno PATH,PARTTYPENAME /dev/vda | grep /usr | cut -d' ' -f1 | sort -u); do "
                        "echo $part=$(udevadm info --query=property --property=UDISKS_IGNORE --value $part); done").split()
    shown = [part for part in found if not part.endswith("=1")]
    if shown or len(found) != 7:
        raise Failure(f"Files would show partitions of the system: {shown or found}")


def close_welcome(machine, ask):
    """Wait until the welcome is the only window, and close it."""
    machine.wait_for("the welcome", f"test \"$({ask} niri msg --json windows | grep -oE '\"title\":\"[^\"]*\"')\" = "
                     "'\"title\":\"Welcome\"'", 30)
    machine.run(f"for id in $({ask} niri msg --json windows | grep -oE '\"id\":[0-9]+' | cut -d: -f2); "
                f"do {ask} niri msg action close-window --id $id; done")
    machine.wait_for("the empty desktop", f"test \"$({ask} niri msg --json windows)\" = '[]'", 20)


def show_a_window(machine):
    """Open one window on the empty desktop and keep a picture and its size, for measure-desktop.py."""
    ask = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host"
    # A new account starts with the welcome open, and with nothing else.
    close_welcome(machine, ask)
    # It was seen, so it does not come back. What's New waits for the next version, and a test build is none.
    machine.wait_for("the note that it was seen", "cd /home/beonux/.config/dms && test -e .firstlaunch && "
                     f"test -e .changelog-{version(machine).partition('-')[0]}", 20)
    time.sleep(2 * PATIENCE)
    machine.picture("empty")
    # The place of the browser in the dock opens the welcome again, which has the button to install one.
    machine.run(f"{ask} $(sed -n 's/^Exec=//p' /usr/share/applications/org.beonux.Browser.desktop)")
    machine.wait_for("the welcome again", f"{ask} niri msg --json windows | grep -q '\"title\":\"Welcome\"'", 30)
    machine.run("systemd-run --quiet --collect --user --machine=beonux@.host beonux-terminal")
    machine.wait_for("the window", f"{ask} niri msg --json windows | grep -q org.beonux.Terminal", 30)
    # The welcome lies above all windows, so it goes for the first app that is opened.
    machine.wait_for("the end of the welcome", silent_on(f"{ask} niri msg --json windows", '"title":"Welcome"'), 20)
    machine.picture("window")
    windows = json.loads(machine.run(f"{ask} niri msg --json windows"))
    if len(windows) != 1:
        raise Failure(f"One window was opened, but the window manager has {len(windows)}")
    size = windows[0]["layout"]["window_size"]
    (machine.results / "window-size").write_text(f"{size[0]} {size[1]}\n", encoding="utf-8")
