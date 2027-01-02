# Macs with M1 and M2 get an image of their own

- Status: Accepted
- Date: 2026-12-30
- Plan: D184, D185, D186

## Context

Linux runs well on M1 and M2 through the work of Asahi Linux. M3 has no accelerated graphics there yet, and M4 and M5 cannot be installed.

## Decision

A second image for ARM is a part of 0.0.1. It is built from Arch Linux ARM and asahi-alarm, with the kernel of Asahi Linux.

## Consequences

- The ARM disk now has a separate development build and test workflow. [Decision 0048](0048-first-release-for-pcs-with-our-own-key.md) schedules it after the first PC and Intel Mac release.
- These Macs have no Secure Boot for Linux, so our protection begins later in the start than on a PC.
- The kernel lacks lockdown (F397). We will build it ourselves with lockdown on, once the image starts.

## Evidence

`mkosi.conf.d/arm64.conf`, `mkosi.profiles/arm64/`, `.github/workflows/build-arm.yml`.
