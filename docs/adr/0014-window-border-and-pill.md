# The border of a window says how its work stands

- Status: Accepted
- Date: 2026-12-28
- Plan: D43, D77, D79, D86, D89, D94, D113, D141

## Context

The first decision was red, yellow and green buttons on every title bar. The owner then asked for something else: "You must replace traditional window chrome with ambient status indicators and spatial/intent controls".

## Decision

Windows have no title bar of ours. Their border says whether the work in them is idle, runs, waits for a person or has failed. A pill offers two to four actions that fit the window. Windows that belong together are one cluster. A window that moves to another screen glides across, and each screen keeps its own row.

## Consequences

- The buttons of System Settings stay until the pill works, so that a mouse can always close a window.
- A window is put away with Super, and a window that is dragged by its own title bar pops out where it is dropped.
- The bar and the pill ship as they are in 0.0.1. A study with five to seven people comes after it and decides about 0.0.2.
- Spawn Agent starts the program that the person names in Settings. Opening Document Viewer again brings back its first window.

## Evidence

`linux/tests/pill_test.py` and `linux/tests/crossing_test.py` in [beonux-makiniri](https://github.com/beonux/beonux-makiniri).
