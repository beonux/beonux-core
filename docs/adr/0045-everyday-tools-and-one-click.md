# Everyday tools come with Beonux, large programs with one click

- Status: Accepted
- Date: 2026-12-30
- Plan: D202, D203, D204, D205, D206, D207, D208, D209

## Context

The owner named a list of programs that should be there after installing, asked that they take no needless space, and that people go on typing the commands they know.

## Decision

Ten small tools join the image. The commands people type are the ones written in Rust. Zed, Nushell, Helix, Zellij, Atuin, RustDesk, WordCraft, GridCraft, DeckCraft and PdfCraft stand on a page of System Settings and install with one press. The general part of the owner's dotfiles is on for everybody, once its own profile is ready.

## Consequences

- `xwayland-satellite`, `paru` and `xdg-desktop-portal-gnome` stay out.
- Scripts of the system still find the GNU tools, because some packages need them.
- What installs with one press comes from its maker or from Flathub, and is not checked by us beyond its checksum.
- Nothing private from the dotfiles goes into an image.

## Evidence

`mkosi.conf`, `packages/beonux-coreutils/PKGBUILD` and the page Apps of [beonux-settings](https://github.com/beonux/beonux-settings).
