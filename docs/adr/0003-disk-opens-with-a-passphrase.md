# The disk opens with a passphrase; the TPM comes later

- Status: Accepted
- Date: 2026-12-26
- Plan: D3, D34, D144

## Context

A lost laptop must not give away its files. Opening the disk with the TPM chip is comfortable, and safe only when Secure Boot protects the start.

## Decision

The installer makes a LUKS2 disk with a passphrase and a recovery key. Opening it with the TPM, bound to PCR 7 and a signed PCR 11 policy, comes after 0.0.1. The passphrase stays.

## Consequences

- A person types the passphrase at each start.
- Somebody who loses both the passphrase and the recovery key loses the files. Nobody can help them, and the installer says so.

## Evidence

`cli/beonux-install`, and the image test `install`, which opens the disk with each of the two.
