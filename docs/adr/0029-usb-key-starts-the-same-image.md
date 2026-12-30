# The USB key starts the image that is installed

- Status: Accepted
- Date: 2026-12-29
- Plan: D23, D104, D109, D163

## Context

beonux-iso built a separate live system, and beonux-calamares installed a different system from packages. So there were three ways to make a system.

## Decision

The USB key starts our own signed image. The installer writes the verified disk image. People download it from the releases page of beonux-core.

## Consequences

- The live system of beonux-iso and the shell script on the key are replaced.
- A check of the key by itself comes after 0.0.1.

## Evidence

`packages/beonux-install/PKGBUILD`, `cli/beonux-install/`, `docs/LIVE-ISO.md` and `scripts/vm_install.py`.
