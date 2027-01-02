"""Talk with the computer's own AI in the screen of "dot ai": it remembers, can be stopped, and a restart costs no conversation.

A model does not fit into the test's computer, so a small program speaks in its place on the same socket. What the
real model says is therefore not tested here.
"""
import base64
import time

import vm_times
from vm_machine import PATIENCE, Failure, silent_on
from vm_preview import WINDOWS, write
from vm_times import SESSION

PLACE = "/home/beonux/ai-stand-in.py"
WORD = "marmalade"
FINE, KNOWN, BUSY = "All is well.", f"The word is {WORD}.", "Working on it"
OFF = "Turn on Beonux AI:"
# It knows a word only from the talk that came with the question. To "wait" it begins an answer and never ends it.
STAND_IN = f"""
import http.server, json, os, socketserver, time
way = os.environ["XDG_RUNTIME_DIR"] + "/beonux-ai/model.sock"
os.makedirs(os.path.dirname(way), mode=0o700, exist_ok=True)
if os.path.exists(way):
    os.remove(way)
class Model(http.server.BaseHTTPRequestHandler):
    def address_string(self):
        return "socket"
    def begin(self, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.end_headers()
    def do_GET(self):
        self.begin("application/json")
        self.wfile.write(json.dumps({{"default_generation_settings": {{"n_ctx": 4096}}}}).encode() + b"\\n")
    def say(self, text):
        self.wfile.write(b"data: " + json.dumps({{"choices": [{{"delta": {{"content": text}}}}]}}).encode() + b"\\n\\n")
        self.wfile.flush()
    def do_POST(self):
        talk = [m["content"] for m in json.loads(self.rfile.read(int(self.headers["Content-Length"])))["messages"]]
        print(json.dumps(talk[-1]), flush=True)
        self.begin("text/event-stream")
        # After a restart what was said before stands above the question.
        asked = talk[-1].strip().splitlines()[-1]
        if "wait" in asked:
            self.say("{BUSY}")
            time.sleep(600)
        elif "which" in asked:
            self.say("{KNOWN}" if any("remember {WORD}" in said for said in talk) else "I know no word.")
        else:
            self.say("{FINE}")
class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True
Server(way, Model).serve_forever()
"""


def tmux(words):
    """What does something with the window of the test, as the person."""
    return f"runuser -u beonux -- tmux -L test {words}"


def open_window(machine, command):
    """A terminal without a screen that shows this command, and stays when it ends."""
    # Nobody waits for its end: it stays open until the test closes it.
    machine.run("systemd-run --quiet --collect --user --machine=beonux@.host --service-type=forking "
                f"tmux -L test -f /dev/null new-session -d -x 110 -y 36 '{command}; sleep 3600'")


def close_window(machine):
    """The window goes; the screen of dot ai stays where it is."""
    machine.run(tmux("kill-server"))
    machine.wait_for("the end of the window", f"! {tmux('ls')} 2>/dev/null", 10)


def expect_shown(machine, text, times=1, seconds=20):
    """The window shows this text at least so many times."""
    try:
        machine.wait_for(f"“{text}” in dot ai", f"test \"$({tmux('capture-pane -p')} | grep -cF '{text}')\" -ge {times}", seconds)
    except Failure as missing:
        raise Failure(f"{missing}\n{machine.run(tmux('capture-pane -p'))}") from None


def send(machine, text):
    """Write a message and send it."""
    machine.run(tmux(f"send-keys -l '{text}'"))
    machine.run(tmux("send-keys Enter"))


def start_model(machine):
    """The program that speaks in the place of the model."""
    machine.run(f"systemd-run --quiet --collect --user --machine=beonux@.host --unit=test-model python3 {PLACE}")
    machine.wait_for("the socket of the AI", "test -S /run/user/$(id -u beonux)/beonux-ai/model.sock", 15)


# Exercise setup and the handoff to the desktop with a file supplied by this test.
# The service only reads the default data directory. No model is installed or started.
TRIAL = "/home/beonux/ai-launcher-trial"
TERMINAL = "org.beonux.Terminal.SetupTrial"
SETUP = """set -eu
export PATH="/usr/bin:$PATH"
trial=$(dirname "$0")
export XDG_DATA_HOME="$trial/data"
printf 'Beonux launcher test' > "$trial/sample"
sum=$(sha256sum "$trial/sample")
log="$trial/$1.log"
shift
beonux-assist setup --yes --url "file://$trial/sample" --sha256 "${sum%% *}" "$@" > "$log" 2>&1
"""


def expect_setup_launcher(machine):
    """Open setup in its own window and from a shell, then read back the launcher's focused input."""
    machine.run(f"{SESSION} mkdir {TRIAL}")
    write(machine, "ai-launcher-trial/setup", SETUP.encode())
    start = f"systemd-run --quiet --collect --user --machine=beonux@.host beonux-terminal --class {TERMINAL} -e"
    for way in ("window", "terminal"):
        machine.run(f"{SESSION} wl-copy --clear")
        if way == "window":
            machine.run(f"{start} sh {TRIAL}/setup window --window")
        else:
            machine.run(f"{start} bash --noprofile --norc")
            machine.wait_for("the setup terminal", f"{WINDOWS} | grep -Fq {TERMINAL}", 30)
            time.sleep(PATIENCE)
            machine.type(f"sh {TRIAL}/setup terminal")
        log = f"{TRIAL}/{way}.log"
        machine.wait_for("setup to open the launcher", f"grep -Fq 'The launcher is open' {log}", 30)
        name = f"ai-setup-{way}"
        (machine.results / f"{name}.txt").write_text(machine.run(f"cat {log}") + "\n", encoding="utf-8")
        time.sleep(2 * PATIENCE)
        machine.picture(name)
        machine.press("ctrl", "a")
        machine.press("ctrl", "c")
        machine.wait_for("the question prefix in the focused launcher", f"""test "$({SESSION} wl-paste --no-newline)" = '? '""", 10)
        machine.press("esc")
        if way == "terminal":
            machine.type("exit")
        machine.wait_for("the end of the setup terminal", silent_on(WINDOWS, TERMINAL.replace(".", "[.]")), 20)
    machine.run(f"{SESSION} systemctl --user disable --now beonux-ai.service")
    machine.run(f"{SESSION} rm -r {TRIAL}")


def expect_dot_ai(machine, password):
    """Off it says how to turn it on. On, it remembers, stops, answers at once after a stop, and goes on after a restart."""
    open_window(machine, "dot ai")
    expect_shown(machine, OFF)
    if "unknown" in (shown := machine.run(tmux("capture-pane -p"))):
        raise Failure(f"dot ai does not know its version\n{shown}")
    close_window(machine)
    expect_setup_launcher(machine)
    code = base64.b64encode(STAND_IN.encode()).decode()
    machine.run(f"echo {code} | base64 -d | runuser -u beonux -- tee {PLACE} >/dev/null")
    start_model(machine)
    open_window(machine, "dot ai")
    expect_shown(machine, "Beonux AI")
    send(machine, f"please remember {WORD}")
    expect_shown(machine, FINE)
    send(machine, "wait for me")
    expect_shown(machine, BUSY)
    machine.run(tmux("send-keys Escape"))
    # A message right behind the stop must not be lost.
    time.sleep(PATIENCE)
    send(machine, "which word was it")
    expect_shown(machine, KNOWN)
    keep(machine, "dot-ai-before")
    send(machine, "wait again")
    expect_shown(machine, BUSY, times=2)
    # What is only in memory now is lost, and nothing else may be.
    vm_times.restart(machine, "a restart in the middle of an answer")
    vm_times.sign_in(machine, password)
    start_model(machine)
    open_window(machine, "dot ai -c")
    expect_shown(machine, KNOWN)
    keep(machine, "dot-ai-after")
    send(machine, "which word was it again")
    expect_shown(machine, KNOWN, times=2)
    close_window(machine)
    machine.run(f"{SESSION} systemctl --user stop test-model")


def keep(machine, name):
    """The text of the window, kept with the results."""
    (machine.results / f"{name}.txt").write_text(machine.run(tmux("capture-pane -p")) + "\n", encoding="utf-8")
