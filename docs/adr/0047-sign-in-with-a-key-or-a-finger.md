# A security key can sign a person in

- Status: Accepted, not built yet
- Date: 2026-12-30
- Plan: D221, D222

## Context

The owner wants fingerprints in 0.0.1, but nobody who works on Beonux has a reader. They do have a security key.

## Decision

`pam-u2f` and `libfido2` let a security key sign in and unlock the screen. This is off until the person adds a key, and the password always works. `fprintd` and `libfprint` come with it; the page for fingerprints stays hidden until it has worked with a real reader.

## Consequences

- 0.0.1 does not wait for the fingerprint.
- The disk still opens with its passphrase.
- A lost key locks nobody out.

## Evidence

None yet. P1.54 names the tests.
