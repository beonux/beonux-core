# An update starts only when the person starts it

- Status: Accepted
- Date: 2026-12-28
- Plan: D39, D91, D107, D111

## Context

The question was whether Beonux should ever install updates by itself. The owner, for 0.0.1: "no".

## Decision

A clear message says when an update is ready, and the person starts it. A rollback never moves to a newer version. Recovery is a part of 0.0.1.

## Consequences

- A person who ignores the message stays on an old version.
- What failed on this computer is not offered again ([0002](0002-health-before-approval.md)).

## Evidence

`mkosi.extra/usr/local/bin/beonux-update`, `packages/beonux-system-tools/PKGBUILD`, and `is_fallback` and `may_offer` in [beonux-decisions](https://github.com/beonux/beonux-decisions).
