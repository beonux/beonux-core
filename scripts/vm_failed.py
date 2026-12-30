"""Test what a person hears of a fault: a version that did not start well, and a desktop that keeps stopping. And that no program crashed."""
import time

from vm_machine import PATIENCE, Failure, silent_on

NOTE = "/var/lib/beonux/failed-version"
SYSUPDATE = "/usr/lib/systemd/systemd-sysupdate check-new"
SERVICE = "systemctl --user --machine=beonux@.host"
SESSION = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host"
WINDOW = f"{SESSION} niri msg --json windows | grep -q org.beonux.DesktopStopped"
NO_WINDOW = silent_on(f"{SESSION} niri msg --json windows", "org.beonux.DesktopStopped")
# systemd gives up after five starts in two minutes.
STOPS = 7


def expect_failed_version(machine, version):
    """The computer went back by itself. It names the version that failed, and does not offer it again."""
    noted = machine.run(f"cat {NOTE}")
    if noted.split("\n")[0] != version or len(noted.split("\n")) < 2:
        raise Failure(f"{version} failed its trial, and the note says: {noted}")
    print(f"The note of the version that failed: {noted}")
    if f"Version {version} did not start well" not in machine.run("LC_ALL=C.UTF-8 beonux-update </dev/null"):
        raise Failure("The update window does not name the version that failed")
    # As long as its files are here, systemd has nothing new. Without them it finds the version again, and we say no.
    machine.run(f"rm $(ls /efi/EFI/Linux/*_{version}+*.efi)")
    machine.wait_for("systemd to offer that version again", f"{SYSUPDATE} | grep -qxF {version}")
    said = machine.run("beonux-upgrade check")
    if f"Version {version} did not pass" not in said or "not offered again" not in said:
        raise Failure(f"The version that failed is offered again: {said}")


def expect_no_crash(machine):
    """Nobody may notice when a program crashes and is started again, so ask the list that systemd keeps."""
    # With a crash the answer holds the list, and what each program said last: its name alone does not tell the cause.
    said = "for pid in $(coredumpctl --no-legend -F COREDUMP_PID); do journalctl -b --no-pager -o cat _PID=$pid | tail -20; done"
    machine.run(f"command -v coredumpctl >/dev/null && {{ ! coredumpctl --no-pager --no-legend list 2>/dev/null || {{ {said}; false; }}; }}")
    # An empty list says something only when a crash would be in it. So one program crashes on purpose, after the others were looked for.
    crashed = machine.run("exec 2>/dev/null; sleep 60 >/dev/null & kill -s SEGV $!; echo $!")
    machine.wait_for("a crash in the list", f"coredumpctl --no-pager --no-legend list {crashed}", 20)


def expect_stopped_desktop(machine):
    """A desktop that stops again and again is given up, a window says so, and its button brings it back."""
    for _ in range(STOPS):
        if machine.run(f"{SERVICE} show -p ActiveState --value dms.service") == "failed":
            break
        # As long as systemd starts it again, nobody says that it has given up.
        machine.run(NO_WINDOW)
        # Between two starts there is nothing to stop.
        machine.try_run(f"{SERVICE} kill --signal=KILL dms.service")
        time.sleep(4 * PATIENCE)
    else:
        raise Failure("The desktop is started again without end")
    machine.wait_for("the window that says so", WINDOW, 20)
    time.sleep(2 * PATIENCE)
    machine.picture("desktop-stopped", least=15_000)
    machine.press("ret")
    machine.wait_for("the desktop", f"{SERVICE} is-active -q dms.service", 30)
    machine.wait_for("the end of the window", NO_WINDOW, 10)
