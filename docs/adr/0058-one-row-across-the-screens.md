# One row of windows across the screens

- Status: Accepted
- Date: 2026-12-31
- Plan: D274, D275

## Context

Until now each screen had its own row of windows ([0014](0014-window-border-and-pill.md), D113). The owner drew something else for the website and asked for it in Beonux: with three windows of a quarter, a half and a half on the laptop, the rest of the third shows on the display beside it. Scrolling goes from one screen to the other and back, and a new window can open on either.

## Decision

- One row of windows runs through all screens that stand side by side. It is on from the start.
- A switch in System Settings, Displays, gives each screen its own row again.
- The window in use stands whole on one screen: the one with its larger part, or at about equal parts the one in the direction of the key.
- A new window opens to the right of the one in use.
- Screens share a row when the next one begins exactly where the one before ends, and their shared height is at least half of the smaller one. Others keep a row each.
- A quarter of the screen is one of the widths, beside a half, about two thirds and all of it.
- The app for the Mac keeps a row for each display.

## Consequences

- A window can be cut by the edge of a screen, and continues on the next.
- 0.0.1 waits for this, as it waits for the scores (D276).

## Evidence

`linux/tests/across_test.py` in beonux-makiniri plays the owner's drawing on two simulated screens, with the key, a click, a new window, the switch and the cable. It fails with the program before. Nobody has tried it on two real screens yet.
