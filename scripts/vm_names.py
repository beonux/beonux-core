"""Which names the running image looks up: everything that Beonux could speak to on its own, seen from inside."""
import json

LISTEN = "/run/beonux-names-asked"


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


def write_names(machine):
    """Stop listening, and keep the names with the pictures of this test."""
    machine.run("systemctl stop names-asked")
    names = names_in(machine.run(f"cat {LISTEN}.early {LISTEN}"))
    (machine.results / "names-asked").write_text("".join(f"{name}\n" for name in names), encoding="utf-8")
