"""The control centre, which a person opens every day, in dark and in light."""

CALL = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host dms ipc call"


def expect_controls(machine):
    """Super, Alt and Space open it, Escape closes it, and both looks are kept as pictures."""
    for look in ("light", "dark"):
        machine.run(f"{CALL} theme {look}")
        machine.press("meta_l", "alt", "spc")
        machine.wait_for("the control centre", f"{CALL} control-center status | grep -qx visible", 15)
        machine.picture(f"controls-{look}")
        machine.press("esc")
        machine.wait_for("the desktop without the control centre", f"{CALL} control-center status | grep -qx hidden", 15)
