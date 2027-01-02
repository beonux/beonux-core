#!/usr/bin/env python3
"""The check that the start system can hear a keyboard."""
import re
import runpy
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
CHECK = str(ROOT / "scripts/check-start-drivers.py")
NAMES = [name for names in runpy.run_path(CHECK)["NEEDED"].values() for name in names]
ARM = [name for names in runpy.run_path(CHECK)["APPLE"].values() for name in names]


def packed(name, content=b""):
    """A file as a cpio archive holds it."""
    name = name.encode() + b"\0"
    numbers = [0] * 13
    numbers[6], numbers[11] = len(content), len(name)
    head = b"070701" + b"".join(b"%08X" % number for number in numbers) + name
    return b"".join(part + bytes(-len(part) % 4) for part in (head, content))


def start_with(names, needs="", builtin=ARM):
    """A start file with these drivers in it. Its list names all of them, as the kernel's own does, and what the disk
    needs."""
    folder = "usr/lib/modules/7/"
    everything = b"".join(f"kernel/drivers/x/{name}.ko.zst:{needs if name == 'dm-crypt' else ''}\n".encode() for name in NAMES)
    drivers = [packed(f"{folder}kernel/drivers/x/{name}.ko.zst", b"driver") for name in names]
    built = "".join(f"kernel/drivers/x/{name}.ko\n" for name in builtin)
    return packed(folder + "modules.dep", everything) + packed(folder + "modules.builtin", built.encode()) + b"".join(drivers)


def uki(archive, machine=0x8664):
    """A small EFI application with three sections independent of the host's CPU."""
    data = bytearray(512)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 60, 64)
    struct.pack_into("<4sHH", data, 64, b"PE\0\0", machine, 3)
    struct.pack_into("<H", data, 84, 112)
    struct.pack_into("<H", data, 88, 0x20b)
    struct.pack_into("<H", data, 156, 10)
    for index, (section, content) in enumerate(((b".linux", b"kernel"), (b".osrel", b"ID=beonux"), (b".initrd", archive))):
        struct.pack_into("<8sIIII", data, 200 + 40 * index, section, len(content), 0, len(content), len(data))
        data.extend(content)
    return data


class TestStartDrivers(unittest.TestCase):
    """A person must be able to type the passphrase."""

    def run_on(self, content, *options, wrapped=False):
        """Run the check on a file with this content."""
        with tempfile.NamedTemporaryFile(suffix=".efi") as file:
            file.write(content if wrapped else uki(content, 0xaa64 if "arm64" in options else 0x8664))
            file.flush()
            with mock.patch("sys.argv", ["check", *options, file.name]):
                runpy.run_path(CHECK, run_name="__main__")

    def test_a_whole_start_system_passes(self):
        """Every driver is there."""
        self.run_on(start_with(NAMES))

    def test_each_gap_is_named(self):
        """A driver whose name only looks alike does not count."""
        with self.assertRaises(SystemExit) as gone:
            self.run_on(start_with([name for name in NAMES if name != "hid-apple"] + ["hid-appleir"]))
        self.assertEqual(str(gone.exception).splitlines()[1:], ["keyboards that Apple makes: hid-apple"])

    def test_a_driver_without_what_it_needs_is_named(self):
        """On 2026-12-31 an image had the driver that opens the disk, and not the two that this one needs."""
        needs = " kernel/drivers/x/nvme.ko.zst kernel/drivers/tee/tee.ko.zst"
        for processor in ("x86-64", "arm64"):
            with self.subTest(processor), self.assertRaises(SystemExit) as gone:
                self.run_on(start_with(NAMES, needs), "--processor", processor)
            self.assertEqual(
                str(gone.exception).splitlines()[1:],
                ["usr/lib/modules/7/kernel/drivers/tee/tee.ko.zst, which kernel/drivers/x/dm-crypt.ko.zst needs"],
            )
        self.run_on(start_with([*NAMES, "tee"], " kernel/drivers/x/tee.ko.zst"))
        # The list names what is not there as well, and nothing there needs it.
        self.run_on(start_with([name for name in NAMES if name != "dm-crypt"], needs), "--processor", "arm64")

    def test_a_start_file_without_the_list_does_not_pass(self):
        """Nothing could be said about it."""
        with self.assertRaises(SystemExit) as gone:
            self.run_on(b"MZ" + packed("usr/lib/modules/7/kernel/x.ko.zst"), "--processor", "arm64")
        self.assertIn("modules.dep", str(gone.exception))

    def test_an_arm_image_must_contain_internal_storage_and_keyboard_drivers(self):
        """Either a matching built-in or a loadable driver satisfies the early-boot requirement."""
        self.run_on(start_with(ARM, builtin=[]), "--processor", "arm64")
        with self.assertRaisesRegex(SystemExit, "Apple internal storage: nvme-apple"):
            self.run_on(start_with(["nvme"], builtin=[name for name in ARM if name != "nvme-apple"]), "--processor", "arm64")

    def test_only_a_complete_efi_application_for_this_processor_passes(self):
        """A list elsewhere in the file cannot make up for a missing or truncated initramfs."""
        data = uki(start_with(NAMES))
        for offset, replacement, message in (
            (0, b"??", "PE header"), (68, b"\x64\xaa", "Expected x86-64"),
            (84, b"\xff\xff", "table is incomplete"), (156, b"\0\0", "64-bit EFI application"),
            (280, b".extra\0\0", "Missing EFI sections"), (296, bytes(4), "Invalid EFI section"),
        ):
            changed = data.copy()
            changed[offset:offset + len(replacement)] = replacement
            with self.subTest(message=message), self.assertRaisesRegex(SystemExit, message):
                self.run_on(changed, wrapped=True)

    def test_the_image_asks_for_each_of_them(self):
        """mkosi reads each line as an expression and searches the paths of the modules with it."""
        block = re.search(r"(?m)^KernelModulesInitrdInclude=\n((?: +\S+\n)+)", (ROOT / "mkosi.conf").read_text())
        wanted = re.compile("|".join(line for line in block[1].split() if line != "default"))
        folder = {"hid-": "drivers/hid/", "i2c-hid": "drivers/hid/i2c-hid/"}
        for name in NAMES:
            path = next((where for start, where in folder.items() if name.startswith(start)), "drivers/x/") + name
            with self.subTest(driver=name):
                self.assertRegex(path, wanted)

    def test_the_workflow_runs_it(self):
        """On every image that it builds, with the mkosi that is repaired."""
        for name in ("build-release.yml", "build-arm.yml"):
            text = (ROOT / ".github/workflows" / name).read_text(encoding="utf-8")
            self.assertIn("check-start-drivers.py", text)
            self.assertIn("scripts/install-mkosi.sh", text)
            self.assertNotIn("systemd/mkosi.git", text)


if __name__ == "__main__":
    unittest.main()
