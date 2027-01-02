"""Lock the screen with the keyboard, and open it again with the password and with nothing else."""
import time
from pathlib import Path

from vm_machine import PATIENCE, Failure
from vm_names import DESKTOP

LOCKED = f"{DESKTOP} lock isLocked | grep -qx true"
OPEN = f"{DESKTOP} lock isLocked | grep -qx false"


def expect_lock(machine, password):
    """The keys lock the screen, a wrong password leaves it locked, and the right one opens it."""
    machine.run(OPEN)
    machine.press("meta_l", "esc")
    machine.wait_for("the locked screen", LOCKED, 20)
    time.sleep(2 * PATIENCE)
    machine.picture("locked")
    machine.type("wrongpassword")
    # PAM waits about two seconds after a wrong password.
    time.sleep(5 * PATIENCE)
    machine.run(LOCKED)
    machine.picture("locked-wrong")
    machine.type(password)
    machine.wait_for("the desktop behind the lock", OPEN, 30)
    machine.picture("unlocked")


BOOT_ID = "cat /proc/sys/kernel/random/boot_id"
SLEEP_LOG = "journalctl -b -u systemd-suspend.service --no-pager -o short-monotonic"
POWER_TRACE = ("systemd-run --quiet --collect --unit=beonux-test-power-journal /bin/sh -c "
               "'exec journalctl -b -f -n 0 --no-pager -o short-monotonic >/dev/ttyS0'")
SUSPEND = ("echo deep > /sys/power/mem_sleep && "
           "systemd-run --quiet --collect --on-active=2s --timer-property=AccuracySec=100ms "
           "--unit=beonux-test-suspend systemctl suspend")


def diagnose_wake_display(machine):
    """Keep the original missing lock picture and compare the output after the seat is reactivated."""
    path = machine.results / "wake-display.log"
    try:
        status, text = machine.try_run(Path(__file__).with_name("vm-wake-seat.sh").read_text(), 30)
        path.write_text(f"Diagnostic exit: {status}\n{text}\n", encoding="utf-8")
        machine.screenshot("wake-after-seat")
    except (Failure, OSError) as error:
        with path.open("a", encoding="utf-8") as log:
            print(f"Display diagnostic: {error}", file=log)


def expect_wake(machine, password):
    """The same boot resumes, keeps the screen locked, and accepts the signed-in person's password."""
    if not machine.ask("query-current-machine")["wakeup-suspend-support"]:
        raise Failure("The virtual PC does not support waking from ACPI sleep")
    machine.run(OPEN)
    before = machine.run(BOOT_ID)
    machine.picture("before-sleep")
    trace = machine.results / "wake-states.log"
    trace.write_text(f"Before sleep: {before}\n", encoding="utf-8")
    machine.run(POWER_TRACE)
    machine.run(SUSPEND)
    deadline = time.monotonic() + 60 * PATIENCE
    while machine.ask("query-status")["status"] != "suspended":
        if time.monotonic() >= deadline:
            raise Failure("The guest did not enter ACPI S3")
        time.sleep(0.5)
    with trace.open("a", encoding="utf-8") as report:
        print("QEMU entered ACPI S3", file=report, flush=True)
        machine.ask("system_wakeup")
        print(f"QEMU after wake request: {machine.ask('query-status')['status']}", file=report)
    woke = time.monotonic()
    for second in (1, 3, 5):
        time.sleep(max(0, woke + second - time.monotonic()))
        machine.screenshot(f"wake-{second}")
    # A monitor may stay asleep until there is input. Shift types no password character.
    machine.press("shift")
    machine.reconnect_shell()
    machine.wait_for_shell(30)
    machine.wait_for("the locked screen after waking", f"timeout 5 {LOCKED}", 45)
    after = machine.run(BOOT_ID)
    transcript = machine.run(SLEEP_LOG)
    (machine.results / "wake.log").write_text(
        f"Before sleep: {before}\nQEMU: suspended\nAfter wake: {after}\n{transcript}\n", encoding="utf-8")
    if not before or before != after:
        raise Failure("The guest started a new boot instead of resuming")
    try:
        machine.picture("wake-locked")
    except Failure:
        diagnose_wake_display(machine)
        raise
    machine.type(password)
    machine.wait_for("the resumed desktop", OPEN, 30)
    machine.picture("wake-unlocked")
