# Beonux formats sticks that others read

- Status: Accepted
- Date: 2026-12-31
- Plan: D266

## Context

Beonux read and wrote sticks with FAT and exFAT, but could not format one: `udisks` calls `mkfs.vfat` and `mkfs.exfat`, and neither was there. Disks showed both choices in grey and gave no reason. Nothing could check or repair the start partition, which was damaged once in a test (F445).

## Decision

The owner approved two packages of Arch for 0.0.1: `dosfstools` (GPL-3.0-or-later, 409 KiB) and `exfatprogs` (GPL-2.0-or-later, 359 KiB). Both need only glibc. The recommendation was to add them after 0.0.1; the owner chose 0.0.1.

## Consequences

- Disks formats a stick for Windows, a Mac or a camera.
- systemd checks the start partition before it is mounted once `fsck.vfat` is there, and repairs what it can without a question.
- The image that was ready for review is replaced by a new one, which passes all its tests again.
- There is still no program that formats NTFS.

## Evidence

`scripts/vm_sticks.py` formats both kinds in the test of the image, the way Disks does, and finds a file on them again. `tests/test_vm_sticks.py` keeps the packages.
