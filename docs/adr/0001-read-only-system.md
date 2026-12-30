# The system is read-only and comes in two copies

- Status: Accepted
- Date: 2026-12-18
- Plan: D1, D2

## Context

A program with administrator rights, a failed update or a mistake can damage a system that is written to in daily use. The damage often shows only at the next start.

## Decision

`/usr` is one EROFS image, checked by dm-verity on every read. There are two places of 4 GiB for it, and one start partition of 1 GiB. An update writes the copy that is not in use. Personal files and settings lie on another partition.

## Consequences

- Nothing in `/usr` can be changed in place, so programs are added through Flatpak, containers or a new image.
- Two copies take 8 GiB of disk.
- A changed `/usr` is refused, but the kernel does not yet check its signature (F120). Until Secure Boot is on, somebody with the computer in their hands could replace both the start file and the image.

## Evidence

`mkosi.repart/`, `scripts/check-image-layout.py`, and the image test `tamper`.
