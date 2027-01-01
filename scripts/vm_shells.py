"""Test what a new account finds in zsh, bash and fish: the short commands, no complaint, and a quick start."""
from vm_machine import Failure

ASK = "systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host --setenv=TERM=xterm-256color"
SHELLS = ("zsh", "bash", "fish")
# A second start has everything that the first one wrote down for later.
LIMIT_MS = 1000
# Bash says these two things whenever it has no terminal, as in this test.
NO_TERMINAL = "terminal process group|no job control"
# No "exit" behind it: bash repeats that word to whoever types it.
LINE = "ll / >/dev/null"
# The commands that a person types, and who made them: all three are written in Rust.
MAKERS = {"sudo --version": "sudo-rs", "ls --version": "uutils", "cp --version": "uutils"}


def expect_shells(machine):
    """Each shell knows "ll" and says nothing of its own. The time of its first and second start is kept with the results."""
    times = []
    for shell in SHELLS:
        first, second = (start(machine, shell) for _ in range(2))
        times.append(f"{shell}: {first} ms, then {second} ms\n")
        if second > LIMIT_MS:
            raise Failure(f"{shell} needs {second} ms to start")
        said = machine.run(f"{ASK} {shell} -ic '{LINE}' 2>&1 | grep -vE '{NO_TERMINAL}' || true").strip()
        if said:
            raise Failure(f"{shell} says to a new person: {said}")
    machine.run(f"{ASK} dot --version")
    machine.run(f"{ASK} dot-ai --version")
    for command, maker in MAKERS.items():
        said = machine.run(f"{ASK} {command}")
        if maker not in said:
            raise Failure(f"{command} is not of {maker}: {said}")
    machine.run("systemctl is-active ntpd-rs.service")
    (machine.results / "shells").write_text("".join(times), encoding="utf-8")
    print("".join(times), end="")


def start(machine, shell):
    """How long it takes until the shell would wait for a command, in milliseconds."""
    return int(machine.run(f"from=$(date +%s%N); {ASK} {shell} -ic exit >/dev/null 2>&1; echo $((($(date +%s%N) - from) / 1000000))"))
