# Every text reaches 7 to 1

- Status: Accepted
- Date: 2026-12-31
- Plan: D264

## Context

The design guide asks for a contrast of 7 to 1 ([0016](0016-design-from-one-guide.md)), and its colours have it. Nobody had measured what happens when a text is made paler where it stands, or stands on a ground that lets the picture through. Measured on 31 December, that took text down to 3.1 to 1 in places. The owner: "You MUST ensure 100% AAA. and color ratio compliance everywhere!"

## Decision

- Text has 7 to 1 against the ground it really stands on, light and dark, over the brightest and the darkest of our wallpapers. Large text has 4.5 to 1. Symbols and lines that carry a meaning have 3 to 1.
- What cannot be used at the moment, and pure decoration, are free of this.
- Terminal has a solid ground. At 88 % its letters fell to 5.6 to 1 over a dark picture and to 5.8 over a light one.
- On the sign-in picture words are white. An error there is not red, but said in words.

## Consequences

- Terminal no longer shows the picture behind it. A look that is see-through needs a ground on which 7 to 1 still holds.
- The rule covers what Beonux draws. Apps of others, such as Chrome, Files and the store, draw their own colours.
- Read from the screen on that day: the pages of System Settings, the start screen and the menu of the update window. The launcher, the control centre, the notifications and the apps looked right and were not measured.

## Evidence

`panel-contrast.test.mjs` in [beonux-shell](https://github.com/beonux/beonux-shell), and `test_words_on_the_bare_picture_of_the_sign_in_screen_are_ink` in this repository. Their values are calculated from the colours. F467 names what was read from a screen.
