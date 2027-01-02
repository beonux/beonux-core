"""Measure the running base after the login screen ends and compare the image's library cache."""
from vm_machine import Failure
from vm_memory import ASK

# Compare the cache packaged for installation with the cache present after first boot.
CACHE = """set -euo pipefail
export LC_ALL=C
work=$(mktemp -d /run/beonux-test-cache.XXXXXXXX)
trap 'rm -r -- "${work:?}"' EXIT
tar -xOf /usr/share/beonux/install/files.tar.zst ./etc/ld.so.cache > "$work/built"
for source in built booted; do
    file="$work/built"
    [[ $source == built ]] || file=/etc/ld.so.cache
    test -s "$file"
    echo "$file"
    sha256sum "$file"
    ldconfig -p -C "$file" > "$work/list"
    head -n 1 "$work/list"
    # Hash the records and their order, without the filename in the first line.
    tail -n +2 "$work/list" | sha256sum > "$work/$source.records"
    cat "$work/$source.records"
done
if [[ $(< "$work/built.records") == "$(< "$work/booted.records")" ]]; then
    echo 'The ordered library records agree.'
else
    echo 'The ordered library records differ.'
fi
systemd-analyze blame --no-pager | grep 'ldconfig.service' || :
"""

SAMPLES = """set -eu
for sample in 1 2 3; do
    sleep 3
    cat /proc/uptime
    free -m
done"""


def base(machine, _release):
    """Measure a fresh disk before anyone signs in, after the ordinary boot and health checks."""
    machine.start()
    machine.wait_for("the login screen to start", "systemctl is-active --quiet greetd && pgrep -u greeter", 60)
    machine.wait_for("the normal boot to finish", "systemctl is-system-running | grep -qx running", 120)
    before = machine.run("free -m")
    machine.run("systemctl stop greetd.service")
    machine.wait_for("both graphical sessions to end",
                     "! pgrep -u greeter && ! pgrep -u beonux && ! pgrep -x makiniri && ! pgrep -x dms", 60)
    samples = machine.run(SAMPLES)
    processes = machine.run(ASK)
    (machine.results / "base-memory.log").write_text(
        f"At the login screen:\n{before}\nAfter the login screen ended:\n{samples}\nPSS in KiB:\n{processes}\n", encoding="utf-8")
    status, report = machine.try_run(CACHE, 60)
    (machine.results / "library-cache.log").write_text(report + "\n", encoding="utf-8")
    if status:
        raise Failure(f"The library cache comparison failed ({status}): {report}")
