# Super is for apps, Super and Alt is for the desktop

- Status: Accepted
- Date: 2026-12-28
- Plan: D115, D116, D121

## Context

People who come from a Mac know Command and C for copying. The owner: "Users will stay familliar with ⌘ C for copy etc".

## Decision

Super with a letter goes to the app, as Command does on a Mac. Super and Alt with a key is for windows and the desktop, and the Mac app has the same as Option and Command. Resting in a corner shows all windows, the windows of the app in use, or the desktop. Everything works by touch too.

## Consequences

- A few keys with Super alone still belong to the desktop, such as the launcher.
- The shortcut that was used is shown for a moment. It is on at first, and a switch turns it off.
- Our measure for touch is 44 by 44 pixels, and nothing may need hovering, a right click or a key.

## Evidence

`mkosi.extra/usr/share/beonux/niri/config.kdl`, `tests/test_text_keys.py` and `mkosi.extra/usr/share/beonux/theme/gtk-4.0/touch.css`.
