# A new version must prove itself before it stays

- Status: Accepted
- Date: 2026-12-18
- Plan: D4

## Context

An update can start and still leave a person without a login screen.

## Decision

A new version gets three tries. `beonux-health.service` approves it only after the login screen has run without a restart. Otherwise the computer returns to the version before.

## Consequences

- A person may see up to three restarts before the old version is back.
- The check sees the login screen, not every program. What breaks later is not caught.

## Evidence

`mkosi.extra/usr/lib/systemd/system/beonux-health.service`, and the image tests `update`, `trial` and `rollback`.
