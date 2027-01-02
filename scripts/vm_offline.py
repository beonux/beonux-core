# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Boot a guest without a network card, sign in and open an app."""
import time
from pathlib import Path

from vm_machine import PATIENCE, Failure
from vm_preview import write
from vm_times import SESSION, drawn, open_app, sign_in, until

CARDS = ('test -d /sys/class/net/lo && for card in /sys/class/net/*/device; do '
         'if test -e "$card"; then printf "%s\\n" "$card"; fi; done')
FAILED = ("systemctl --failed --no-legend --plain && "
          "systemctl --user --machine=beonux@.host --failed --no-legend --plain")


def expect_no_card(machine):
    """A test without a network proves something only when there is no network card."""
    if card := machine.run(CARDS):
        raise Failure(f"This start should have no network card, and has {card}")


def expect_local_container(machine, phase="create"):
    """Check the rootless containers before signing out and after signing in again."""
    name = "beonux-test-distrobox.sh"
    if phase == "create":
        write(machine, name, Path(__file__).with_name("vm-distrobox.sh").read_bytes())
    code, log = machine.try_run(f"{SESSION} bash /home/beonux/{name} {phase}", 120)
    (machine.results / f"distrobox-{phase}.log").write_text(log + "\n", encoding="utf-8")
    if code:
        raise Failure(f"The offline Distrobox trial failed ({code}): {log}")
    if phase == "reopen":
        machine.run(f"{SESSION} rm /home/beonux/{name}")


def join_test_network(machine):
    """Let the signed-in user join and leave a network between two virtual radios."""
    status, log = machine.try_run(Path(__file__).with_name("vm-wifi.sh").read_text(), 150)
    (machine.results / "wifi-join.log").write_text(log + "\n", encoding="utf-8")
    if status:
        raise Failure(f"Joining the virtual Wi-Fi network failed ({status}): {log}")


def start_without_a_network(machine, password):
    """Switch off, take the network card out and start again. Nothing may fail, and nobody waits for the internet."""
    machine.power_off()
    machine.network = False
    machine.start()
    expect_no_card(machine)
    until(machine, drawn("greeter"))
    sign_in(machine, password)
    # A person needs a moment too, and the launcher hears no key in the first tenths of a second.
    time.sleep(5 * PATIENCE)
    open_app(machine)
    machine.wait_for("the end of a start without a network", "systemctl is-system-running | grep -qE 'running|degraded'", 60)
    if failed := machine.run(FAILED).strip():
        raise Failure(f"Failed without a network: {failed}")
