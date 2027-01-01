"""Check a built GPT against the disk profile and the split update payloads."""
import argparse
import json
import re
from pathlib import Path
from uuid import UUID

ESP = "c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
# The types of /usr, its hashes, their signature, and the root, as systemd names them for each processor.
TYPES = {
    "x86-64": ("8484680c-9521-48c6-9c11-b0720656f69e", "77ff5f63-e7b6-4633-acf4-1565b864c0e6",
               "e7bb33fb-06cf-4e81-8273-e543b413e2e2", "4f68bce3-e8cd-4db1-96e7-fbcaf984b709"),
    "arm64": ("b0e01050-ee5f-4390-949a-9101b17104e9", "6e11a4e7-fbca-4ded-b9e9-e1a512bb664e",
              "c23ce4ff-44bd-4b00-b2d4-b41b3419e02a", "b921b045-1df0-41c3-af44-4c6f280d3fae"),
}


def guid_bits(attributes):
    """The numbers in `RequiredPartition GUID:60,63`. sfdisk writes the first bits as words, in front of the others."""
    found = re.search(r"GUID:([\d,]+)", attributes)
    return found[1].split(",") if found else []


def check_esp_sector(disk, offset):
    """Read the formatter's bytes-per-sector field from the EFI partition in the finished disk image."""
    with disk.open("rb") as image:
        image.seek(offset)
        boot = image.read(512)
    if boot[510:] != bytes.fromhex("55aa"):
        raise ValueError(f"Missing FAT boot sector at byte {offset}")
    size = int.from_bytes(boot[11:13], "little")
    result = f"EFI system partition uses {size} bytes per FAT sector"
    if size != 512:
        raise ValueError(f"{result}, expected 512 for the USB image")
    print(result)


def check_layout(table, stem, version, suffix="raw.zst", processor="x86-64", disk=None):
    """Check the system slots and boot partition of a built image."""
    usr, hashes, signature, root = TYPES[processor]
    if table["label"] != "gpt":
        raise ValueError("Expected a GPT disk")
    sector = table["sectorsize"]
    parts = table["partitions"]
    by_type = {}
    for part in parts:
        by_type.setdefault(part["type"].lower(), []).append(part)
    for kind, guid, label, size in (
        ("usr", usr, "usr", 4 * 1024**3),
        ("usr-verity", hashes, "hash", 40 * 1024**2),
        ("usr-verity-sig", signature, "sig", 16 * 1024),
    ):
        slots = by_type.get(guid, [])
        if sorted(p["name"] for p in slots) != ["_empty", f"{label}_{version}"]:
            raise ValueError(f"Expected one populated and one empty {kind} partition")
        if any(p["size"] * sector != size for p in slots):
            raise ValueError(f"Unexpected {kind} slot size")
        if any("63" in guid_bits(p.get("attrs", "")) for p in slots):
            raise ValueError(f"A {kind} slot is hidden from systemd (NoAuto)")
        active = next(p for p in slots if p["name"] != "_empty")
        uuid = UUID(active["uuid"]).hex
        payload = stem.parent / f"{stem.name}.{kind}.{uuid}.{suffix}"
        if not payload.is_file() or not payload.stat().st_size:
            raise ValueError(f"Missing update payload {payload.name}")
    check_boot_and_root(by_type, root, sector, disk)


def check_boot_and_root(by_type, root, sector, disk):
    """The USB image has one writable root and one boot partition that macOS can read."""
    esp = by_type.get(ESP, [])
    if len(esp) != 1 or esp[0]["size"] * sector != 1024**3:
        raise ValueError("Expected a 1 GiB EFI system partition")
    if disk is not None:
        check_esp_sector(disk, esp[0]["start"] * sector)
    if len(by_type.get(root, [])) != 1:
        raise ValueError("Expected one writable root partition")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("layout", type=Path)
    parser.add_argument("--processor", choices=TYPES, default="x86-64")
    parser.add_argument("--disk", type=Path, help="unpacked disk image whose EFI filesystem is checked")
    args = parser.parse_args()
    config = json.loads(args.manifest.read_text())["config"]
    table = json.loads(args.layout.read_text())["partitiontable"]
    check_layout(table, args.manifest.with_suffix(""), config["version"], processor=args.processor, disk=args.disk)
