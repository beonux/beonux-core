# How Audio Player comes to the Mac

- Status: Accepted, not built yet
- Date: 2026-12-31
- Plan: D295, D296, D297

## Context

[ADR 0063](0063-the-release-waits-for-the-mac-player.md) says that 0.0.1 waits for Audio Player on the Mac. The player uses GTK and GStreamer, which macOS does not have, and the media keys of a Mac need calls that only unsafe code can make.

## Decision

- The keys for play and pause work, and the song shows in the Mac's control centre. The crates `objc2-media-player`, `objc2`, `objc2-foundation`, `objc2-encode` and `block2` are approved by name for this, for the Mac only. One named file of ours may use unsafe code to call macOS.
- We build GTK, GStreamer and what they need from source for the app. Homebrew serves only for trials. Each tool for that build needs a yes by name. Meson has it, for building only.
- The app is for macOS 26 and later, on Apple processors. There is no build for Intel Macs.

## Consequences

- 0.0.1 waits longer. The owner knew that when they chose it.
- The control centre shows the song, artist, album, length and place. A cover needs two more crates, which nobody has asked for yet.
- No page promises more than this.

## Evidence

The owner answered three questions of beonux-a9 by form on 2026-12-31: "Yes, add it", "No, build them ourselves" and "macOS 26 and later".
