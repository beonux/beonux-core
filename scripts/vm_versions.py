"""Test each way in which a person chooses the version that starts: in System Settings, in the start menu, and from the recovery."""
from pathlib import Path

import vm_times
from vm_desktop import version
from vm_machine import Failure

SETTINGS = "/usr/libexec/beonux-settings-helper version"


def expect_full_esp(machine, old):
    """Fill only the disposable guest's start partition, then boot the preserved version."""
    code, log = machine.try_run(Path(__file__).with_name("vm-full-esp.sh").read_text(), 600)
    transcript = machine.results / "update-full-esp.log"
    transcript.write_text(log + "\n", encoding="utf-8")
    if code:
        raise Failure(f"The full start partition trial failed ({code}): {log}")
    vm_times.restart(machine, "a full start partition")
    running = version(machine)
    if running != old:
        raise Failure(f"The full start partition lost the running version {old}, found {running}")
    machine.run("grep -Fx keep /home/beonux/file")
    with transcript.open("a", encoding="utf-8") as saved:
        print(f"Booted {running} after the refused update, with the saved file intact.", file=saved)


def expect_choices(machine, old, new):
    """The new version runs and is approved. Each choice holds after a restart, also after others before it."""
    for command, expected, what, wrong in (
        # What the buttons Keep it and Go back of System Settings start.
        (f"{SETTINGS} keep", new, "a plain restart", "The update did not stay after it was kept"),
        (f"{SETTINGS} back", old, "going back", "The version before did not come back when it was asked for"),
        # A person holds Space at the start and chooses. That counts once.
        (f"bootctl set-oneshot \"$(basename /efi/EFI/Linux/*_{new}.efi)\"", new, "a choice in the start menu",
         "The version that was chosen for one start did not start"),
        # It passed its trial long ago, so there is nothing to approve. It only becomes the first one again.
        (f"{SETTINGS} keep", new, "keeping the version chosen by hand", "A version that was started by hand could not be kept"),
        # The firmware knows a choice by now, and it counts more than the file that the recovery writes.
        ("beonux-recovery rollback", old, "the way back of the recovery", "The recovery said that it went back, and did not"),
    ):
        machine.run(command, 60)
        vm_times.restart(machine, what)
        if version(machine) != expected:
            raise Failure(wrong)
