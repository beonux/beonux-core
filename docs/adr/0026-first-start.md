# The first start asks little, and asks for a new password

- Status: Accepted
- Date: 2026-12-29
- Plan: D51, D52, D55, D61, D87, D117, D154, D156

## Context

The first idea was a page that asks for a name before anything else. The owner replaced it.

## Decision

Every image has the account `beonux` with a known password, and starts at the login screen. The first sign-in asks for a new password and does not go on without one. A short welcome opens then, and asks for the city of the clock. What's New opens only after an update. The goal is a login picture in less than 10 seconds.

## Consequences

- The first password is public, so it must stop working at the first sign-in, and nothing listens on the network before then.
- A password has 8 characters or more, 12 are advised, and there is no upper limit.
- Weather starts in London. When nothing is connected, the Network page opens by itself.
- The start options keep a serial port from turning the picture into text. We build one library of plymouth ourselves until Arch ships a repaired one.

## Evidence

`mkosi.extra/usr/libexec/beonux-first-login`, `mkosi.extra/etc/security/pwquality.conf.d/beonux.conf`, `packages/beonux-plymouthd/`, `tests/test_boot_policy.py` and `scripts/vm_password.py`.
