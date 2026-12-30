# Beonux has a font family of its own

- Status: Accepted
- Date: 2026-12-29
- Plan: D65, D67, D68, D90, D130

## Context

The owner wanted the widths, weights and styles that San Francisco offers, in our own drawings.

## Decision

beonux-fonts builds the family. Beonux Display comes first and sets the large titles. The golden ratio sets the text sizes, the widths, and the curves and the x of the title font. Reading text keeps the heights and spaces of Inter. Normal text has a whole x; the one with four arms is for titles only.

## Consequences

- 0.0.1 waits for the whole family.
- No font file of Apple is opened.
- "Beonux" is a Reserved Font Name, so a changed font needs another name.

## Evidence

[beonux-fonts](https://github.com/beonux/beonux-fonts), `docs/TYPOGRAPHY.md` and `tests/test_fonts.py`.
