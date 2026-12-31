# One terminal with a window

- Status: Accepted
- Date: 2026-12-31
- Plan: D298

## Context

[ADR 0049](0049-terminal-of-our-own.md) kept Alacritty as the second terminal. So the launcher showed two, and a person had to find out which one is meant for them.

## Decision

Alacritty leaves the image, with its colours and its licence text. Terminal, our own, is the only one with a window.

## Consequences

- If Terminal had a fault that keeps it from starting, no other terminal with a window would be there. The text consoles behind Control + Alt + F3 stay.
- A person who wants Alacritty can add it in a box of Distrobox.

## Evidence

The owner by form on 2026-12-31: "Take it out". beonux-terminal opened Terminal the same day with GL and Vulkan switched off: the window came and its 26 window tests passed. That was not on a Beonux image.
