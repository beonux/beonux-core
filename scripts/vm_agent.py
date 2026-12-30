"""An agent asks to see the desktop of the running image, and to use it. Only the person at the keyboard lets it, pauses it and stops it."""
import base64
import json
import time

from vm_machine import PATIENCE, Failure
from vm_preview import WINDOWS
from vm_times import SESSION

ALLOWED = "/home/beonux/.config/niri/beonux/agents.kdl"
HEARD, SEEN = "/home/beonux/agent-heard", "/home/beonux/agent-saw.png"
FILES, TERMINAL = "org.gnome.Nautilus", "org.beonux.Terminal.Screen1"
# The file that the agent makes with a command.
NOTE = "agent-was-here"
# How an agent talks to the window manager.
TALK = """
import json, os, shutil, socket, time
way = socket.socket(socket.AF_UNIX)
way.connect(os.environ["NIRI_SOCKET"])
lines = way.makefile()
def ask(what):
    way.sendall(json.dumps({"BeonuxAgent": what}).encode() + b"\\n")
    for line in lines:
        said = json.loads(line)
        if "BeonuxAgentState" not in said:
            return said
def word(said, good):
    return good if "Ok" in said else said["Err"].partition(":")[0]
"""
# It asks, then looks twice a second, and writes down each answer: what it saw, or the word of the refusal.
AGENT = TALK + f"""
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
# It asks to click and type too, until it may, tries a terminal, and writes a word in Files. Then it asks for that terminal, writes a
# command there, and waits, so that a picture shows it.
HAND = TALK + f"""
with open("{HEARD}", "w", buffering=1) as heard:
    while "Ok" not in (said := ask({{"Ask": {{"name": "Test Agent", "use": True}}}})):
        print(word(said, ""), file=heard)
        time.sleep(0.5)
    while "Ok" not in (said := ask("Windows")):
        print(word(said, ""), file=heard)
        time.sleep(0.5)
    ids = {{window["app_id"]: window["id"] for window in said["Ok"]["Windows"]}}
    terminal = {{"window": ids["{TERMINAL}"]}}
    closed = word(ask({{"Focus": terminal}}), "open")
    ask({{"Focus": {{"window": ids["{FILES}"]}}}})
    typed = word(ask({{"Type": {{"text": "Doc"}}}}), "typed")
    print(closed + "_" + typed, file=heard)
    time.sleep(5)
    while "Ok" not in (said := ask({{"Terminal": terminal}})):
        print(word(said, ""), file=heard)
        time.sleep(0.5)
    ask({{"Focus": terminal}})
    print(word(ask({{"Type": {{"text": "touch {NOTE}\\n"}}}}), "wrote"), file=heard)
    time.sleep(60)
"""


def expect_heard(machine, word, what, end="tail", seconds=15):
    """The last thing that the agent heard, or with "head" the first: the answer to its question."""
    machine.wait_for(what, f"{end} -n 1 {HEARD} | grep -qx {word}", seconds)


def expect_named_pictures(machine):
    """Our own tool takes a picture of the screen, and none for a script that starts it."""
    tool = "dms screenshot full --no-clipboard --no-notify --dir /tmp --filename"
    for who, command, name, wanted in (("the screenshot tool", f"{tool} ours.png", "ours", True),
                                       ("a script with that tool", f"sh -c '{tool} script.png; true'", "script", False)):
        machine.try_run(f"{SESSION} {command}")
        there = machine.run(f"ls /tmp/{name}.png 2>/dev/null || true").strip()
        if bool(there) != wanted:
            raise Failure(f"{who}: a picture of the screen should {'' if wanted else 'not '}be there")


def expect_bridge(machine):
    """The program that Claude Code and Codex start answers them, and says where a person lets agents ask."""
    hello = {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "Image test", "version": "1"}}
    said = [{"id": 1, "method": "initialize", "params": hello}, {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/call", "params": {"name": "list_windows", "arguments": {}}}]
    words = "\n".join(json.dumps({"jsonrpc": "2.0"} | one) for one in said) + "\n"
    # An agent that closes its end has left, and its open calls are dropped. So the end stays open for a while.
    answer = machine.run(f"{{ echo {base64.b64encode(words.encode()).decode()} | base64 -d; sleep 5; }} | {SESSION} beonux-agent", 60)
    if '"beonux-agent"' not in answer or "Privacy & security" not in answer:
        raise Failure(f"beonux-agent does not say where agents are let in: {answer}")


def start_agent(machine, text=AGENT):
    """A program of the person who is signed in, as any agent is."""
    code = base64.b64encode(text.encode()).decode()
    machine.run(f"echo {code} | base64 -d | runuser -u beonux -- tee /home/beonux/agent.py >/dev/null")
    machine.run("systemd-run --quiet --collect --user --machine=beonux@.host --unit=test-agent python3 /home/beonux/agent.py")


def expect_hand(machine):
    """One that may click and type too writes in Files. A terminal stays closed to it until the person allows that window."""
    machine.run("systemd-run --quiet --collect --user --machine=beonux@.host nautilus --new-window")
    machine.wait_for("the window of Files", f"{WINDOWS} | grep -q {FILES}", 30)
    start_agent(machine, HAND)
    # The person has just pressed Stop. For a minute no agent may ask.
    expect_heard(machine, "refused", "the silence after a stop", "head")
    expect_heard(machine, "asking", "the agent that asks to click and type", seconds=75)
    time.sleep(2 * PATIENCE)
    machine.picture("agent-question-use")
    machine.press("tab")
    machine.press("tab")
    time.sleep(PATIENCE)
    machine.press("ret")
    expect_heard(machine, "terminal_typed", "an agent that writes in Files, and not in a terminal")
    machine.screenshot("agent-typed")
    expect_heard(machine, "asking", "the agent that asks for a terminal")
    time.sleep(2 * PATIENCE)
    machine.picture("agent-question-terminal")
    machine.run(f"test ! -e /home/beonux/{NOTE}")
    machine.press("tab")
    time.sleep(PATIENCE)
    machine.press("ret")
    expect_heard(machine, "wrote", "an agent that writes in the terminal it was allowed")
    machine.wait_for("the file that its command makes", f"rm /home/beonux/{NOTE}", 15)
    machine.screenshot("agent-terminal")
    machine.run(f"{SESSION} systemctl --user stop test-agent")
    machine.press("ctrl", "w")


def expect_agent(machine):
    """It is refused until the person lets agents ask, sees nothing before a yes, waits after a key and ends with the stop keys."""
    expect_named_pictures(machine)
    expect_bridge(machine)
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
    machine.run(f"{SESSION} systemctl --user stop test-agent")
    expect_hand(machine)
    machine.run(f"rm {ALLOWED} {HEARD} {SEEN} /home/beonux/agent.py")
