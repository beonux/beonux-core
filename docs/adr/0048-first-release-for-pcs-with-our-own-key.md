# The first release is for PCs, and starts with our own key

- Status: Accepted
- Date: 2026-12-30
- Plan: D144, D226, D228, D234

## Context

The owner wants a release ready by 1 January 2027. The Mac app has never run on a real Mac, and the image for M1 and M2 has no kernel of ours. Computers with Secure Boot know the key of Microsoft, not ours. An image that GitHub builds carries throwaway keys, because the owner's key never goes there.

## Decision

The first release is the image for PCs and for Macs with an Intel chip, started from a USB key. The Mac app and the image for M1 and M2 follow. The owner builds and signs this image on a computer of their own, and each person adds the key of Beonux to their computer once. Asking people to turn Secure Boot off was refused. A start file signed through Microsoft needs an outside review, so it was not chosen for this release.

Release, website, handbook and press page go online together, with real pictures of the released image.

## Consequences

- Each person has one more step before the first start, in a menu that differs from maker to maker. A guide leads through it.
- The proof of GitHub about who built a file does not cover an image that the owner builds. The owner's two signatures do.
- "Ready by" is an aim. The release goes out when the owner says so ([the release](0037-release-when-everything-is-ready.md)).

## Evidence

`scripts/build-release-image.sh` takes the keys, and the image test `secureboot` starts with throwaway ones. Nobody has added a key by hand on a real computer yet.
