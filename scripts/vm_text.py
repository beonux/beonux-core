"""Open a text file the way Files does, change it and save it, in the window of the Notepad."""
import json
import shlex
import time

from vm_machine import PATIENCE, Failure
from vm_preview import OPEN, SESSION, WINDOWS, write

NOTE = "/home/beonux/list.txt"
SHOWN = f"{WINDOWS} | grep -q '\"title\":\"Notepad\"'"


# Query real files as the signed-in person. The two shell MIME names vary with the installed database.
TEXT_FILES = {"list.txt": "milk", "notes.md": "# Notes", "sample.c": "int main(void) {}", "sample.py": "print(1)",
              "sample.sh": "#!/bin/sh\nexit 0", "sample.json": "{}", "sample.toml": "x=1", "sample.yaml": "x: 1",
              "style.css": "body { color: blue; }"}
HANDLERS = """import json, sys, tempfile
from pathlib import Path
from gi.repository import Gio, GLib
found = {}
with tempfile.TemporaryDirectory() as directory:
    for name, sample in json.loads(sys.argv[1]).items():
        path = Path(directory, name)
        path.write_text(sample)
        file = Gio.File.new_for_path(str(path))
        info = file.query_info('standard::content-type', Gio.FileQueryInfoFlags.NONE, None)
        try:
            editor = file.query_default_handler(None).get_id()
        except GLib.Error:
            editor = None
        found[name] = {'type': info.get_content_type(), 'desktop': editor}
print(json.dumps(found))
"""


def expect_text_handlers(machine):
    """Record which installed app Files will use for each of the nine supported kinds of document."""
    args = shlex.join(["python3", "-c", HANDLERS, json.dumps(TEXT_FILES)])
    result = json.loads(machine.run(f"{SESSION} {args}"))
    (machine.results / "text-handlers.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    wrong = [name for name in TEXT_FILES if result.get(name, {}).get("desktop") != "org.beonux.Notepad.desktop"]
    if wrong:
        raise Failure(f"Files has a different text editor for {', '.join(wrong)}: {result}")


def expect_text_file(machine):
    """A person who has never used a terminal opens a text file, writes a word and saves it."""
    expect_text_handlers(machine)
    write(machine, "list.txt", b"milk\n")
    machine.run(f"{OPEN} {NOTE}")
    machine.wait_for("the window of the Notepad", SHOWN, 30)
    time.sleep(2 * PATIENCE)
    machine.press("t")
    machine.press("ctrl", "s")
    machine.wait_for("the saved text", f"grep -q t {NOTE} && grep -q milk {NOTE}", 15)
    machine.picture("text-file")
    machine.press("meta_l", "q")
    machine.wait_for("the end of the Notepad", f"! {SHOWN}", 15)
    machine.run(f"rm {NOTE}")
