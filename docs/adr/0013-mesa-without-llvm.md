# Mesa stays the one of Arch for the launch

- Status: Accepted
- Date: 2026-12-27
- Plan: D74

## Context

The Mesa of Arch loads LLVM into every program that draws with OpenGL. In the window manager that is 24.5 MB.

## Decision

The launch uses the Mesa of Arch. A build of our own without LLVM is not part of it. It would be a new decision, after a test on real cards.

## Consequences

- A build of our own would be one more package to keep up, and slow on a computer without a usable graphics card.
- The limits of the window manager, 50 MB in total, hold with the Mesa of Arch: 43.2 MB in the image test of 31 December 2026.

## Evidence

The plan, D74 and D83. `budgets.toml`, which the image test `signin` holds.
