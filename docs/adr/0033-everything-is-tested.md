# Everything is tested, and what decides is proved

- Status: Accepted
- Date: 2026-12-30
- Plan: D30, D35, D81, D96, D119, D153, D174

## Context

The owner: "100% unit tests and benches is MANDATORY no compromise".

## Decision

Every repository has unit tests that reach every line, and benchmarks. Rust of our own is validated with Lean and Anneal. `ruff` checks the Python. Names of tests and functions follow one rule, after the published guidelines of Apple. A check of our own looks for tests that were lost, skipped or silenced.

## Consequences

- A proof stays only where it models code that ships. The copies in repositories without such code go; the owner agreed to that for the website, the handbook, the press room and the GitHub profile on 30 December 2026.
- In beonux-shell every name was to be changed, about 1,900 of them. Updates from Dux Shell are merged by hand from then on.
- Reaching every line does not show that every case is right.

## Evidence

`scripts/coverage.py`, `scripts/coverage.sh`, `scripts/check_names.py`, `ruff.toml` and `tests/test_security_fuzz_lean.py`.
