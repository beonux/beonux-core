# Beonux keeps passkeys itself

- Status: Accepted
- Date: 2026-12-29
- Plan: D118, D125, D134, D152

## Context

The owner asked for passkeys, and wanted a store of our own: "create it completely and when fully finished and tested then propose it to this community".

## Decision

beonux-passkey keeps them, on computers with a security chip. It is public, under MIT or Apache-2.0. In 0.0.1 they are for websites only, also with security keys and phones.

## Consequences

- It stays in 0.0.1 only if a real sign-in on a website works.
- The project credentialsd is offered the store once it is finished and tested.
- A computer without a security chip cannot keep passkeys.

## Evidence

`packages/beonux-passkey/PKGBUILD`, `tests/test_passkey_package.py` and [beonux-passkey](https://github.com/beonux/beonux-passkey).
