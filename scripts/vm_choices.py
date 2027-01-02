"""Check what the GTK controls on the General page actually display."""
import json
import shlex

from vm_machine import Failure
from vm_times import SESSION

# Run in the signed-in guest. Read only the Settings process and the named rows.
READ_CHOICES = """import json, sys, time
import gi
gi.require_version("Atspi", "2.0")
from gi.repository import Atspi

pid, titles = int(sys.argv[1]), set(sys.argv[2:])

def children(item):
    for index in range(item.get_child_count()):
        child = item.get_child_at_index(index)
        if child:
            yield child

def descendants(item):
    yield item
    for child in children(item):
        yield from descendants(child)

def shown(row):
    labels = list(descendants(row))
    for label in labels:
        if label.get_role() != Atspi.Role.LABEL or label.get_name() not in titles:
            continue
        title = label.get_name()
        if Atspi.Text.get_text(label, 0, -1) != title:
            continue
        for item in labels:
            if item.get_role() == Atspi.Role.COMBO_BOX:
                selected = [Atspi.Text.get_text(child, 0, -1) for child in descendants(item) if child.get_role() == Atspi.Role.LABEL]
                return title, selected[0] if len(selected) == 1 else None
            if item.get_role() == Atspi.Role.LABEL and item.get_name() == title:
                value = Atspi.Text.get_text(item, 0, -1)
                if value != title:
                    return title, value
    return None

root = Atspi.get_desktop(0)
found = {}
until = time.monotonic() + 15
while time.monotonic() < until:
    app = next((node for node in children(root) if node.get_process_id() == pid), None)
    if app:
        found = dict(pair for row in descendants(app) if row.get_role() == Atspi.Role.LIST_ITEM and (pair := shown(row)))
        if found.keys() == titles:
            break
    time.sleep(0.3)
print(json.dumps(found))
"""


def expect_visible_choices(machine, pid, expected):
    """Save the selected names, including empty choices, and compare each with the registered app."""
    script = shlex.join(["python3", "-c", READ_CHOICES, str(pid), *expected])
    shown = json.loads(machine.run(f"{SESSION} {script}", 30))
    (machine.results / "settings-visible-apps.json").write_text(json.dumps(shown, indent=2) + "\n", encoding="utf-8")
    machine.picture("settings-default-apps")
    faults = [f"{row}: expected {name!r}, found {shown.get(row)!r}" for row, name in expected.items() if shown.get(row) != name]
    if faults:
        raise Failure("General shows a different default app: " + "; ".join(faults))
