"""Which names the running image looks up: everything that Beonux could speak to on its own, seen from inside."""
import json

from vm_machine import Failure

DESKTOP = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host dms ipc call"
WEATHER = "api.open-meteo.com"
# They turn a place into a name, or an address on the internet into a place.
TELL_A_PLACE = ("nominatim.openstreetmap.org", "photon.komoot.io", "api.bigdatacloud.net", "geocoding-api.open-meteo.com",
                "api.beacondb.net", "ipapi.co", "ip-api.com", "ipinfo.io")

LISTEN = "/run/beonux-names-asked"
# Asked by the test itself. An empty list says something only when this name was heard.
OWN = "listening.example.org"


def expect_closed_network(machine):
    """Only systemd-resolved, which answers this computer's own programs, may listen."""
    ports = machine.run("ss -Htulnp | grep -vE ' 127[.]0[.]0[.]5[34](%lo)?:53 ' || true")
    if ports:
        raise Failure(f"Something listens on the network:\n{ports}")


def expect_quiet_screen(machine):
    """The sign-in screen asks no service for anything: nobody has switched anything on yet."""
    names = names_in(machine.run("resolvectl show-cache --json=short"))
    if asked := sorted(set(names) & {WEATHER, *TELL_A_PLACE}):
        raise Failure(f"The sign-in screen asks before anyone signs in: {', '.join(asked)}")


def listen(machine):
    """Write down every name from now on. What was asked since the start is still in the memory of the resolver."""
    machine.run(f"resolvectl show-cache --json=short > {LISTEN}.early")
    machine.run(f"systemd-run --quiet --collect --unit=names-asked sh -c 'exec resolvectl monitor --json=short > {LISTEN}'")


def names_in(told):
    """The names in what the resolver tells, wherever they stand in it."""
    found, left = set(), [json.loads(line) for line in told.splitlines() if line.strip()]
    while left:
        thing = left.pop()
        if isinstance(thing, dict):
            key = thing.get("key", {})
            found.update(place["name"] for place in [*thing.get("question", []), key] if "name" in place)
            left.extend(thing.values())
        elif isinstance(thing, list):
            left.extend(thing)
    return sorted(found)


def expect_private_weather(machine):
    """With the weather on and the place found by itself, one service hears of the city of the clock, and none is asked where this computer is."""
    # The clock of a new computer without a network says UTC, which is no city.
    machine.run("timedatectl set-timezone Europe/Paris")
    for setting in ("weatherEnabled", "useAutoLocation"):
        machine.run(f"{DESKTOP} settings set {setting} true | grep -q SUCCESS")
    machine.run(f"{DESKTOP} dash open weather")
    machine.wait_for("the question for the weather", f"grep -q {WEATHER} {LISTEN}", 60)
    machine.picture("weather")
    machine.run(f"{DESKTOP} dash close")
    machine.run(f"{DESKTOP} settings set useAutoLocation false | grep -q SUCCESS")
    machine.run("timedatectl set-timezone UTC")


def write_names(machine):
    """Stop listening, and keep the names with the pictures of this test."""
    machine.run(f"resolvectl query {OWN} || true", 60)
    machine.run("sleep 1; systemctl stop names-asked")
    names = names_in(machine.run(f"cat {LISTEN}.early {LISTEN}"))
    if OWN not in names:
        raise Failure("Nobody heard which names the system looks up")
    names.remove(OWN)
    if asked := sorted(set(names) & set(TELL_A_PLACE)):
        raise Failure(f"The desktop asks where this computer is: {', '.join(asked)}")
    (machine.results / "names-asked").write_text("".join(f"{name}\n" for name in names), encoding="utf-8")
