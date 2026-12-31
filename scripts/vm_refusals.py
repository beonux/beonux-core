"""Two starts that Beonux has to refuse: with a changed block in the system, and without the disk that it belongs to."""
import re
import time

from sign_image import StartPartition
from vm_machine import PATIENCE, Failure

STOPPED = re.compile(r"Reached target .*[Ee]mergency")
WENT_ON = re.compile(r"Switching root|Reached target .*(Multi-User|Graphical)")


def journal_of(machine):
    """What the computer wrote down outside since it was switched on."""
    file = machine.results / f"journal-{machine.starts}.log"
    return file.read_text(encoding="utf-8", errors="replace") if file.is_file() else ""


def expect_named_block(machine, block, output):
    """The kernel itself named the changed block. A computer that fails for another reason proves nothing."""
    for _ in range(10):
        if re.search(rf"verity: .*data block {block} is corrupted", journal_of(machine)):
            return
        time.sleep(1)
    raise Failure(f"The kernel refused no changed block, but this happened: {output}")


def expect_stop_without_disk(machine):
    """Without the start menu the system is not told which disk it came from. It once went on in memory, and asked for a new root password.

    It waits 90 seconds for a disk, as systemd does, and then has to stop.
    """
    partition = StartPartition(machine.disk)
    system = next(name for name in partition.programs() if "/EFI/Linux/" in name)
    partition.take(system, machine.work / "alone.efi")
    machine.more, serial, machine.serial = ("-kernel", str(machine.work / "alone.efi")), machine.serial, False
    machine.power_on()
    end = time.monotonic() + 240 * PATIENCE
    while not STOPPED.search(said := journal_of(machine)):
        if WENT_ON.search(said):
            raise Failure("The system went on without its disk")
        if time.monotonic() > end:
            raise Failure(f"Without its disk the system neither stopped nor went on. It said last: {said[-300:]}")
        time.sleep(1)
    machine.close()
    machine.more, machine.serial = (), serial
    print("Without its disk the system stops")
