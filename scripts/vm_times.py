"""How long a person waits, measured on the running image and kept with the results.

The clock is the one of the host, so the time before the system runs counts
too. A virtual computer says nothing about a real one: the name of the
processor and the way it runs stand beside the numbers.
"""
import platform
import shlex
import time

from vm_machine import INTERFACE_LOG, KVM, PATIENCE

SESSION = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host"


def until(machine, condition, seconds=90):
    """Wait inside the system, which looks twenty times a second."""
    look = shlex.quote(f"until {condition}; do sleep 0.05; done")
    machine.run(f"timeout {seconds * PATIENCE} bash -c {look}", seconds + 5)


def drawn(person):
    """The shell of this person has read its settings and draws."""
    return f"grep -qs 'Configuration Loaded' {INTERFACE_LOG.replace('*', f'$(id -u {person})', 1)}"


def note(machine, what, since):
    """Print, keep and return the seconds from `since` until now."""
    seconds = time.monotonic() - since
    line = f"{seconds:6.1f} s  {what}"
    print(line, flush=True)
    with (machine.results / "times").open("a", encoding="utf-8") as file:
        if file.tell() == 0:
            file.write(f"Virtual computer, 4 processors, 4 GB, {'KVM' if KVM else 'emulated'}, on {platform.machine()}\n")
        file.write(line + "\n")
    return seconds


def restart(machine, what):
    """Restart, and note how long a person cannot work: from the restart to the sign-in screen."""
    begin = time.monotonic()
    machine.restart()
    until(machine, drawn("greeter"))
    return note(machine, f"{what}, until the sign-in screen", begin)


def choose_password(machine):
    """Give the new password twice, and wait for the desktop."""
    for answer in ("correcthorse", "correcthorse"):
        machine.type(answer)
        time.sleep(4 * PATIENCE)
    machine.wait_for("the desktop", "pgrep -u beonux -x makiniri && "
                     f"grep -l 'Configuration Loaded' {INTERFACE_LOG} | grep \"/$(id -u beonux)/\"", 90)
    machine.run("test \"$(passwd -S beonux | cut -d' ' -f3)\" != 1970-01-01")
    machine.wait_for("the end of the first password", "! test -e /var/lib/beonux/first-password", 10)


def first_login(machine):
    """Choose a password at the greeter and wait for the signed-in desktop."""
    machine.wait_for("the login screen", "systemctl is-active -q greetd")
    machine.picture("greeter")
    machine.type("beonux")
    time.sleep(4 * PATIENCE)
    choose_password(machine)


def sign_in(machine, password):
    """Type the password, and note how long the desktop takes from Return."""
    until(machine, f"! {drawn('beonux')}")
    # The settings are read before the field takes keys: a password typed at once lost its first letters.
    machine.picture("sign-in")
    machine.type(password)
    begin = time.monotonic()
    until(machine, drawn("beonux"))
    return note(machine, "from the password to the desktop", begin)


def open_app(machine):
    """Open the terminal from the launcher with the keyboard, and note the time from Return to its window."""
    asked = f"{SESSION} niri msg --json windows | grep -q '\"org.beonux.Terminal\"'"
    machine.run(f"! {asked}")
    machine.press("meta_l", "spc")
    time.sleep(2 * PATIENCE)
    machine.type("terminal")
    begin = time.monotonic()
    until(machine, asked, 30)
    return note(machine, "from Return in the launcher to the window of an app", begin)
