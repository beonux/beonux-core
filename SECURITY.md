# Reporting a security concern

Use the [private vulnerability report form](https://github.com/beonux/beonux-core/security/advisories/new). Do not post credentials, disk images, private keys or personal logs.

Include the image identifier, CPU profile, expected behaviour, observed behaviour and a minimal reproduction using disposable data. Distinguish an image built from source from a published release.

You will get an acknowledgement within 7 days, and an assessment with a plan or a fix within 30 days. The advisory names you unless you ask otherwise. Please give us that time before you make the problem public.

## Supported versions

Beonux has no release yet. Once it has, only the latest release gets fixes, and a fix comes as the next `0.0.x`.

## What we protect, and how to check it

- The [threat model](docs/THREAT_MODEL.md) says what Beonux defends against and what it does not.
- A release carries two signatures, one with OpenPGP and one with ML-DSA-87. The public key is in [KEYS.asc](KEYS.asc), with the fingerprint `E6A8 C8FD EBD4 A081 C22C 58F9 6BA7 11AF 81E1 56AE`.
- Every known weakness that is still open stands in section 6 of the [implementation plan](docs/IMPLEMENTATION-PLAN.md).
