"""An agent asks to see the desktop of the running image. Only the person at the keyboard lets it, pauses it and stops it."""
import base64
import time

from vm_machine import PATIENCE, Failure
from vm_times import SESSION

ALLOWED = "/home/beonux/.config/niri/beonux/agents.kdl"
HEARD, SEEN = "/home/beonux/agent-heard", "/home/beonux/agent-saw.png"
# It asks, then looks twice a second, and writes down each answer: what it saw, or the word of the refusal.
AGENT = f"""
import json, os, shutil, socket, time
way = socket.socket(socket.AF_UNIX)
way.connect(os.environ["NIRI_SOCKET"])
lines = way.makefile()
def ask(what):
    way.sendall(json.dumps({{"BeonuxAgent": what}}).encode() + b"\\n")
    for line in lines:
        said = json.loads(line)
        if "BeonuxAgentState" not in said:
            return said
def word(said, good):
    return good if "Ok" in said else said["Err"].partition(":")[0]
with open("{HEARD}", "w", buffering=1) as heard:
    print(word(ask({{"Ask": {{"name": "Test Agent", "use": False}}}}), "asked"), file=heard)
    while True:
        said = ask({{"See": {{"window": None, "largest": 1568}}}})
        if "Ok" in said:
            picture = said["Ok"]["Picture"]
            shutil.move(picture["path"], "{SEEN}")
        print(word(said, "sees"), file=heard)
        time.sleep(0.5)
"""


def expect_heard(machine, word, what, end="tail"):
    """The last thing that the agent heard, or with "head" the first: the answer to its question."""
    machine.wait_for(what, f"{end} -n 1 {HEARD} | grep -qx {word}", 15)


def expect_named_pictures(machine):
    """Our own tool takes a picture of the screen, and none for a script that starts it."""
    tool = "dms screenshot full --no-clipboard --no-notify --dir /tmp --filename"
    for who, command, name, wanted in (("the screenshot tool", f"{tool} ours.png", "ours", True),
                                       ("a script with that tool", f"sh -c '{tool} script.png; true'", "script", False)):
        machine.try_run(f"{SESSION} {command}")
        there = machine.run(f"ls /tmp/{name}.png 2>/dev/null || true").strip()
        if bool(there) != wanted:
            raise Failure(f"{who}: a picture of the screen should {'' if wanted else 'not '}be there")


def start_agent(machine):
    """A program of the person who is signed in, as any agent is."""
    code = base64.b64encode(AGENT.encode()).decode()
    machine.run(f"echo {code} | base64 -d | runuser -u beonux -- tee /home/beonux/agent.py >/dev/null")
    machine.run("systemd-run --quiet --collect --user --machine=beonux@.host --unit=test-agent python3 /home/beonux/agent.py")


def expect_agent(machine):
    """It is refused until the person lets agents ask, sees nothing before a yes, waits after a key and ends with the stop keys."""
    expect_named_pictures(machine)
    start_agent(machine)
    expect_heard(machine, "off", "the refusal while agents may not ask", "head")
    machine.run(f"{SESSION} systemctl --user stop test-agent")
    machine.run(f"echo 'agents \"ask\"' | runuser -u beonux -- sh -c 'mkdir -p ${{0%/*}} && cat > $0' {ALLOWED}")
    time.sleep(2 * PATIENCE)
    start_agent(machine)
    expect_heard(machine, "asking", "the agent that waits for an answer")
    # The question takes no answer in its first second.
    time.sleep(2 * PATIENCE)
    machine.picture("agent-question")
    machine.press("tab")
    time.sleep(PATIENCE)
    machine.press("ret")
    expect_heard(machine, "sees", "the agent that sees the desktop")
    machine.screenshot("agent-sees")
    machine.press("shift")
    expect_heard(machine, "paused", "the agent that waits after a key")
    machine.screenshot("agent-waits")
    machine.press("meta_l", "alt", "esc")
    expect_heard(machine, "stopped", "the end of the agent")
    machine.screenshot("agent-gone")
    saw = machine.run(f"base64 -w0 {SEEN}", 60)
    (machine.results / "agent-saw.png").write_bytes(base64.b64decode(saw))
    machine.run(f"{SESSION} systemctl --user stop test-agent; rm {ALLOWED} {HEARD} {SEEN} /home/beonux/agent.py")
