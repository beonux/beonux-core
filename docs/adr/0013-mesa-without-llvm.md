# Mesa stays the one of Arch for the launch

- Status: Open
- Date: 2026-12-27
- Plan: D74

## Context

The Mesa of Arch loads LLVM into every program that draws with OpenGL. In the window manager that is 24.5 MB.

## Decision

The launch uses the Mesa of Arch. After it, our own build of the same release without LLVM is the recommendation, if a test on real cards confirms it. This is still open.

## Consequences

- The goal of 50 MB in total for the window manager is out of reach with the Mesa of Arch.
- A build of our own would be one more package to keep up, and slow on a computer without a usable graphics card.
- Nothing of it is built or tested yet.

## Evidence

The plan, D74 and D83.
