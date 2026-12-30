# Our apps look and work like one

- Status: Accepted
- Date: 2026-12-30
- Plan: D199, D200, D201, D214, D215, D220, D224, D225, D227, D229, D230, D231, D252, D255, D256

## Context

The players were drawn with skins first. The owner: "Ideally the top left corner would be the "b" logo where users can click/tap to see the player menu."

## Decision

Every app of ours has its menu under the "b" in the top left corner. The two players share one frame. The Audio Player has five colours of our own in place of skins. A clock, a calculator and a calendar are written by us in Rust, in the same way, and belong to 0.0.1. They work like the ones of macOS, and each also opens from the top bar. Preview is the only app for PDFs.

Buttons, fields, choices, lists and tabs follow one standard, in every app, in the desktop and on the website. The rules are in `docs/CONTROLS.md` of beonux-common, and the controls in its crate `beonux-look`.

## Consequences

- Files is an app of GNOME and keeps its own menu in 0.0.1.
- Forms in a PDF cannot be filled in until Preview can do it.
- What they do is known from macOS; the design, the icons and the code are ours.
- The calendar keeps its events on the computer and does not follow an account.
- No skin of somebody else is shipped.
- An app that is not good enough by the last test waits for the next version.

## Evidence

[beonux-common](https://github.com/beonux/beonux-common) holds the menu; `mkosi.conf` has no Papers. The three small apps are not written yet.
