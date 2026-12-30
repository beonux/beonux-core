# Every window shows where it is held

- Status: Accepted
- Date: 2026-12-30
- Plan: D258

## Context

A window has no buttons (D77, [record 0014](0014-window-border-and-pill.md)). What can be done with it stood in a pill that came when the pointer rested on the top edge. Nothing on the screen said so. The owner: "there are still a too big assumptions that any users will know how to control Windows".

## Decision

This changes record 0014 for the pill. A small bar in the middle of the top edge is always there. A click or a tap on it opens the pill at once, and the pill stays until something is chosen or a press falls elsewhere. Pulling the bar, or the pill, moves the window. The offers are in the words of a person: Width, Keep in view, Hide, Close. Each shows its key. The program below the bar hears nothing of a press on it.

## Consequences

- Welcome has one line about the bar.
- Windows of the desktop itself lose their buttons too. Escape closes them.
- "Float" is no longer in the pill: pulling the window does it, and its key stays.
- The top 21 units in the middle of a window belong to the bar, 44 for a finger. An app cannot be clicked there.
- The bar is on a picture of the screen, and not on a picture of one window.
- A window that fills the screen has no bar. Its keys work.

## Evidence

`linux/tests/pill_test.py` in [beonux-makiniri](https://github.com/beonux/beonux-makiniri), and `test_a_window_of_the_desktop_has_no_buttons_of_its_own` in [beonux-shell](https://github.com/beonux/beonux-shell).
