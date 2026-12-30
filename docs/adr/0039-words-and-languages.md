# One calm voice, in English and French

- Status: Accepted
- Date: 2026-12-29
- Plan: D28, D53, D126

## Context

Many programs of different origin speak to a person here. No internal name and no raw error should reach people.

## Decision

All text is short, calm and plain. It says what happened and what to do next, in our own words. The name is written "Beonux" in text. Commands, packages, repositories and the account stay `beonux`. The French of System Settings is approved.

## Consequences

- Every message for success and for errors is reviewed.
- A text in a part of others may still sound different until it is replaced.

## Evidence

`scripts/check-name.py`, `tests/test_name.py`, `tests/test_localization.py` and `scripts/vm_text.py`.
