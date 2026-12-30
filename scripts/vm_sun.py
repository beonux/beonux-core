"""Light by day and dark at night: the desktop asks the sun of a place, and changes with it."""
import time

from vm_names import DESKTOP

SET = f"{DESKTOP} settings set"


def noon_is_at(seconds):
    """Return the longitude at which the sun stands highest at this time, to about four degrees."""
    return round(180 - seconds % 86400 / 240)


def expect_sun(machine):
    """Where it is noon now the desktop is light, and on the other side of the world it is dark."""
    noon = noon_is_at(time.time())
    night = noon - 180 if noon > 0 else noon + 180
    machine.run(f"{SET} appearance sun")
    for place, longitude, look in (("Noon", noon, "light"), ("Midnight", night, "dark")):
        # On the equator day and night have the same length all year.
        machine.run(f"{SET} weatherPlace '0.1,{longitude},{place}'")
        machine.wait_for(f"the {look} look where it is {place.lower()}", f"{DESKTOP} theme getMode | grep -qx {look}", 20)
        machine.picture(f"sun-{place.lower()}")
    # A choice of a person ends it.
    machine.run(f"{SET} appearance dark")
    machine.run(f"{DESKTOP} settings values appearance | grep -q dark")
    machine.run(f"{SET} weatherPlace '51.5074,-0.1278,London'")
