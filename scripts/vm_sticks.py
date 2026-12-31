"""Format a stick the way Disks does, for each kind that other computers read, and find a file on it again."""

STICK = "/var/tmp/beonux-stick"
UDISKS = "org.freedesktop.UDisks2"

# Disks asks udisks, and udisks asks mkfs. A file stands in for the stick.
FORMAT = """set -e
truncate -s 64M {stick}.img; mkdir -p {stick}; loop=$(losetup -f --show {stick}.img)
trap 'umount {stick} 2>/dev/null || true; losetup -d '"$loop"'; unlink {stick}.img; rmdir {stick}' EXIT
place=/org/freedesktop/UDisks2/block_devices/${{loop#/dev/}}
for _ in $(seq 20); do busctl introspect {bus} "$place" >/dev/null 2>&1 && break; sleep 0.5; done
busctl call {bus} "$place" {bus}.Block Format 'sa{{sv}}' {kind} 1 label s STICK
test "$(blkid -p -o value -s TYPE "$loop")" = {kind}
mount "$loop" {stick}; echo walnut > {stick}/note.txt; umount {stick}
fsck.{kind} -n "$loop" >/dev/null
mount "$loop" {stick}; grep -qx walnut {stick}/note.txt"""


def expect_sticks(machine):
    """A stick for Windows, a Mac or a camera can be made here, with FAT and with exFAT."""
    for kind in "vfat", "exfat":
        machine.run(FORMAT.format(stick=STICK, bus=UDISKS, kind=kind).replace("\n", "; "), 60)
