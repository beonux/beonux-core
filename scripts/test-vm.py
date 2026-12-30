"""Start a built image in QEMU and test what it promises: sign-in, update, rollback, tampering.

The image is tested exactly as it was built. QEMU hands the guest a systemd
credential that adds one unit, a root shell on a private virtual port, and the
cases talk to the system through that shell. Nothing on the disk provides it.
"""
import argparse
import base64
import functools
import hashlib
import http.server
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import vm_times
from vm_drivers import expect_drivers
from vm_failed import expect_failed_version, expect_no_crash, expect_stopped_desktop
from vm_install import GERMAN, PASS, WRONG, expect_encrypted, expect_own_secrets, install, wait_for_question
from vm_lock import expect_lock
from vm_machine import INTERFACE_LOG, PATIENCE, RENDER, Failure, Machine, silent_on
from vm_memory import report as report_memory
from vm_names import expect_closed_network, expect_quiet_screen
from vm_password import expect_fair_count
from vm_pictures import SIZE, expect_pictures
from vm_portals import expect_open_and_print
from vm_quantum import expect_quantum_safe
from vm_repair import repair
from vm_screens import expect_editor, expect_screens
from vm_second import expect_owner_keys, expect_two_signatures, offer_signed
from vm_secure_boot import secure_boot
from vm_settings import expect_settings
from vm_starts import five_starts
from vm_store import store

SLOT = {"usr": "8484680c-9521-48c6-9c11-b0720656f69e"}


def version(machine):
    """Return the version that is running."""
    return machine.run(". /usr/lib/os-release; echo $IMAGE_VERSION")


def leave_file(machine):
    """Put a file in the first account's home, to look for later."""
    machine.wait_for("the first account", "test -d /home/beonux && systemctl is-active -q beonux-create-account")
    machine.run("echo keep > /home/beonux/file && sync")


def expect_trial(machine, passes):
    """Check what the boot check decides about the running system.

    systemd runs it by itself only while an update is on trial. Starting it
    joins that run, or begins one on a system that is not on trial.
    """
    status, _ = machine.try_run("systemctl start beonux-health.service", 180)
    if (status == 0) != passes:
        raise Failure(f"The boot check ended with status {status}:\n" + machine.try_run(
            "systemctl --failed --no-legend; journalctl -b -o cat -u beonux-health.service -u greetd.service | tail -20; "
            f"grep -h ERROR {INTERFACE_LOG}")[1])


def on_trial(machine):
    """Tell whether the running version still has to prove itself: its boot entry carries a counter."""
    entry = machine.run(f"ls /efi/EFI/Linux /boot/EFI/Linux 2>/dev/null | grep _{version(machine)}")
    return "+" in entry


class Release:
    """A newer version, served to the guest the way a release page would."""

    def __init__(self, folder, work):
        self.work = work
        self.site = work / "site"
        self.site.mkdir()
        payloads = [p for p in folder.iterdir()
                    if re.search(r"\.(usr|usr-verity|usr-verity-sig)\.[0-9a-f]+\.raw\.zst$|\.efi$", p.name)]
        uki = next(p for p in payloads if p.suffix == ".efi")
        self.version = uki.stem.rsplit("_", 1)[1]
        for payload in payloads:
            (self.site / payload.name).symlink_to(payload.resolve())
        sums = "".join(f"{hashlib.file_digest(p.open('rb'), 'sha256').hexdigest()}  {p.name}\n" for p in payloads)
        (self.site / "SHA256SUMS").write_text(sums)
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(self.site))
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def sign(self, name):
        """Sign the list of files with a throwaway key and return the public key."""
        home = self.work / name
        home.mkdir(mode=0o700)
        # Dated yesterday: gpg ignores a key from the future, and the guest's clock can be a second behind.
        # The mark at the end stops that clock, or the key can be a second younger than the signature.
        yesterday = f"{int(time.time()) - 86400}!"
        gpg = ["gpg", "--homedir", str(home), "--batch", "--quiet", "--yes", "--faked-system-time", yesterday]
        subprocess.run([*gpg, "--passphrase", "", "--quick-gen-key", name, "ed25519", "sign"], check=True)
        subprocess.run([*gpg, "--detach-sign", "--output", str(self.site / "SHA256SUMS.gpg"),
                        str(self.site / "SHA256SUMS")], check=True)
        return subprocess.check_output([*gpg, "--export"])

    def offer(self, machine, key):
        """Point the guest's updater here, and make it trust one key."""
        address = f"http://10.0.2.2:{self.server.server_port}"
        machine.run("mkdir -p /etc/sysupdate.d && cp /usr/lib/sysupdate.d/*.transfer /etc/sysupdate.d/ && "
                    f"sed -i 's|^Path=https://.*|Path={address}|' /etc/sysupdate.d/*.transfer")
        machine.run(f"echo {base64.b64encode(key).decode()} | base64 -d > /etc/systemd/import-pubring.gpg")
        machine.wait_for("the network", f"curl -sf -o /dev/null {address}/SHA256SUMS")


def slots(machine):
    """Return the names of the two system partitions."""
    return sorted(machine.run(f"lsblk -rno PARTTYPE,PARTLABEL | sed -n 's/^{SLOT['usr']} //p'").split())


def expect_open_store(machine):
    """The password typed at sign-in has opened the store for saved passwords, once and for this account only."""
    login = "org.freedesktop.secrets /org/freedesktop/secrets/collection/login org.freedesktop.Secret.Collection"
    machine.wait_for("the store for saved passwords",
                     "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host "
                     f"busctl --user get-property {login} Locked | grep -qx 'b false'", 20)
    machine.run('test "$(pgrep -xc -f ".*gnome-keyring-daemon.*" -u beonux)" = 1')
    machine.run('! pgrep -f gnome-keyring-daemon -u greeter')


def expect_printing(machine):
    """An administrator can add a printer, nobody else can, and the network is listened to only while looking."""
    machine.run("runuser -u beonux -- lpadmin -p Check -E -v ipp://127.0.0.1:9/ipp/print </dev/null")
    machine.run("lpstat -v Check | grep -q ipp://127.0.0.1:9")
    machine.run("! runuser -u nobody -- lpadmin -x Check </dev/null && runuser -u beonux -- lpadmin -x Check </dev/null")
    rule = "nft list chain inet filter printers | grep -q accept"
    ask = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host systemctl --no-ask-password"
    machine.run(f"! {rule} && {ask} start beonux-find-printers.service && {rule}")
    machine.wait_for("the search for printers", "ss -Huln | grep -q :5353", 10)
    machine.run(f"{ask} stop beonux-find-printers.service && ! {rule} && ! systemctl is-failed beonux-find-printers.service")
    machine.run("! systemctl start avahi-daemon.service")
    expect_closed_network(machine)


def expect_hidden_system(machine):
    """Files must not offer the six system partitions, nor the /usr that is made of them, as disks to open."""
    # lsblk names /dev/mapper/usr under each of its two partitions, so every path is taken once.
    found = machine.run("for part in $(lsblk -rno PATH,PARTTYPENAME /dev/vda | grep /usr | cut -d' ' -f1 | sort -u); do "
                        "echo $part=$(udevadm info --query=property --property=UDISKS_IGNORE --value $part); done").split()
    shown = [part for part in found if not part.endswith("=1")]
    if shown or len(found) != 7:
        raise Failure(f"Files would show partitions of the system: {shown or found}")


def refuse(machine, answers, name):
    """Give answers at the login screen that must not open the desktop."""
    for answer in answers:
        machine.type(answer)
        time.sleep(4 * PATIENCE)
        machine.screenshot(name)
    time.sleep(4 * PATIENCE)
    if machine.try_run("pgrep -u beonux")[0] == 0:
        raise Failure(f"The desktop opened after: {name}")


def sign_in(machine):
    """The first sign-in: no questions before the login screen, and no desktop before a new password."""
    machine.start()
    machine.wait_for("the login screen", "systemctl is-active -q greetd")
    machine.run("test \"$(passwd -S beonux | cut -d' ' -f2,3)\" = 'P 1970-01-01' && passwd -S root | grep -q ' L '")
    machine.run("test ! -e /var/lib/AccountsService/icons/beonux")
    machine.run("for font in 'Beonux Display' 'Beonux Edition'; do fc-match -f '%{family}\\n' \"$font\" | grep -qx \"$font\"; done")
    expect_closed_network(machine)
    expect_trial(machine, passes=True)
    machine.picture("greeter")
    refuse(machine, ["wronghorse"], "wrong")
    refuse(machine, ["beonux", "beonux", "beonux"], "same-again")
    # The same password again leaves the question open. A person who gives up starts over.
    machine.run("systemctl restart greetd")
    machine.picture("greeter-again")
    refuse(machine, ["beonux"], "new-password")
    refuse(machine, ["abcdefg"], "too-short")
    expect_quiet_screen(machine)
    refuse(machine, ["correcthorse", "correcthouse"], "slip")
    # After a slip the screen asks for the new password again, not for the old one.
    choose_password(machine)


def choose_password(machine):
    """Give the new password twice, and wait for the desktop."""
    for answer in ("correcthorse", "correcthorse"):
        machine.type(answer)
        time.sleep(4 * PATIENCE)
    machine.wait_for("the desktop", "pgrep -u beonux -x makiniri && "
                     f"grep -l 'Configuration Loaded' {INTERFACE_LOG} | grep \"/$(id -u beonux)/\"", 90)
    machine.run("test \"$(passwd -S beonux | cut -d' ' -f3)\" != 1970-01-01")


def sign_in_again(machine, password):
    """Sign out, and in with this password. The programs of the old session must be gone, with the store they opened."""
    # The window manager may be gone before it answers, so the end of the session decides.
    machine.try_run("systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host "
                    "niri msg action quit --skip-confirmation")
    machine.wait_for("the end of the session", "! pgrep -u beonux")
    machine.picture("signed-out")
    vm_times.sign_in(machine, password)
    machine.run("pgrep -u beonux -x makiniri")
    expect_open_store(machine)


def keep_the_store(machine):
    """The store opens with the password the person chose, and follows it when they choose another."""
    expect_open_store(machine)
    sign_in_again(machine, "correcthorse")
    machine.run("! printf '%s\\n' correcthorse abcdefg abcdefg | "
                "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host passwd")
    machine.run("printf '%s\\n' correcthorse batterystaple batterystaple | "
                "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host passwd")
    sign_in_again(machine, "batterystaple")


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


def case_signin(machine, _release):
    """The image has one account with a public password, which opens nothing until a person replaces it."""
    if not RENDER:
        raise Failure("This needs a render node: sudo modprobe vgem, and access to /dev/dri/renderD*")
    sign_in(machine)
    time.sleep(5 * PATIENCE)
    machine.picture("desktop")
    # curl and Go programs read this file themselves.
    machine.run("grep -qx 'nameserver 127.0.0.53' /etc/resolv.conf")
    machine.run(silent_on("journalctl -b -q --no-pager -o cat _UID=$(id -u greeter)", "(beonux-seed-config|podman).*Failed"))
    # Without containers Podman does nothing. At sign-out it could keep the session open.
    machine.run(silent_on("journalctl -b -q --no-pager -o cat _UID=$(id -u beonux) | grep -v 'unmet condition'", "podman"))
    # GTK apps show our icons, and no X11 server runs.
    machine.run("test \"$(runuser -u beonux -- gsettings get org.gnome.desktop.interface icon-theme)\" = \"'beonux-dark'\"")
    machine.run("! pgrep -af '[x]wayland|[s]waybg|[a]rch-update'")
    report_memory(machine)
    # Whoever is signed in may look for updates. Ask from the account's own services, where the shell runs: a plain
    # runuser belongs to no session and is refused. Nothing is released yet, so other errors are fine.
    answer = machine.run("systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host "
                         "busctl call org.freedesktop.sysupdate1 /org/freedesktop/sysupdate1/target/host "
                         "org.freedesktop.sysupdate1.Target CheckNew 2>&1 || true")
    if re.search("denied|authentication", answer, re.IGNORECASE):
        raise Failure(f"Looking for updates needs a password: {answer}")
    # Nothing installs a new version by itself.
    machine.run(silent_on("systemctl list-timers --all --no-legend", "sysupdate"))
    # The shell sees the first app that a person installs.
    machine.run("cd /home/beonux/.local/share/flatpak/exports/share/applications && cd /var/lib/flatpak/exports/share/applications")
    # This disk is as the image was written, like a USB key: the installer is among the apps.
    machine.run("test -f /home/beonux/.local/share/applications/org.beonux.Install.desktop")
    expect_closed_network(machine)
    expect_drivers(machine)
    expect_quantum_safe(machine)
    expect_fair_count(machine)
    expect_hidden_system(machine)
    expect_printing(machine)
    expect_owner_keys(machine)
    show_a_window(machine)
    expect_settings(machine)
    expect_editor(machine)
    expect_open_and_print(machine)
    expect_closed_network(machine)
    keep_the_store(machine)
    time.sleep(2 * PATIENCE)
    expect_lock(machine, "batterystaple")
    vm_times.open_app(machine)
    expect_stopped_desktop(machine)
    expect_no_crash(machine)


def first_desktop(machine):
    """Start, choose a password and close the welcome."""
    if not RENDER:
        raise Failure("This needs a render node: sudo modprobe vgem, and access to /dev/dri/renderD*")
    machine.start()
    machine.wait_for("the login screen", "systemctl is-active -q greetd")
    machine.picture("greeter")
    machine.type("beonux")
    time.sleep(4 * PATIENCE)
    choose_password(machine)
    close_welcome(machine, "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host")


def case_screens(machine, _release):
    """A second screen beside the first one: the keys go across, and windows find their place again."""
    machine.screens = 2
    first_desktop(machine)
    expect_screens(machine)
    expect_no_crash(machine)


def case_pictures(machine, _release):
    """The pictures for the website, on a screen with many points. No other job waits for them."""
    machine.points = SIZE
    first_desktop(machine)
    expect_pictures(machine, "correcthorse")


def case_update(machine, release):
    """An update without both signatures of the trusted keys is refused; a signed one starts and stays."""
    machine.start()
    old = version(machine)
    leave_file(machine)
    expect_trial(machine, passes=True)
    if slots(machine) != ["_empty", f"usr_{old}"]:
        raise Failure(f"The second place for a system is not empty: {slots(machine)}")
    expect_two_signatures(machine, release, slots)
    # What the button of the update window starts, after the password.
    machine.run("/usr/libexec/beonux-settings-helper version try", 600)
    vm_times.restart(machine, "an update")
    if version(machine) != release.version:
        raise Failure(f"Expected {release.version} to start, found {version(machine)}")
    expect_trial(machine, passes=True)
    machine.wait_for("the approval", "systemctl is-active systemd-bless-boot.service")
    if on_trial(machine):
        raise Failure("The boot check passed, but the update is still on trial")
    # What the buttons Keep it and Go back of System Settings start.
    for way, expected, what, wrong in (
        ("keep", release.version, "a plain restart", "The update did not stay after it was kept"),
        ("back", old, "going back", "The version before did not come back when it was asked for")):
        machine.run(f"/usr/libexec/beonux-settings-helper version {way}", 60)
        vm_times.restart(machine, what)
        if version(machine) != expected:
            raise Failure(wrong)
    machine.run("grep -qx keep /home/beonux/file")


def break_login(machine, broken):
    """Make the login screen crash on one version only."""
    machine.run("mkdir -p /etc/systemd/system/greetd.service.d && printf '%s\\n' '[Service]' "
                f"'ExecStartPre=/usr/bin/bash -c \"! grep -q {broken} /usr/lib/os-release\"' "
                "> /etc/systemd/system/greetd.service.d/zz-test.conf")


def case_trial(machine, release):
    """The way people take: a broken version is tried in one start, and the old one is back at the next."""
    machine.start()
    old = version(machine)
    leave_file(machine)
    expect_trial(machine, passes=True)
    break_login(machine, release.version)
    offer_signed(machine, release)
    print(machine.run("beonux-update --try-once", 600))
    for expected, passes in ((release.version, False), (old, True), (old, True)):
        machine.restart()
        found = version(machine)
        if found != expected:
            raise Failure(f"Expected {expected} to start, found {found}")
        expect_trial(machine, passes=passes)
    expect_failed_version(machine, release.version)
    machine.run("grep -qx keep /home/beonux/file")


def case_rollback(machine, release):
    """An update whose login screen crashes is given up, and the old system returns with all files."""
    machine.start()
    old = version(machine)
    leave_file(machine)
    expect_trial(machine, passes=True)
    break_login(machine, release.version)
    offer_signed(machine, release)
    print(machine.run("beonux-upgrade apply", 600))
    for attempt in range(1, 4):
        machine.restart()
        if version(machine) != release.version:
            raise Failure(f"Attempt {attempt} of 3 started {version(machine)}")
        expect_trial(machine, passes=False)
        if not on_trial(machine):
            raise Failure("The broken update was approved")
        print(f"Attempt {attempt}: the broken update was not approved")
    machine.restart()
    if version(machine) != old:
        raise Failure(f"Expected {old} to return, found {version(machine)}")
    expect_trial(machine, passes=True)
    expect_failed_version(machine, release.version)
    machine.run("grep -qx keep /home/beonux/file")


def case_tamper(machine, _release):
    """One changed block in the system is refused when it is read."""
    machine.start()
    table = json.loads(machine.run("sfdisk --json /dev/vda"))["partitiontable"]
    part = next(p for p in table["partitions"]
                if p["type"].lower() == SLOT["usr"] and p["name"] != "_empty")
    # A block well inside the compressed files, away from the superblock.
    block = 20000
    read = f"dd if=/dev/mapper/usr of=/dev/null bs=4096 skip={block} count=1 iflag=direct"
    machine.run(read)
    machine.power_off()
    offset = part["start"] * table["sectorsize"] + block * 4096
    with machine.disk.open("r+b") as disk:
        disk.seek(offset)
        sector = disk.read(512)
        disk.seek(offset)
        disk.write(bytes(byte ^ 0xFF for byte in sector))
    # Without a serial line the journal is written down outside, also when the system never gives us a shell.
    machine.serial = False
    try:
        machine.start()
        status, output = machine.try_run(read)
    except Failure as stopped:
        status, output = None, f"the system did not start: {stopped}"
    if status == 0:
        raise Failure("A changed block was read as if nothing had happened")
    expect_named_block(machine, block, output)
    print(f"The changed block was refused: {output}")


def expect_named_block(machine, block, output):
    """The kernel itself named the changed block. A computer that fails for another reason proves nothing."""
    journal = machine.results / f"journal-{machine.starts}.log"
    for _ in range(10):
        if journal.is_file() and re.search(rf"verity: .*data block {block} is corrupted", journal.read_text(encoding="utf-8", errors="replace")):
            return
        time.sleep(1)
    raise Failure(f"The kernel refused no changed block, but this happened: {output}")


def case_install(machine, _release):
    """Our installer, started from a USB key, puts Beonux on an empty disk. It opens with the passphrase or the recovery key only."""
    key, of_key = install(machine)

    def open_with(name, *secrets, pause=0):
        """Type each secret when the start screen asks. The last one can take a person a while."""
        for number, secret in enumerate(secrets, 1):
            wait_for_question(machine, f"{name}-{number}")
            time.sleep(pause if number == len(secrets) else 0)
            machine.type(secret.translate(GERMAN))

    # Three wrong answers must not end the question, and neither must the 90 seconds that systemd gives a disk.
    machine.start(answer=lambda: open_with("passphrase", WRONG, WRONG, WRONG, PASS, pause=95))
    # The keyboard of the question is also the one of the installed system.
    machine.run("grep -qx XKBLAYOUT=de /etc/vconsole.conf")
    machine.run("test ! -e /etc/only-on-the-key")
    machine.run("grep -qx LANG=fr_FR.UTF-8 /etc/locale.conf && locale -a | grep -qix fr_FR.utf8")
    machine.run("echo LANG=en_GB.UTF-8 > /etc/locale.conf")
    expect_own_secrets(machine, of_key)
    # The first start makes the account, and the root shell is there before that.
    machine.wait_for("the first account", "systemctl is-active beonux-create-account && getent passwd beonux", 60)
    # Here the installer would find no other disk, and is not offered.
    # Nobody has replaced the public password yet, so a session of this account is refused. This opens none.
    machine.run("install -d -o beonux /run/first && setpriv --reuid=beonux --regid=beonux --init-groups "
                "env HOME=/run/first USER=beonux /usr/libexec/beonux-first-login")
    machine.run("test -d /run/first/.config && test ! -e /run/first/.local/share/applications/org.beonux.Install.desktop")
    leave_file(machine)
    expect_trial(machine, passes=True)
    expect_encrypted(machine)
    machine.start(answer=lambda: open_with("recovery", key))
    machine.run("grep -qx keep /home/beonux/file")
    repair(machine, key)
    machine.start(answer=lambda: open_with("mended", PASS))
    machine.run("test $(grep -cx mended /home/beonux/mended) = 2")


def log_of(machine):
    """What the system itself says about a failure, or why it does not answer."""
    try:
        return machine.try_run("journalctl -b -o short-monotonic --no-pager | tail -n 400")[1]
    except (Failure, OSError) as silent:
        return f"No answer: {silent}\n"


def keep_traces(machine, results):
    """Keep the journal and then a picture. A screen that cannot be read must not hide the failure itself."""
    (results / "journal.log").write_text(log_of(machine), encoding="utf-8")
    try:
        machine.screenshot("failure")
    except (Failure, OSError, RuntimeError) as blind:
        print(f"No picture of the failure: {blind}")


CASES = {name[5:]: case for name, case in list(globals().items()) if name.startswith("case_")} | {"starts": five_starts, "secureboot": secure_boot, "store": store}


def main():
    """Run one case."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("image", type=Path, help="the disk image, unpacked")
    parser.add_argument("results", type=Path, help="where to keep the logs and screenshots")
    parser.add_argument("--next", type=Path, help="the folder that holds a newer build, for update and rollback")
    args = parser.parse_args()
    if args.case in ("update", "rollback", "trial") and not args.next:
        parser.error(f"{args.case} needs --next")
    args.results.mkdir(parents=True, exist_ok=True)
    sys.stdout.reconfigure(line_buffering=True)
    begin = time.monotonic()
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR", "/var/tmp")) as tmp:
        machine = Machine(args.image.resolve(), Path(tmp), args.results.resolve())
        release = Release(args.next, Path(tmp)) if args.next else None
        try:
            CASES[args.case](machine, release)
        except (Failure, subprocess.SubprocessError) as failure:
            if machine.process and machine.process.poll() is None:
                keep_traces(machine, args.results)
            sys.exit(f"FAIL {args.case}: {failure}")
        finally:
            machine.close()
    print(f"PASS {args.case} in {time.monotonic() - begin:.0f}s, {machine.starts} start(s)")


if __name__ == "__main__":
    main()
