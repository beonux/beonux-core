# Each part has a repository of its own

- Status: Accepted
- Date: 2026-12-30
- Plan: D13, D14, D24, D41, D71, D93, D120, D133, D147, D190, D191

## Context

Beonux began in one repository and was split. The plan still lists the layout as a question and recommends to record the split as it was made.

## Decision

The image is beonux-core, and the library of proved decisions beonux-decisions. The window manager and the QR library joined the organisation as beonux-makiniri and beonux-qr. beonux-i18n holds the list of words, the French style rules and one check, while the texts stay beside their code. beonux-builder, beonux-calamares and beonux-iso are archived.

## Consequences

- Programs pin beonux-decisions by commit, so a change there needs one more commit in each repository that uses it.
- `main` is protected in every repository: checks must pass, and no second review is asked. The owner runs the script that does it.
- `main` stays empty before the first release, except in `.github`, which GitHub shows as the page of the organisation.

## Evidence

`docs/ECOSYSTEM.md`, `scripts/ecosystem.py` and `tests/test_ecosystem.py`.
