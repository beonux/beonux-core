"""Which names the running image asks its resolver for, seen from inside. An address that is used without a name is not heard."""
import json

from vm_machine import NAMES, Failure

DESKTOP = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host dms ipc call"
WEATHER = "api.open-meteo.com"
# They turn a place into a name, or an address on the internet into a place.
TELL_A_PLACE = ("nominatim.openstreetmap.org", "photon.komoot.io", "api.bigdatacloud.net", "geocoding-api.open-meteo.com",
                "api.beacondb.net", "ipapi.co", "ip-api.com", "ipinfo.io")

# The clock is set with them at every start, by ntp.toml.
TIME = {"time.cloudflare.com", "nts.netnod.se", "ptbtime1.ptb.de"}
# Somebody who opens a terminal has not asked for a tool yet.
TOOLS = {"mise-versions.jdx.dev", "nodejs.org", "static.rust-lang.org", "ziglang.org", "go.dev", "pypi.org", "crates.io"}
# Asked by the test itself. An empty list says something only when this name was heard.
OWN = "listening.example.org"


# Record only resolver destinations, transport numbers and ports while the guest asks one public DNS question.
DNS_TABLE = "inet beonux_test_dns"
DNS_OBSERVER = """nft -f - <<'NFT'
create table inet beonux_test_dns
table inet beonux_test_dns {
    set v4 { type ipv4_addr . inet_proto . inet_service; flags dynamic; size 64; }
    set v6 { type ipv6_addr . inet_proto . inet_service; flags dynamic; size 64; }
    chain observe {
        type filter hook output priority filter; policy accept;
        oifname "lo" return
        meta skuid != "systemd-resolve" return
        meta l4proto { udp, tcp } th dport { 53, 853 } update @v4 { ip daddr . meta l4proto . th dport }
        meta l4proto { udp, tcp } th dport { 53, 853 } update @v6 { ip6 daddr . meta l4proto . th dport }
    }
}
NFT"""
PRIVATE_SERVERS = {"1.1.1.1", "1.0.0.1", "2606:4700:4700::1111"}


def network_servers(machine):
    """Only per-link DNS servers can answer in the network's default mode."""
    config = json.loads(machine.run("resolvectl --json=short dns"))
    return {server["addressString"] for link in config if link.get("ifname") for server in link.get("servers") or []}


def observed_lookup(machine):
    """Ask the question with the observer active and release it even if the guest command fails."""
    machine.run(DNS_OBSERVER)
    try:
        status, _ = machine.try_run("timeout 10s resolvectl --cache=no --type=A query cloudflare-dns.com.")
        table = json.loads(machine.run(f"nft -j -n list table {DNS_TABLE}"))
    finally:
        machine.run(f"nft delete table {DNS_TABLE}")
    return status, {tuple(item["concat"]) for row in table["nftables"] for item in row.get("set", {}).get("elem", [])}


def check_lookup_route(machine, phase):
    """Record the destination and distinguish an answer from a connection attempt."""
    network = network_servers(machine)
    status, seen = observed_lookup(machine)
    expected = ({(ip, 6, 853) for ip in PRIVATE_SERVERS} if phase == "private" else
                {(ip, transport, 53) for ip in network for transport in (6, 17)})
    endpoints = [{"address": ip, "transport": {6: "tcp", 17: "udp"}[transport], "port": port} for ip, transport, port in sorted(seen)]
    report = {"question": "cloudflare-dns.com.", "query_exit_status": status, "endpoints": endpoints, "network_servers": sorted(network)}
    (machine.results / f"dns-{phase}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if status != 0 or not seen or seen - expected:
        raise Failure(f"DNS destinations ({phase}): observed {sorted(seen)}, expected one or more of {sorted(expected)}; lookup exited {status}")


def expect_closed_network(machine):
    """Only systemd-resolved, which answers this computer's own programs, may listen."""
    ports = machine.run("ss -Htulnp | grep -vE ' 127[.]0[.]0[.]5[34](%lo)?:53 ' || true")
    if ports:
        raise Failure(f"Something listens on the network:\n{ports}")


def heard(machine):
    """Every name that was looked up since the start of the computer. The test asks for one of its own, to prove that somebody listened."""
    machine.run(f"resolvectl query {OWN} || true", 60)
    names = names_in(machine.run(f"sleep 1; cat {NAMES}"))
    if OWN not in names:
        raise Failure("Nobody heard which names the system looks up")
    names.remove(OWN)
    return names


def write(machine, names, file):
    """Keep them with the pictures of this test."""
    (machine.results / file).write_text("".join(f"{name}\n" for name in names), encoding="utf-8")


def expect_quiet_screen(machine):
    """Until somebody signs in, the computer asks for the time and for nothing else: nobody has switched anything on yet."""
    names = heard(machine)
    write(machine, names, "names-before-sign-in")
    if asked := sorted(set(names) - TIME):
        raise Failure(f"Before anyone signs in, the computer asks for: {', '.join(asked)}")


def names_in(told):
    """The names in what the resolver tells, wherever they stand in it. An answer that a name does not exist says
    whose zone it would be in (a record of type 6): nobody asked for that one."""
    found, left = set(), [json.loads(line) for line in told.splitlines() if line.strip()]
    while left:
        thing = left.pop()
        if isinstance(thing, dict):
            key = thing.get("key", {})
            places = [*thing.get("question", []), key]
            found.update(place["name"] for place in places if "name" in place and place.get("type") != 6)
            left.extend(thing.values())
        elif isinstance(thing, list):
            left.extend(thing)
    return sorted(found)


def expect_private_weather(machine):
    """With the weather on and the place found by itself, one service hears of the city of the clock, and none is asked where this computer is."""
    # The clock of a new computer without a network says UTC, which is no city.
    machine.run("timedatectl set-timezone Europe/Paris")
    # Until a person turns it on, opening the page asks nobody, as the privacy text says.
    machine.run(f"{DESKTOP} dash open weather; sleep 5; {DESKTOP} dash close")
    if WEATHER in heard(machine):
        raise Failure(f"The desktop asks {WEATHER}, and nobody turned the weather on")
    for setting in ("weatherEnabled", "useAutoLocation"):
        machine.run(f"{DESKTOP} settings set {setting} true | grep -q SUCCESS")
    machine.run(f"{DESKTOP} dash open weather")
    machine.wait_for("the question for the weather", f"grep -q {WEATHER} {NAMES}", 60)
    machine.picture("weather")
    machine.run(f"{DESKTOP} dash close")
    machine.run(f"{DESKTOP} settings set useAutoLocation false | grep -q SUCCESS")
    machine.run("timedatectl set-timezone UTC")


def write_names(machine):
    """Keep the names of the whole test, and refuse a service that says where this computer is, or that has tools for developers."""
    names = heard(machine)
    write(machine, names, "names-asked")
    if asked := sorted(set(names) & set(TELL_A_PLACE)):
        raise Failure(f"The desktop asks where this computer is: {', '.join(asked)}")
    if asked := sorted(set(names) & TOOLS):
        raise Failure(f"Opening a terminal looks for tools that nobody asked for: {', '.join(asked)}")
