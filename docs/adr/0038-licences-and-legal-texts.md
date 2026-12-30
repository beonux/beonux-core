# The software is open source, the name and the icons are protected

- Status: Accepted
- Date: 2026-12-30
- Plan: D15, D16, D106, D157, D171, D175, D176

## Context

Beonux is made of our own code, our artwork and the work of many others. A person must be able to see what they may do with each.

## Decision

Our own code is under MIT or Apache-2.0. Artwork and parts of others keep their terms. The icons, the logo and the name are protected. The source of every part whose licence asks for it is published beside each release. Security problems are reported through GitHub's private form.

## Consequences

- The Terms and the Privacy Policy go to the owner once each statement was checked against the finished image. Sebastien Rousseau is named there as responsible.
- A build stops when a part has no licence text.
- The typography site names its licences instead of "All rights reserved".

## Evidence

`LICENSE`, `REUSE.toml`, `licences/README.md`, `scripts/licences.py`, `scripts/collect-sources.py` and `SECURITY.md`.
