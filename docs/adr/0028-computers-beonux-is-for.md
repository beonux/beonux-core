# PCs with Intel or AMD first, and only what was tried is promised

- Status: Accepted
- Date: 2026-12-30
- Plan: D29, D60, D75, D76, D78, D102, D132, D146, D150, D168, D187, D192

## Context

The owner wants Beonux on more than one kind of machine: Macs with Intel, PCs that start Beonux instead of Windows, ARM64, and a version to try in the browser.

## Decision

The launch is for PCs with Intel or AMD and for Macs with Intel. The version for the browser comes after it. Missing drivers must be in the image, above all for the keyboard, the trackpad and sound. Texts say that Beonux should run on Macs with Intel and that we have not tried one yet, until one has passed.

## Consequences

- x86-64-v3 is the default build ([0004](0004-three-processor-variants.md)).
- Code that decides something makes no call to the system, and nothing that works only on x86 is added without a plain version beside it.
- Four computers and one with NVIDIA are wanted for tests. Two or three are missing, and nobody has the one with NVIDIA.
- The website names a program for writing the USB key once a key written with it has started a computer. balenaEtcher is tested first.
- Macs with M1 and M2 were added later ([0011](0011-macs-with-apple-chips.md)). The Mac for them is bought once Beonux starts in a virtual machine.

## Evidence

`mkosi.conf.d/x86-64.conf`, `docs/HARDWARE.md`, `docs/MAC.md`, `scripts/check-start-drivers.py` and `tests/test_start_drivers.py`.
