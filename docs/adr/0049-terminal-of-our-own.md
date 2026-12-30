# Beonux has a terminal of its own

- Status: Accepted
- Date: 2026-12-30
- Plan: D238, D239

## Context

The image came with kitty. It is a good terminal, and not one of ours: it does not follow our look, our keys and our touch rules by itself, and it does not say when a command waits for a person.

## Decision

Beonux Terminal, written in Rust, is the terminal of Beonux from the first release on. The owner said: "The release waits for it". Ideas came from other terminals, no code did. It has a public repository, `beonux/beonux-terminal`, and may use the crate `rustix`. Its engine also becomes a library for macOS.

It draws with the graphics chip only, uses at most 5 % of one processor core, and has to be able to run on a Raspberry Pi.

## Consequences

- kitty leaves the image. Alacritty stays as the second terminal.
- One small crate for macOS holds the unsafe code that a C interface needs ([ADR 0050](0050-no-unsafe-code.md)).
- It has not run on a Raspberry Pi yet. It is compiled for one.

## Evidence

22 tests of the window pass on the GEEKOM A9. On macOS the library builds and its tests pass at GitHub. The limits are measured by `make bench` of beonux-terminal.
