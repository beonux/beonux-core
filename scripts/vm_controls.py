"""The control centre, which a person opens every day, in dark and in light."""

CALL = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host dms ipc call"
# Ethernet, Bluetooth, Do not disturb, Dark mode: the tiles in the order in which they stand.
STEPS = 4


def walk(machine):
    """Tab goes from tile to tile, and Space uses one. The pictures show the ring, and the file says what Space did."""
    for step in range(1, STEPS + 1):
        machine.press("tab")
        machine.picture(f"controls-key-{step}")
    machine.press("spc")
    machine.picture("controls-key-used")
    said = machine.run(f"{CALL} theme getMode; {CALL} notifications getDoNotDisturb")
    (machine.results / "controls-keys").write_text(f"After {STEPS} times Tab and one Space: {' '.join(said.split())}\n", encoding="utf-8")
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
