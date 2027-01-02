"""Test System Settings on the running image: the app itself, and the helper that acts as administrator."""
import json
import shlex
import time

from vm_choices import expect_visible_choices
from vm_controls import expect_controls
from vm_machine import PATIENCE, Failure, silent_on
from vm_names import check_lookup_route, expect_private_weather, write_names
from vm_preview import changed, changed_above
from vm_sun import expect_sun

SESSION = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host"
APP = "beonux-system-settings"
# General asks GIO for the first MIME type in each row. The browser and mail app can be installed later.
DEFAULT_KINDS = ("x-scheme-handler/https", "x-scheme-handler/mailto", "image/png", "video/mp4", "audio/mpeg", "text/plain")
DEFAULT_TITLES = ("Web browser", "Mail app", "Picture viewer", "Video player", "Music player", "Text editor")
GIO_DEFAULTS = """import json, sys
from gi.repository import Gio
rows = {}
for kind in sys.argv[1:]:
    apps = Gio.AppInfo.get_all_for_type(kind)
    default = Gio.AppInfo.get_default_for_type(kind, False)
    rows[kind] = {
        "default": default.get_id() if default else None,
        "name": default.get_display_name() if default else None,
        "choices": [app.get_id() for app in apps],
        "selected": next((app.get_id() for app in apps if default and default.equal(app)), None),
    }
print(json.dumps(rows))
"""
# Record the original session before asking the portal a question or starting Settings again.
SETTINGS_STATE = (
    "ps -u beonux -o pid,ppid,stat,comm; "
    "journalctl -b -q --no-pager -o short-monotonic -n 250 _UID=$(id -u beonux); "
    f"{SESSION} niri msg --json windows; {SESSION} busctl --user list"
)
PORTAL_READ = (f"{SESSION} timeout 5 busctl --user call org.freedesktop.portal.Desktop "
               "/org/freedesktop/portal/desktop org.freedesktop.portal.Settings ReadAll as 1 org.gnome.desktop.interface")
HELPER = "/usr/libexec/beonux-settings-helper"
SHELL_SETTINGS = "/home/beonux/.config/dms/settings.json"
# Less than this part of the screen is a cursor that blinks, and nothing that a person was shown.
SEEN = 0.001
# And of the strip with the bar. The sign for what is offered takes about a fifth of it.
OFFERED = 0.05
# The bell of an alert, in thousandths of the screen.
BELL = (916, 97)
# Files on its own keys, and its old keys doing nothing: what the app writes for a changed shortcut.
SHORTCUTS = """binds {
    Mod+Alt+E hotkey-overlay-title=null { spawn "/usr/bin/true"; }
    Mod+Shift+F9 hotkey-overlay-title="Files" { spawn "nautilus" "--new-window"; }
}
"""
VPN = """[Interface]
PrivateKey = yAnz5TF+lXXJte14tji3zlMNq+hd2rYUIgJBgB3fBmk=
Address = 10.99.0.2/24
[Peer]
PublicKey = xTIBA5rboUvnH4htodjb6e697QjLERt1NAB4mZqp8Dg=
AllowedIPs = 0.0.0.0/0
Endpoint = 192.0.2.1:51820
"""


def photos(machine):
    """Take each photo of Beonux as the wallpaper, as the tiles of the page do, and then the standard pair again."""
    folder = "/usr/share/beonux/wallpapers"
    pairs = [(f"{name}-dark.jpg", f"{name}-light.jpg") for name in ("balloon", "peak", "peacock", "gold", "boat", "jetty")]
    for dark, light in [*pairs, ("beonux-dark.png", "beonux-light.png")]:
        machine.run(f"test -s {folder}/{dark} && test -s {folder}/{light}")
        said = machine.run(f"{SESSION} dms ipc call wallpaper setPair {folder}/{dark} {folder}/{light}")
        shown = machine.run(f"{SESSION} dms ipc call wallpaper get").strip()
        if not said.startswith("SUCCESS") or shown != f"{folder}/{dark}":
            raise Failure(f"The desktop shows {shown!r} and not {dark}: {said!r}")
        time.sleep(PATIENCE)
        machine.picture(f"wallpaper-{dark.partition('-')[0]}")


def windows(machine):
    """Return the windows that the window manager has."""
    return json.loads(machine.run(f"{SESSION} niri msg --json windows"))


def shapes(machine):
    """Return the size and column of each window. Where one stands on the screen is not said while all are shown."""
    layouts = [window["layout"] for window in windows(machine)]
    return [{key: value for key, value in layout.items() if key != "tile_pos_in_workspace_view"} for layout in layouts]


def screen(machine, *wishes):
    """Give the screen another size or scale. At first the window shows its narrow layout, without the list."""
    for wish in wishes:
        machine.run(f"{SESSION} niri msg output Virtual-1 {wish}")
    time.sleep(2 * PATIENCE)


def expect_overview(machine):
    """The welcome promises all windows at once on Super and Tab. No window changes for it."""
    is_open = lambda: json.loads(machine.run(f"{SESSION} niri msg --json overview-state"))["is_open"]
    before = shapes(machine)
    machine.press("meta_l", "tab")
    time.sleep(PATIENCE)
    machine.picture("overview")
    if not is_open() or shapes(machine) != before:
        raise Failure("Super and Tab did not show all windows, or changed them")
    machine.press("esc")
    time.sleep(PATIENCE)
    if is_open():
        raise Failure("Escape did not leave the overview")
    # Then the shell asks for soft glass behind its bar and dock.
    if machine.run(f"{SESSION} dms blur check").strip() != "supported":
        raise Failure("The window manager does not soften what lies behind the panels")
    expect_pill(machine)
    expect_desktop(machine)


def expect_desktop(machine):
    """A shortcut moves the windows aside and shows its own name for a second. Escape brings them back."""
    names = ("desktop-before", "shortcut-sign", "desktop", "desktop-after")
    machine.screenshot(names[0])
    machine.press("meta_l", "alt", "d")
    # Each key goes down a tenth of a second after the one before.
    time.sleep(0.5)
    machine.screenshot(names[1])
    time.sleep(3 * PATIENCE)
    machine.screenshot(names[2])
    machine.press("esc")
    time.sleep(PATIENCE)
    machine.screenshot(names[3])
    before, sign, desktop, after = ((machine.results / f"{name}.png").read_bytes() for name in names)
    aside = changed(before, desktop)
    if aside < SEEN or changed(before, after) > aside / 2:
        raise Failure("Super, Alt and D did not show the desktop, or Escape did not bring the windows back")
    if changed(sign, desktop) < SEEN:
        raise Failure("The shortcut that was used was not shown")


def expect_pill(machine):
    """What can be done with the window is offered while Super is held, and only then. It stands above the window and covers nothing of it."""
    shots = {}
    machine.picture("pill-before")
    # QEMU keeps the next key back for twice as long: once while this one is held, and once more after it.
    machine.press("meta_l", hold=4 * PATIENCE)
    # One picture, not two that are the same: by the second the key may be up.
    for name, wait in (("pill", 2), ("pill-after", 7)):
        time.sleep(wait * PATIENCE)
        machine.screenshot(name)
    for name in ("pill-before", "pill", "pill-after"):
        shots[name] = (machine.results / f"{name}.png").read_bytes()
    others = [shots["pill-before"], shots["pill-after"]]
    if min(changed_above(shots["pill"], other) for other in others) < OFFERED:
        raise Failure("Super was held and nothing was offered for the window")
    if max(changed(shots["pill"], other) for other in others) > SEEN:
        raise Failure("What is offered while Super is held lies over the window, or moved it")


def expect_files(machine):
    """The launcher finds a file by name, and only once a person lets Beonux read files."""
    machine.run(f"{SESSION} sh -c 'mkdir -p ~/Documents && echo tree > ~/Documents/walnut.txt'")
    asked = f"{SESSION} beonux-search --scope files --json --limit 20 -- walnut"
    if json.loads(machine.run(asked, 60))["files_allowed"]:
        raise Failure("Files are read before a person allows it")
    for word, allowed in (("files-closed", "false"), ("files-open", "true")):
        machine.run(f"{SESSION} beonux-assist policy --allow-read {allowed}")
        machine.run(f"{SESSION} dms ipc call spotlight openQuery walnut")
        time.sleep(2 * PATIENCE)
        machine.picture(word)
        machine.press("esc")
        time.sleep(PATIENCE)
    if not json.loads(machine.run(asked, 60))["results"]:
        raise Failure("A file was not found after it was allowed")
    machine.run(f"{SESSION} beonux-assist policy --allow-read false")


def expect_notepad(machine):
    """The notepad takes the first letter without a click, and keeps what was written."""
    machine.run(f"{SESSION} dms ipc call notepad open")
    time.sleep(2 * PATIENCE)
    for key in ("t", "e", "a"):
        machine.press(key)
    machine.picture("notepad")
    machine.wait_for("the letters in the notepad", "grep -qx tea /home/beonux/.local/state/dms/notepad-files/*.txt", 15)
    machine.run(f"{SESSION} dms ipc call notepad close")


def expect_help(machine):
    """Without the model, the assistant answers how Beonux is used. The model once invented an app drawer and an App Store."""
    found = machine.run(f"{SESSION} dms ipc call plugins list")
    if "beonuxAI [loaded]" not in found:
        raise Failure(f"The launcher cannot ask the assistant: {found}")
    for question, right in (("How do I open an app?", "Super+Space"), ("How do I lock the screen?", "Super+Escape"),
                            ("How do I close a window?", "Super+Q"), ("How do I install an app?", "Bazaar"),
                            ("How do I update Beonux?", "Software Update")):
        answer = json.loads(machine.run(f"{SESSION} beonux-assist ask --json '{question}'"))
        if answer["source"] != "help" or right not in answer["answer"]:
            raise Failure(f"{question} {answer}")


def open_page(machine, page):
    """The desktop opens the app on a page. Without a window, the failure says who did not answer."""
    told = machine.run(f"{SESSION} dms ipc call settings openWith {page}")
    try:
        machine.wait_for("System Settings", f"{SESSION} niri msg --json windows | grep -q org.beonux.Settings", 30)
    except Failure as missing:
        report = machine.results / "settings-startup.log"
        with report.open("w", encoding="utf-8") as out:
            print(f"{missing}\nThe desktop answered: {told!r}", file=out, flush=True)
            try:
                machine.screenshot("settings-missing")
                print(machine.try_run(SETTINGS_STATE)[1], file=out, flush=True)
                status, answer = machine.try_run(PORTAL_READ)
                print(f"Portal ReadAll exit {status}: {answer[:200]}", file=out, flush=True)
                status, answer = machine.try_run(f"{SESSION} timeout 10 {APP} {shlex.quote(page)}")
                print(f"Direct launch exit {status}: {answer}", file=out)
            except (Failure, OSError, RuntimeError) as error:
                print(f"Stopped collecting session evidence: {error}", file=out)
        raise Failure(report.read_text(encoding="utf-8").rstrip()) from None


def expect_defaults(machine):
    """Keep what the signed-in person's chooser can select, including the rows with no installed handler."""
    command = f"{SESSION} python3 -c {shlex.quote(GIO_DEFAULTS)} {' '.join(DEFAULT_KINDS)}"
    rows = json.loads(machine.run(command))
    (machine.results / "settings-default-apps.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    missing = []
    for kind in DEFAULT_KINDS:
        row = rows[kind]
        if row["selected"]:
            continue
        if kind.startswith("x-scheme-handler/") and not row["choices"] and not row["default"]:
            continue
        missing.append(f"{kind}: default {row['default']}, choices {row['choices']}")
    if missing:
        raise Failure("Settings cannot select a default app for " + "; ".join(missing))
    return {title: rows[kind]["name"] or "No app is installed" for title, kind in zip(DEFAULT_TITLES, DEFAULT_KINDS, strict=True)}


def expect_app(machine):
    """Every setting has a control, the launcher gets the list, and a place in the shell opens its page."""
    for word in ("pages", "size"):
        (machine.results / f"settings-{word}").write_text(machine.run(f"{APP} {word}") + "\n", encoding="utf-8")
    found = json.loads(machine.run(f"{APP} catalogue"))
    if len(found) < 100:
        raise Failure(f"The launcher would find only {len(found)} settings")
    told = machine.run(f"{SESSION} dms ipc call settings values clockFormat,appearance,weatherPlace")
    if json.loads(told or "{}") != {"clockFormat": "auto", "appearance": "dark", "weatherPlace": "London"}:
        raise Failure(f"The desktop does not tell the values of its settings: {told!r}")
    # Apps follow the size of text, there and back. gsettings writes 1.15 as 1.1499999999999999, and 1.25 as it is.
    for size in ("1.25", "1"):
        machine.run(f"{SESSION} dms ipc call settings set fontScale {size}")
        machine.wait_for("the size of text in apps",
                         f"{SESSION} gsettings get org.gnome.desktop.interface text-scaling-factor | grep -qE '^{size}([.]0)?$'", 15)
    machine.run(f"{SESSION} {APP} check", 60)
    before = len(windows(machine))
    open_page(machine, "wallpaper_folders")
    machine.picture("settings")
    photos(machine)
    # It keeps one window, also when it is asked for another page.
    machine.run(f"{SESSION} dms ipc call settings openWith users")
    machine.picture("settings-users")
    # The list of everybody whose work is in Beonux. The check above has read every licence in it.
    machine.run(f"{SESSION} {APP} about Attributions")
    machine.picture("settings-about")
    machine.press("ret")
    time.sleep(2 * PATIENCE)
    machine.picture("settings-attributions")
    if (machine.results / "settings-about.png").read_bytes() == (machine.results / "settings-attributions.png").read_bytes():
        raise Failure("Return did not open the list of everybody whose work is in Beonux")
    # Such a screen of 15 inches draws everything half as large again, and the bar must stay whole.
    screen(machine, "mode 1920x1080", "scale 1.5")
    machine.picture("scaled")
    screen(machine, "scale 1")
    machine.picture("settings-wide")
    expect_sun(machine)
    machine.run(f"{SESSION} dms ipc call theme light")
    time.sleep(2 * PATIENCE)
    machine.picture("settings-light")
    machine.run(f"{SESSION} dms ipc call theme dark")
    own = [window for window in windows(machine) if window["app_id"] == "org.beonux.Settings"]
    if len(own) != 1 or len(windows(machine)) != before + 1:
        raise Failure(f"System Settings has {len(own)} windows")
    expect_overview(machine)
    expect_files(machine)
    expect_notepad(machine)
    expect_help(machine)
    # The window manager gives it 0.618 of the screen, and the app asks for 1.618 times its height. On this
    # screen both come to 1165 and a part, which one may round up and the other down.
    wide = machine.run(f"{APP} size").split()[0]
    if abs(own[0]["layout"]["window_size"][0] - int(wide)) > 1:
        raise Failure(f"System Settings should be {wide} wide on a wide screen: {own[0]['layout']}")
    machine.run(f"{SESSION} {APP} general 'Text editor'")
    expect_visible_choices(machine, own[0]["pid"], expect_defaults(machine))
    machine.run(f"{SESSION} niri msg action close-window --id {own[0]['id']}")
    screen(machine, "scale auto", "mode auto")


def expect_shortcuts(machine):
    """The window manager accepts a changed shortcut, together with everything else that it reads."""
    folder = "/home/beonux/.config/niri"
    machine.run(f"runuser -u beonux -- mkdir -p {folder}/beonux && "
                f"runuser -u beonux -- tee {folder}/beonux/shortcuts.kdl >/dev/null <<'EOF'\n{SHORTCUTS}EOF")
    unknown = machine.run(f"runuser -u beonux -- niri validate -c {folder}/config.kdl").strip()
    if unknown:
        raise Failure(f"The window manager does not know this, so a key does nothing:\n{unknown}")
    machine.run(f"grep -q beonux/shortcuts.kdl {folder}/config.kdl && rm {folder}/beonux/shortcuts.kdl")


def expect_people(machine):
    """An administrator can add and remove people. A new person must choose a password of their own."""
    machine.run(f"printf welcome1 | {HELPER} people add dora 'Dora Test' person", 60)
    machine.run("passwd -S dora | grep -q 1970-01-01 && test -d /home/dora")
    machine.run(silent_on("id -nG dora", "wheel"))
    # Everybody can join a Wi-Fi network, and only an administrator is offered the installer.
    machine.run("runuser -u dora -- busctl call net.connman.iwd / org.freedesktop.DBus.ObjectManager GetManagedObjects")
    machine.run("runuser -u dora -- env HOME=/home/dora USER=dora /usr/libexec/beonux-first-login")
    machine.run("test -d /home/dora/.config && test ! -e /home/dora/.local/share/applications/org.beonux.Install.desktop")
    machine.run(f"printf welcome1 | {HELPER} administrator add nadia 'Nadia Test'", 60)
    machine.run("id -nG nadia | grep -qw wheel")
    machine.run(f"! printf welcome1 | {HELPER} people add ../x Bad person")
    machine.run(f"{HELPER} people-remove dora erase && {HELPER} people-remove nadia erase", 60)
    machine.run("! getent passwd dora && ! getent passwd nadia && ! test -e /home/dora && ! test -e /home/nadia")
    # Nobody may do this without the password of an administrator, and each change asks for it again.
    machine.run("pkaction --verbose --action-id org.beonux.settings.people | grep -q 'implicit active: *auth_admin$'")
    machine.run(f"! runuser -u nobody -- pkexec --disable-internal-agent {HELPER} people add eve Eve administrator")
    machine.run("! getent passwd eve")


def expect_vpn(machine):
    """A VPN from a file connects, takes all traffic but its own, and leaves nothing behind."""
    machine.run(f"{HELPER} vpn add 'Test office' >/dev/null <<'EOF'\n{VPN}EOF")
    machine.run(f"{HELPER} vpn-switch vpn-testoffice up")
    machine.wait_for("the VPN", "ip route get 1.1.1.1 | grep -q 'dev vpn-testoffice'", 15)
    machine.run(silent_on("ip route get 1.1.1.1 mark 36591", "vpn-testoffice"))
    machine.run(f"{HELPER} vpn-off vpn-testoffice && {HELPER} vpn remove vpn-testoffice")
    machine.wait_for("the end of the VPN", "! test -e /sys/class/net/vpn-testoffice", 5 * PATIENCE)
    machine.run("left=$(find /etc/systemd/network -name '*beonux-vpn*') && test -z \"$left\"")


def expect_names(machine):
    """The network looks up names. With private lookups on, Cloudflare does, encrypted; off again, nothing is left.

    The privacy text says that no service asks the internet where the computer is.
    """
    machine.run("! pacman -Q geoclue 2>/dev/null")
    machine.run(silent_on("busctl list --activatable", "[Gg]eo[Cc]lue"))
    shipped = silent_on("resolvectl status", "1[.]1[.]1[.]1|1[.]0[.]0[.]1|9[.]9[.]9[.]9|Fallback")
    machine.run(shipped)
    check_lookup_route(machine, "before")
    machine.run(f"{HELPER} names private")
    machine.run("resolvectl dns | grep '^Global:' | grep -q '1.1.1.1#cloudflare-dns.com'")
    machine.run("resolvectl domain | grep -q '^Global:.*~[.]' && resolvectl dnsovertls | grep -q '^Global: yes'")
    check_lookup_route(machine, "private")
    machine.run(f"{HELPER} names network && test ! -e /etc/systemd/resolved.conf.d/20-beonux-private.conf")
    machine.run(shipped)
    check_lookup_route(machine, "after")
    machine.run("pkaction --verbose --action-id org.beonux.settings.names | grep -q 'implicit active: *auth_admin_keep'")


def expect_keyboard(machine):
    """A layout chosen in System Settings is the one of the sign-in screen too, and counts at once.

    The installer needs this for the passphrase, which the disk hears next.
    """
    machine.run("cp -a /etc/vconsole.conf /run/vconsole.conf")
    machine.run(f"! {HELPER} keyboard german && {HELPER} keyboard ru && grep -qx XKBLAYOUT=us,ru /etc/vconsole.conf")
    machine.run(f"{HELPER} keyboard de && grep -qx XKBLAYOUT=de /etc/vconsole.conf")
    machine.run("systemd-run --quiet --collect --user --machine=beonux@.host "
                "beonux-terminal --class org.beonux.Terminal.Typed -e sh -c 'read -r keys; echo \"$keys\" > ~/typed'")
    machine.wait_for("the window for the keys", f"{SESSION} niri msg --json windows | grep -q '\"org.beonux.Terminal.Typed\"'", 30)
    time.sleep(2 * PATIENCE)
    for key in ("y", "z", "ret"):
        machine.press(key)
    machine.wait_for("the letters of a German keyboard", "grep -qx zy /home/beonux/typed", 15)
    machine.run("cp -a /run/vconsole.conf /etc/vconsole.conf && rm /run/vconsole.conf /home/beonux/typed")


def expect_sharing(machine):
    """A call may show a screen or one window. The person chooses in the launcher, where a window comes before everything."""
    asked = (f"{SESSION} busctl --user get-property org.freedesktop.portal.Desktop /org/freedesktop/portal/desktop "
             "org.freedesktop.portal.ScreenCast AvailableSourceTypes")
    machine.wait_for("the offer of screens and windows to share", f"{asked} | grep -qx 'u 3'", 30)
    machine.run("test -x \"$(sed -n 's/^chooser_cmd=//p' /etc/xdg/xdg-desktop-portal-wlr/config)\"")
    session = f"{SESSION} sh -c"
    machine.run(f"{session} 'printf \"Monitor: Virtual-1 Test\\nWindow: Walnut (1)\\n\" | /usr/libexec/beonux-share-choice > ~/shared' "
                ">/dev/null 2>&1 &")
    time.sleep(3 * PATIENCE)
    machine.picture("share")
    machine.press("ret")
    machine.wait_for("the choice", "grep -qx 'Window: Walnut (1)' /home/beonux/shared", 15)
    machine.run("rm /home/beonux/shared")


def alerts(machine):
    """The app and the title of each alert since the first sign-in. The desktop writes them down a moment later."""
    kept = json.loads(machine.run("cat /home/beonux/.cache/dms/notification_history.json 2>/dev/null || echo '{}'"))
    return [f"{alert['appName']}: {alert['summary']}" for alert in kept.get("notifications", [])]


def expect_calm(machine):
    """Nothing asked for attention since the first sign-in. An alert is shown and kept, and one click keeps its app quiet."""
    if alerts(machine):
        raise Failure(f"A new system interrupts the person: {alerts(machine)}")
    kept = "/home/beonux/.cache/dms/notification_history.json"
    say = (f"{SESSION} gdbus call --session --dest org.freedesktop.Notifications --object-path /org/freedesktop/Notifications "
           "--method org.freedesktop.Notifications.Notify Chat 0 '' '{}' 'Is anybody there?' '[]' '{{}}' 20000")
    machine.run(say.format("A test"))
    machine.picture("alert")
    machine.wait_for("the alert among those that were kept", f"grep -q 'A test' {kept}", 15)
    machine.click(*BELL)
    machine.wait_for("the rule that keeps the app quiet", f"grep -A 12 notificationRules {SHELL_SETTINGS} | grep -q mute", 15)
    machine.run(say.format("Another one"))
    machine.wait_for("the quiet alert among those that were kept", f"grep -q 'Another one' {kept}", 15)
    machine.picture("alert-quiet")


def expect_settings(machine):
    """Everything above, one after the other, and which names the system looks up while the desktop is used."""
    expect_app(machine)
    expect_private_weather(machine)
    write_names(machine)
    for check in (expect_controls, expect_shortcuts, expect_people, expect_vpn, expect_names, expect_keyboard, expect_sharing, expect_calm):
        check(machine)
