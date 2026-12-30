# The interface is made of SVG only

- Status: Accepted
- Date: 2026-12-30
- Plan: D259

## Context

The owner saw soft edges in pictures of Beonux and asked for "true svg so no pixelisation", then: "all UI elements MUST be svg only".

## Decision

Every symbol and every control is an SVG or is drawn by the program as a shape, at the size and scale of the screen it is on. An SVG with a picture made of points inside does not count.

## Consequences

- The build of the shell stops at a PNG, JPG, GIF, WebP, BMP or ICO file.
- Photos, wallpapers and pictures of the screen are no part of this.
- Plymouth, which draws the start screen before the desktop, reads only PNG. Its pictures are made from our SVG files, in two sizes.
- An app that brings only a PNG as its own symbol still shows that PNG. We do not redraw the marks of others.
- Pictures of Beonux are made at 200 % and never enlarged.

## Evidence

`only_vectors` in `scripts/build.py` of [beonux-shell](https://github.com/beonux/beonux-shell), and its test.
