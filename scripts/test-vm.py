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
from vm_ai import expect_dot_ai
from vm_desktop import (
    HELPER,
    close_welcome,
    expect_closed_files,
    expect_hidden_system,
    expect_one_clipboard,
    expect_open_store,
    expect_signed_out,
    expect_window_rules,
    leave_a_deaf_helper,
    show_a_window,
    version,
)
from vm_disc import disc
from vm_drivers import expect_drivers
from vm_failed import expect_failed_version, expect_no_crash, expect_stopped_desktop
from vm_handles import expect_handles
from vm_install import GERMAN, PASS, WRONG, expect_encrypted, expect_own_secrets, install, wait_for_question
from vm_installed_update import check_installed_rollback
from vm_keys import expect_keys
from vm_lock import expect_lock, expect_wake
from vm_machine import INTERFACE_LOG, PATIENCE, RENDER, Failure, Machine, silent_on
from vm_memory import report as report_memory
from vm_memory import wait_for_rest
from vm_names import expect_closed_network, expect_quiet_screen
from vm_offline import expect_local_container, expect_no_card
from vm_password import expect_fair_count
from vm_pictures import SIZE, expect_pictures
from vm_portals import expect_open_and_print
from vm_quantum import expect_quantum_safe
from vm_refusals import expect_named_block, expect_stop_without_disk
from vm_repair import leave_file, repair
from vm_screens import expect_editor, expect_screens
from vm_second import expect_only_our_updater, expect_owner_keys, expect_two_signatures, offer_signed
from vm_secure_boot import secure_boot
from vm_settings import expect_settings
from vm_shells import expect_shells
from vm_starts import five_starts
from vm_sticks import expect_sticks
from vm_store import store
from vm_versions import expect_choices, expect_full_esp

SLOT = {"usr": "8484680c-9521-48c6-9c11-b0720656f69e"}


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
    machine.run("test -e /var/lib/beonux/first-password")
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
    vm_times.choose_password(machine)


def sign_in_again(machine, password):
    """Sign out, and in with this password. The programs of the old session must be gone, with the store they opened."""
    # The window manager may be gone before it answers, so the end of the session decides.
    machine.try_run("systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host "
                    "niri msg action quit --skip-confirmation")
    expect_signed_out(machine)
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
    leave_a_deaf_helper(machine)
    sign_in_again(machine, "batterystaple")
    machine.run(f"rm -r {HELPER}")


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
    wait_for_rest(machine)
    report_memory(machine)
    # It reads the name of every file, and the kernel remembers them: 66 MB. So it comes after the measurement.
    expect_closed_files(machine)
    expect_only_our_updater(machine)
    # Nothing installs a new version by itself.
    machine.run(silent_on("systemctl list-timers --all --no-legend", "sysupdate"))
    # The shell sees the first app that a person installs.
    machine.run("cd /home/beonux/.local/share/flatpak/exports/share/applications && cd /var/lib/flatpak/exports/share/applications")
    # This disk is as the image was written, like a USB stick: the installer is among the apps.
    machine.run("test -f /home/beonux/.local/share/applications/org.beonux.Install.desktop")
    expect_closed_network(machine)
    expect_drivers(machine)
    expect_sticks(machine)
    expect_quantum_safe(machine)
    expect_fair_count(machine)
    expect_hidden_system(machine)
    expect_printing(machine)
    expect_owner_keys(machine)
    show_a_window(machine)
    expect_window_rules(machine)
    expect_one_clipboard(machine)
    expect_shells(machine)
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
    vm_times.first_login(machine)
    close_welcome(machine, "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host")


def case_handles(machine, _release):
    """Exercise both window handles, then connect a touchscreen and exercise them again."""
    machine.more = (*machine.more, "-device", "pcie-root-port,id=glass-port,chassis=1")
    first_desktop(machine)
    expect_handles(machine)


def case_wake(machine, _release):
    """Put a signed-in PC to sleep and check the locked session when its firmware wakes it."""
    machine.more = (*machine.more, "-global", "ICH9-LPC.disable_s3=0")
    first_desktop(machine)
    expect_wake(machine, "correcthorse")


def case_screens(machine, _release):
    """A second screen: the keys go across, and windows find their place again. All of it without a network, from the first start."""
    machine.screens, machine.network = 2, False
    first_desktop(machine)
    expect_no_card(machine)
    expect_local_container(machine)
    expect_screens(machine)
    expect_keys(machine)
    # It restarts the computer. The list of crashes outlives that.
    expect_dot_ai(machine, "correcthorse")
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
    expect_full_esp(machine, old)
    # What the button of the update window starts, after the password.
    machine.run("/usr/libexec/beonux-settings-helper version try", 600)
    vm_times.restart(machine, "an update")
    if version(machine) != release.version:
        raise Failure(f"Expected {release.version} to start, found {version(machine)}")
    expect_trial(machine, passes=True)
    machine.wait_for("the approval", "systemctl is-active systemd-bless-boot.service")
    if on_trial(machine):
        raise Failure("The boot check passed, but the update is still on trial")
    expect_choices(machine, old, release.version)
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
    """One changed block in the system is refused when it is read. Without its disk the system stops."""
    machine.start()
    table = json.loads(machine.run("sfdisk --json /dev/vda"))["partitiontable"]
    part = next(p for p in table["partitions"]
                if p["type"].lower() == SLOT["usr"] and p["name"] != "_empty")
    # A block well inside the compressed files, away from the superblock.
    block = 20000
    read = f"dd if=/dev/mapper/usr of=/dev/null bs=4096 skip={block} count=1 iflag=direct"
    machine.run(read)
    machine.power_off()
    expect_stop_without_disk(machine)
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


def case_install(machine, release, sector=4096):
    """Our installer, started from a USB stick, puts Beonux on an empty disk. It opens with the passphrase or the recovery key only."""
    key, of_key = install(machine, sector)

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
    vm_times.first_login(machine)
    machine.picture("installed-desktop")
    leave_file(machine)
    expect_trial(machine, passes=True)
    expect_encrypted(machine)
    machine.start(answer=lambda: open_with("recovery", key))
    machine.run("grep -qx keep /home/beonux/file")
    repair(machine, key)
    machine.start(answer=lambda: open_with("mended", PASS))
    machine.run("test $(grep -cx mended /home/beonux/mended) = 2")
    if release:
        check_installed_rollback(machine, release, lambda name: open_with(name, PASS))


# The questions of the test write ten lines a second. Without them, 800 lines go back some minutes.
LOG = ("journalctl -b -o short-monotonic --no-pager | grep -vE 'audit(\\[[0-9]+\\])?: |systemd-stdio-bridge|session-?[ 0-9c]|Session [0-9c]|"
       "run-[pu][0-9]' | tail -n 800; echo; ps -eo pid,ppid,user,etimes,stat,args --sort=pid | grep -v ' \\['")


def log_of(machine):
    """What the system itself says about a failure, or why it does not answer."""
    try:
        return machine.try_run(LOG)[1]
    except (Failure, OSError) as silent:
        return f"No answer: {silent}\n"


def keep_traces(machine, results):
    """Keep the journal and then a picture. A screen that cannot be read must not hide the failure itself."""
    (results / "journal.log").write_text(log_of(machine), encoding="utf-8")
    try:
        machine.screenshot("failure")
    except (Failure, OSError, RuntimeError) as blind:
        print(f"No picture of the failure: {blind}")


CASES = {name[5:]: case for name, case in list(globals().items()) if name.startswith("case_")} | {"starts": five_starts, "secureboot": secure_boot, "store": store, "disc": disc}
CASES["install-512"] = functools.partial(case_install, sector=512)


def main():
    """Run one case."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("image", type=Path, help="the disk image, unpacked")
    parser.add_argument("results", type=Path, help="where to keep the logs and screenshots")
    parser.add_argument("--next", type=Path, help="the folder that holds a newer build, for update, rollback, or the two-version installation test")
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
