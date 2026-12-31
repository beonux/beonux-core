#!/usr/bin/env bash
# Put the pinned mkosi into a folder of its own, with one repair.
#
# Under sudo, root's python never sees the packages of the runner in ~/.local, which made mkosi fail to import itself.
# So it lives in its own folder and is called by its whole path.
set -euo pipefail
folder=${1:?usage: install-mkosi.sh FOLDER}
# The commit of the tag v27.1.
python3 -m venv "$folder"
"$folder/bin/pip" install "git+https://github.com/systemd/mkosi.git@ecf7f5702bb2052b7a69cab3fe7d37bc3b9ad77b"
# mkosi reads what each kernel module needs up to the line with its name. Our kernel writes the name first, so the needs
# of the last module on each list were lost. The order of that list is another one in each build: one image could not
# open its disk, and the next one could.
"$folder/bin/python" - <<'P'
from pathlib import Path

import mkosi.kmod

file = Path(mkosi.kmod.__file__)
text = file.read_text(encoding="utf-8")
end = "                firmware = set()\n\n    return moddep\n"
if text.count(end) != 1:
    raise SystemExit("mkosi reads kernel modules in another way now: look whether it still needs this repair.")
rest = """                firmware = set()

    # What came after the last name belongs to that module.
    if moddep:
        moddep[name].modules.update(depends)
        moddep[name].firmware.update(firmware)

    return moddep
"""
file.write_text(text.replace(end, rest), encoding="utf-8")
P
