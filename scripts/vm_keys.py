"""The keys that the handbook and the website name for windows and for Terminal, pressed on the running image."""
import json
import re
import time
from pathlib import Path

from vm_machine import PATIENCE, Failure
from vm_screens import GO, places, tell
from vm_times import SESSION

# A program for the terminal under test: how wide it is, in which folder, and which tab.
SAY, SAID = "/home/beonux/say", "/home/beonux/said"
CONFIG = Path(__file__).resolve().parent.parent / "mkosi.extra/usr/share/beonux/niri/config.kdl"
SCRIPT = f"echo $(stty size | cut -d\" \" -f2) $PWD $(tty) > {SAID}.new && mv {SAID}.new {SAID}; exit $1"


def until(machine, found, what):
    """Ask again until there is an answer, for some seconds."""
    for _ in range(12):
        if answer := found(machine):
            return answer
        time.sleep(PATIENCE)
    raise Failure(what)


def windows(machine):
    """The number of each window, and whether it hears the keys."""
    return {window["id"]: window["is_focused"] for window in json.loads(tell(machine, "--json windows"))}


def open_with(machine, *keys):
    """Press the keys that open a window, and return its number once it hears the keys itself."""
    before = windows(machine)
    machine.press(*keys)
    new = until(machine, lambda each: [window for window, used in windows(each).items() if used and window not in before],
                f"{' + '.join(keys)} opened no window")
    time.sleep(3 * PATIENCE)
    return new[0]


def said(machine):
    """What the program told, once it has run."""
    return machine.run(f"cat {SAID} 2>/dev/null || true").split()


def ask(machine, why, *keys):
    """Run the program in the terminal that hears the keys: by its name, or with other keys. Its columns, its folder and its tab."""
    machine.run(f"rm -f {SAID}")
    if keys:
        machine.press(*keys)
        time.sleep(PATIENCE)
        machine.press("ret")
    else:
        machine.type(f"sh {SAY}")
    columns, *place = until(machine, said, f"{why}: the terminal does not answer")
    return int(columns), *place


def shares():
    """The widths that Super, Alt and F go through, each as a part of the screen, as the settings that ship name them."""
    presets = re.search(r"preset-column-widths \{(.*?)\}", CONFIG.read_text(encoding="utf-8"), re.S).group(1)
    return sorted(float(share) for share in re.findall(r"proportion ([\d.]+)", presets))


def expect_width(machine, window):
    """Each width of the settings once, and round again. The widest is the whole screen, but for its edges."""
    wanted = shares()
    seen = [places(machine)[window][2]]
    for _ in wanted:
        machine.press(*GO, "f")
        time.sleep(2 * PATIENCE)
        seen.append(places(machine)[window][2])
    parts = [width / max(seen) for width in sorted(seen[1:])]
    if seen[0] != seen[-1] or any(abs(part - share) > 0.03 for part, share in zip(parts, wanted, strict=True)):
        raise Failure(f"Super, Alt and F should go through {len(wanted)} widths, {wanted} of the screen, and back, not {seen}")


def expect_tabs(machine, window):
    """A tab opens in the same folder and closes again, and a new window is another terminal."""
    *_, first = ask(machine, "A new terminal")
    machine.type("cd /tmp")
    machine.press("meta_l", "t")
    time.sleep(3 * PATIENCE)
    _, folder, second = ask(machine, "After Super and T")
    if second == first or folder != "/tmp":
        raise Failure(f"Super and T should open a tab in /tmp, not {second} in {folder} beside {first}")
    machine.press("meta_l", "w")
    time.sleep(2 * PATIENCE)
    if (last := ask(machine, "After Super and W")[2]) != first:
        raise Failure(f"Super and W should close {second} and show {first}, not {last}")
    other = open_with(machine, "meta_l", "n")
    ask(machine, "After Super and N")
    machine.press("meta_l", "w")
    until(machine, lambda each: other not in windows(each), "Super and W did not close the window with its last tab")
    if window not in windows(machine):
        raise Failure("Super and W closed the wrong window too")


def expect_size(machine, _):
    """Larger letters leave room for fewer, smaller ones for more, and zero brings the usual size back."""
    usual = ask(machine, "A new terminal")[0]
    seen = []
    for keys in (("ctrl", "shift", "equal"), ("ctrl", "0"), ("ctrl", "minus"), ("ctrl", "0")):
        machine.press(*keys)
        time.sleep(PATIENCE)
        seen.append(ask(machine, " + ".join(keys))[0])
    larger, back, smaller, again = seen
    if not larger < usual < smaller or (back, again) != (usual, usual):
        raise Failure(f"With {usual} columns, Control with +, 0, - and 0 gave {seen}")


def expect_search(machine, _):
    """The search takes the letters, the shell does not, and Escape gives the keys back."""
    machine.type("echo walnut")
    machine.run(f"rm -f {SAID}")
    machine.press("meta_l", "f")
    time.sleep(PATIENCE)
    machine.type("walnut")
    time.sleep(PATIENCE)
    machine.screenshot("terminal-search")
    machine.type(f"sh {SAY}")
    time.sleep(2 * PATIENCE)
    if told := said(machine):
        raise Failure(f"Super and F opened no search: the shell heard the letters and said {told}")
    machine.press("esc")
    time.sleep(PATIENCE)
    ask(machine, "After Escape in the search")


def expect_copy(machine, _):
    """The answer of a command is copied. It is a command itself, so it runs once it is pasted."""
    wanted = f"sh {SAY}"
    machine.type(f"echo {wanted}")
    time.sleep(PATIENCE)
    machine.press("ctrl", "shift", "up")
    time.sleep(PATIENCE)
    machine.press("meta_l", "c")
    time.sleep(PATIENCE)
    if (copied := machine.run(f"{SESSION} wl-paste --no-newline 2>&1 || true").strip()) != wanted:
        raise Failure(f"Super and C should copy the answer {wanted!r}, not {copied!r}")
    ask(machine, "After Super and V", "meta_l", "v")


def picture_failure(machine, _):
    """A command that ends with 3, for the eye: Terminal says beside it that it failed."""
    machine.run(f"rm -f {SAID}")
    machine.type(f"sh {SAY} 3")
    until(machine, said, "A command that fails: the terminal does not answer")
    time.sleep(PATIENCE)
    machine.screenshot("terminal-failed")


def picture_stopped(machine, _):
    """A command that a person stops is not a fault, and what was written follows the colours of the desktop."""
    machine.type("sleep 60")
    time.sleep(2 * PATIENCE)
    machine.press("ctrl", "c")
    ask(machine, "After Control and C")
    machine.type("ls -la /usr/share/beonux")
    for colours in ("light", "dark"):
        machine.run(f"{SESSION} dms ipc call theme {colours}")
        time.sleep(3 * PATIENCE)
        machine.screenshot(f"terminal-stopped-{colours}")


CHECKS = expect_width, expect_tabs, expect_size, expect_search, expect_copy, picture_failure, picture_stopped


def expect_keys(machine):
    """Each check has a terminal of its own, so all that is wrong is told at once."""
    machine.run(f"echo '{SCRIPT}' > {SAY} && chown beonux: {SAY}")
    faults = []
    for check in CHECKS:
        before = windows(machine)
        try:
            check(machine, open_with(machine, "meta_l", "ret"))
        except Failure as fault:
            machine.screenshot(f"keys-{check.__name__.split('_')[1]}")
            faults.append(str(fault))
        for window in windows(machine):
            if window not in before:
                tell(machine, "action close-window --id", window)
        time.sleep(PATIENCE)
    machine.run(f"rm -f {SAY} {SAID}")
    if faults:
        raise Failure("\n".join(faults))
