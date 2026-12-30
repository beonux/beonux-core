# Beonux has a window manager of its own

- Status: Accepted
- Date: 2026-12-27
- Plan: D7, D70

## Context

Beonux began with niri. The owner wants hot corners, the shortcut sign and a limit on memory that niri was not made for.

## Decision

The window manager is beonux-makiniri. The layout is decided in Rust, apart from what draws it, and also runs in an app for macOS. The code of niri is not copied.

## Consequences

- We maintain it ourselves, including its faults.
- It may use 50 MB of memory in total.

## Evidence

[beonux-makiniri](https://github.com/beonux/beonux-makiniri), and the image test `signin`.
