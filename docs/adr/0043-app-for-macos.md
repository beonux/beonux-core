# An app for macOS puts Beonux beside it

- Status: Accepted, not built yet
- Date: 2026-12-30
- Plan: D180, D181, D182

## Context

The question was how Beonux gets onto a Mac without a USB key. The owner chose "Real start beside macOS" and "It stays, side by side".

## Decision

An app with a window makes room, fetches Beonux and writes it beside macOS. It is a real start and not a window in macOS. It has a repository of its own, beonux-mac.

## Consequences

- It is in 0.0.1 only once it is proved on a real MacBook Air.
- Until now it was tried only on a disk that is a file.

## Evidence

[beonux-mac](https://github.com/beonux/beonux-mac), its README and tests.
