"""Lock the screen with the keyboard, and open it again with the password and with nothing else."""
import time

from vm_machine import PATIENCE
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
