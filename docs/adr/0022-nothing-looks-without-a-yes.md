# Nobody looks at the screen without a yes

- Status: Accepted
- Date: 2026-12-29
- Plan: D31, D129, D142, D166

## Context

A shared screen, a picture of a window or a program in the background can show what a person did not mean to show.

## Decision

Only the programs that the settings name may take pictures of the screen. Screens are shared through `xdg-desktop-portal-wlr`. The person chooses there what the others see. The password window is never in a shared picture, whatever the switch for messages says.

## Consequences

- A program of the same person that wants to get around this still can. Only a sandbox is a wall.
- Input methods for Chinese and Japanese, asked in the same form, are not in the first image.

## Evidence

`pictures-by` in `mkosi.extra/usr/share/beonux/niri/config.kdl`, `mkosi.extra/etc/xdg/xdg-desktop-portal-wlr/config` and `scripts/vm_portals.py`.
