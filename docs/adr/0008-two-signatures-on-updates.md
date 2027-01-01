# An update needs two signatures

- Status: Accepted
- Date: 2026-12-30
- Plan: D136, D173, D179

## Context

Whoever can sign an update controls every computer that takes it. A quantum computer could one day forge the signatures in common use.

## Decision

`SHA256SUMS` carries an OpenPGP signature with Ed25519 and one with ML-DSA-87 (FIPS 204). The updater installs nothing unless both are right. The owner made both keys on 2026-12-30 and keeps them in a password database, never in CI.

## Consequences

- A release cannot be signed without the owner.
- If both keys are lost, installed computers accept no more updates from us and have to be installed again.

## Evidence

`scripts/sign-release.sh`, `scripts/sign-list.sh`, `docs/RELEASE-CHECKS.md`, `tests/test_update_signing.py`, and the image test `update`.
