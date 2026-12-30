# NVIDIA drivers come as a signed extension

- Status: Accepted, not built yet
- Date: 2026-12-29
- Plan: D8, D145

## Context

The driver is large, has terms of its own, and only some computers need it.

## Decision

It is a signed system extension beside the image, and not a part of it.

## Consequences

- The base image stays the same for everybody.
- Nobody has tried it on a computer with such a card yet. Until then the documents may not promise it.

## Evidence

None yet; P1.9 in the plan.
