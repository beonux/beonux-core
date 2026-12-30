# Beonux makes its own apps for pictures, films and music

- Status: Accepted
- Date: 2026-12-30
- Plan: D88, D97, D98, D99, D138, D140, D151, D155, D162, D169, D170, D189

## Context

The first decision named three programs of others. The owner then asked for three public repositories of our own, "all fully done for v0.0.1", that share as much code as possible and can be used on other systems.

## Decision

They are Preview, Audio Player and Video Player, in beonux-preview, beonux-music and beonux-video. What they share is in beonux-common, under MIT or Apache-2.0. All three are in 0.0.1. The music app is built on the owner's own player.

## Consequences

- Preview is under GPL-3.0-or-later, because poppler is under the GPL. It shows what a file says about itself, and opens the photos of phones.
- The names on the screen are not the names of the repositories. In French they are Lecteur audio and Lecteur vidéo.
- The screen stays awake while a film runs, and the bar shows it. The window takes the shape of the film.
- Films and songs in patented formats play from the start, as in Arch Linux. A format is taken out quickly if somebody with a right to it objects. No lawyer has looked at this.

## Evidence

`packages/beonux-preview/PKGBUILD`, `packages/beonux-music/PKGBUILD`, `packages/beonux-video/PKGBUILD`, `scripts/vm_preview.py`, `scripts/vm_music.py` and `scripts/vm_video.py`.
