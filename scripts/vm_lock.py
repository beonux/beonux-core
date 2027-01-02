"""Lock the screen with the keyboard, and open it again with the password and with nothing else."""
import time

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
SUSPEND = ("echo deep > /sys/power/mem_sleep && "
           "systemd-run --quiet --collect --on-active=2s --timer-property=AccuracySec=100ms "
           "--unit=beonux-test-suspend systemctl suspend")


def expect_wake(machine, password):
    """The same boot resumes, keeps the screen locked, and accepts the signed-in person's password."""
    if not machine.ask("query-current-machine")["wakeup-suspend-support"]:
        raise Failure("The virtual PC does not support waking from ACPI sleep")
    machine.run(OPEN)
    before = machine.run(BOOT_ID)
    machine.picture("before-sleep")
    machine.run(SUSPEND)
    deadline = time.monotonic() + 60 * PATIENCE
    while machine.ask("query-status")["status"] != "suspended":
        if time.monotonic() >= deadline:
            raise Failure("The guest did not enter ACPI S3")
        time.sleep(0.5)
    machine.ask("system_wakeup")
    woke = time.monotonic()
    for second in (1, 3, 5):
        time.sleep(max(0, woke + second - time.monotonic()))
        machine.screenshot(f"wake-{second}")
    machine.wait_for("the locked screen after waking", LOCKED, 30)
    after = machine.run(BOOT_ID)
    transcript = machine.run(SLEEP_LOG)
    (machine.results / "wake.log").write_text(
        f"Before sleep: {before}\nQEMU: suspended\nAfter wake: {after}\n{transcript}\n", encoding="utf-8")
    if not before or before != after:
        raise Failure("The guest started a new boot instead of resuming")
    machine.picture("wake-locked")
    machine.type(password)
    machine.wait_for("the resumed desktop", OPEN, 30)
    machine.picture("wake-unlocked")
