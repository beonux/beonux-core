# The scheduler of the kernel is chosen by a measurement

- Status: Open
- Date: 2026-12-18
- Plan: D5

## Context

The kernel can share out the processor with BORE or with EEVDF. There is no evidence yet for either.

## Decision

Both are measured on the computers that we test, and the better one is taken. This is still open: no computer has been measured yet. Until then the image has the kernel `linux-cachyos` with the scheduler that its makers chose, and this file stays open on purpose.

## Consequences

- Until then no text may claim that Beonux is faster because of its scheduler.

## Evidence

None yet. The plan, D5 and P0.5.
