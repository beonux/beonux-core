# A security key can sign a person in

- Status: Accepted, the key is built
- Date: 2026-12-30
- Plan: D221, D222, D223

## Context

The owner wants fingerprints in 0.0.1, but no reader has been tried yet. They do have a security key.

## Decision

`pam-u2f` and `libfido2` let a security key sign in and unlock the screen. This is off until the person adds a key, and the password always works. `libgusb` and `libcbor` are needed for that. `fprintd` and `libfprint` come with it; the page for fingerprints stays hidden until it has worked with a real reader.

## Consequences

- 0.0.1 does not wait for the fingerprint.
- The disk still opens with its passphrase.
- A lost key locks nobody out.
- The sign-in screen asks for the key only after a press on its button. While the system waits for a touch, it takes no password, so a key that stays plugged in would keep its owner out.
- Many small USB readers have a chip that Linux has no driver for.

## Evidence

`mkosi.conf` and `tests/test_sign_in_keys.py`. P1.54 names what was tried, and what still needs a real key.
