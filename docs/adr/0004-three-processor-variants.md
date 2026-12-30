# Separate images for older and newer PC processors

- Status: Accepted
- Date: 2026-12-18
- Plan: D6

## Context

Newer processors run some programs faster when these are built for them. An image for the newest does not start on older ones.

## Decision

The recipes are x86-64-v3, x86-64-v4 and znver4. x86-64-v3 is the default, and the one that is built and tested for each change.

## Consequences

- Each more image has to be built, tested and signed.
- The other two have never been built in CI, because no runner there has such a processor (F72). They are not offered until that is solved.

## Evidence

`mkosi.profiles/`.
