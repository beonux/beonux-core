"""Open a text file the way Files does, change it and save it, in the window of the Notepad."""
import time

from vm_machine import PATIENCE
from vm_preview import OPEN, WINDOWS, write

NOTE = "/home/beonux/list.txt"
SHOWN = f"{WINDOWS} | grep -q '\"title\":\"Notepad\"'"


def expect_text_file(machine):
    """A person who has never used a terminal opens a text file, writes a word and saves it."""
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
