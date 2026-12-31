# The release waits for Audio Player on the Mac

- Status: Accepted, not built yet
- Date: 2026-12-31
- Plan: D293, D294

## Context

Audio Player runs on Linux only. Its promise is that a damaged song reaches neither your files nor the network. On Linux, Landlock and seccomp keep it. macOS has neither.

## Decision

- Audio Player works on Linux and macOS, and version 0.0.1 goes out with both.
- On a Mac, the two programs that read songs run in Apple's App Sandbox. A profile of our own through `sandbox_init` would be tighter, but Apple calls that function deprecated.
- 0.0.1 also waits until the owner has read the French quotes of The Wiser One.

## Consequences

- The release needs an Apple Developer membership and a signature by the owner's own hand.
- The App Sandbox has no list of allowed kernel calls. The pages say so once the player has run on a Mac, and say nothing of a Mac before.

## Evidence

The owner by form on 2026-12-31: "0.0.1 waits for the Mac" and "0.0.1 waits for my reading". beonux-a9 had advised to bring the Mac in 0.0.2.
