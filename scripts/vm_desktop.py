"""The desktop of a new account: its store for passwords, its files, and its first window."""
import json
import shlex
import time

from vm_machine import PATIENCE, Failure, silent_on

# Where a person may change the helper that passes the buttons of Bluetooth headphones to the players.
HELPER = "/home/beonux/.config/systemd/user/mpris-proxy.service.d"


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


def pill_command(ask):
    """Read the action menu that the compositor reports when a client subscribes."""
    # What is so now is the start of the news.
    listen = ("import os,socket; way=socket.socket(socket.AF_UNIX); way.settimeout(5); way.connect(os.environ['NIRI_SOCKET']); "
              "way.sendall(b'\"EventStream\"\\n'); print(next(line for line in way.makefile() if 'BeonuxPillChanged' in line))")
    return f"{ask} python3 -c {shlex.quote(listen)}"


def expect_first_pill(machine, ask):
    """The first window of a person says by itself what can be done with it. That ends when they type."""
    pill = pill_command(ask)
    machine.wait_for("what can be done with the first window", f"{pill} | grep -q '\"window\":'", 10)
    machine.picture("first-pill")
    # Nothing is written, so this takes nothing away.
    machine.press("backspace")
    machine.wait_for("the end of the first pill", f"{pill} | grep -q '\"pill\":null'", 10)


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
    expect_first_pill(machine, ask)
    machine.picture("window")
    windows = json.loads(machine.run(f"{ask} niri msg --json windows"))
    if len(windows) != 1:
        raise Failure(f"One window was opened, but the window manager has {len(windows)}")
    size = windows[0]["layout"]["window_size"]
    (machine.results / "window-size").write_text(f"{size[0]} {size[1]}\n", encoding="utf-8")


def expect_window_rules(machine):
    """What a shared screen leaves out, and the colours of windows, are in the files that the window manager reads."""
    for name, words in (("private", 'title="^Authentication$"'), ("private", "dms:notification-popup"), ("private", "block-out-from"), ("colors", "shadow { on;")):
        machine.run(f"grep -qF '{words}' /home/beonux/.config/niri/dms/{name}.kdl")


def expect_one_clipboard(machine):
    """The desktop keeps what was copied, and nothing beside it does. A second store would keep what a person deletes."""
    machine.run("! pgrep -u beonux -af 'wl-paste.*--watch|[c]liphist'")


def expect_signed_out(machine):
    """No program of the person runs after signing out. The failure names those that do, and what holds them."""
    try:
        machine.wait_for("the end of the session", "! pgrep -u beonux")
    except Failure as open_still:
        held = machine.try_run("loginctl list-sessions --no-legend; loginctl user-status beonux --no-pager -n 0; "
                               "ps -u beonux -o pid,ppid,lstart,args")[1]
        raise Failure(f"{open_still}\n{held}") from None


def leave_a_deaf_helper(machine):
    """The helper for the buttons of headphones does not end when it is told to, as the real one does now and then."""
    ask = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host"
    deaf = '[Service]\\nExecStart=\\nExecStart=/bin/sh -c "trap : TERM; while :; do sleep 1; done"\\n'
    machine.run(f"{ask} mkdir -p {HELPER}")
    machine.run(f"printf '{deaf}' | {ask} tee {HELPER}/deaf.conf >/dev/null")
    machine.run(f"{ask} systemctl --user daemon-reload && {ask} systemctl --user restart mpris-proxy.service")
    machine.run(f"{ask} systemctl --user is-active mpris-proxy.service")
