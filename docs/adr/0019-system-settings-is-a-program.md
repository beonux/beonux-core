# System Settings is a program of its own

- Status: Accepted
- Date: 2026-12-29
- Plan: D44, D45, D64, D131, D135

## Context

The settings of the desktop were a part of the shell. There should be one place for them.

## Decision

System Settings is written in Rust, in beonux-settings, with GTK 4 through the `gtk4` crate alone. It replaces the settings of the shell once nothing is missing from it. It opens with the list beside the page, and has a narrow layout. The repository holds nothing else.

## Consequences

- GTK is an exception for this program and the test of the top bar: an exact version, a committed lockfile, and never in a core.
- Eleven settings of the old one had to come over first, such as sound devices and several displays.
- Shadows, corner styles, bar thickness, colour generators and animation curves are left out for good.
- Pages that a plugin brings along cannot show in it.

## Evidence

`packages/beonux-system-settings/PKGBUILD`, `scripts/check-settings-pages.py` and `tests/test_settings_pages.py`.
