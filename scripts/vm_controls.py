"""The control centre, which a person opens every day, in dark and in light."""
from vm_machine import Failure

CALL = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host dms ipc call"
# Ethernet, Do not disturb, Dark mode. The test computer has no Bluetooth, so Tab leaves out that tile.
STEPS = 3
# The answers of the last two of them.
STATE = f"{CALL} theme getMode; {CALL} notifications getDoNotDisturb"


def walk(machine):
    """Tab goes from tile to tile, and Space uses one. The pictures show the ring, and the file says what Space did."""
    before = machine.run(STATE).split()
    for step in range(1, STEPS + 1):
        machine.press("tab")
        machine.picture(f"controls-key-{step}")
    machine.press("spc")
    machine.picture("controls-key-used")
    after = machine.run(STATE).split()
    (machine.results / "controls-keys").write_text(f"After {STEPS} times Tab and one Space: {' '.join(before)} became {' '.join(after)}\n", encoding="utf-8")
    if len(before) != 2 or len(after) != 2 or before == after:
        raise Failure(f"Space changed nothing in the control centre: {before} became {after}")
    machine.run(f"{CALL} theme dark")


def expect_controls(machine):
    """Super, Alt and Space open it, Escape closes it, and both looks are kept as pictures."""
    for look in ("light", "dark"):
        machine.run(f"{CALL} theme {look}")
        machine.press("meta_l", "alt", "spc")
        machine.wait_for("the control centre", f"{CALL} control-center status | grep -qx visible", 15)
        machine.picture(f"controls-{look}")
        if look == "dark":
            walk(machine)
        machine.press("esc")
        machine.wait_for("the desktop without the control centre", f"{CALL} control-center status | grep -qx hidden", 15)
