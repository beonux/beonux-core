# The window manager stands on Smithay and stays small

- Status: Accepted
- Date: 2026-12-28
- Plan: D69, D72, D73, D83

## Context

Beonux has a window manager of its own ([0005](0005-own-window-manager.md)). It has to speak Wayland to programs and drive screens and input. The first idea was a niri of our own, with a short series of patches.

## Decision

It is built on Smithay, a library in Rust. The owner: "Yes only if it is absolutely necessary and the best". The patched niri is given up. The first image has our window manager, and waits for all of it, screen sharing and input methods included. Of the memory, our share (PSS) may be 80 MB. The 25 MB that it writes itself are a firm limit.

## Consequences

- Smithay brings 111 packages at the commit that was looked at. Thin bindings alone would bring 77.
- The commit that niri uses is not taken, because it brings a package with two advisories.
- The first image comes later than with niri.

## Evidence

`0003-smithay.md` in the records of [beonux-makiniri](https://github.com/beonux/beonux-makiniri), and `tests/test_window_manager.py`.
