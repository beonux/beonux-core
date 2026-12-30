# The owner signs the image that GitHub tested

- Status: Accepted
- Date: 2026-12-30
- Plan: D242, D243, D244, D245

## Context

[ADR 0048](0048-first-release-for-pcs-with-our-own-key.md) had the owner build the image on a computer of their own. The tests at GitHub then say nothing about the very file that people download, and neither does GitHub's proof of its origin.

## Decision

GitHub builds the image, tests it and records where it came from. The owner takes that image, puts their signature for Secure Boot on its start files, and signs the list of sums twice as before. This replaces the way of building in ADR 0048. The rest of that record stays.

The work of many days reaches `main` as one commit in each repository, signed by the owner. The single steps stay on `feat/v0.0.1`.

Beonux 0.0.1 does not support a computer whose firmware cannot add our key. The text there reads: "This computer cannot start Beonux 0.0.1 yet. Leave without saving; nothing has changed." It never asks anybody to turn Secure Boot off. On a Mac with a T2 chip there is no other way than "No Security" in Apple's own menu, and the guide says so, and how to undo it.

## Consequences

- Only the start files, the certificate and the image that holds them get new sums. Everything else has the sums of GitHub.
- The certificate lies alone in the folder `beonux-key` of the USB key, as a firmware takes any file without a word.
- The owner needs about six minutes for the signature on a PC like the GEEKOM A9.

## Evidence

On 2026-12-30 the image of CI run 52824704711 was signed with throwaway keys on the GEEKOM A9: 294 seconds, and the sums fit. In a virtual computer with the certificates of Microsoft it was refused before our certificate was added, started afterwards, and was refused again once it was removed. The firmware of a real maker has not been tried.
