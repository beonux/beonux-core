# Each new dependency is approved by name

- Status: Accepted
- Date: 2026-12-29
- Plan: D139

## Context

Every package that we add is code that we ship without having written it, with the people behind it.

## Decision

No package, library, tool of CI or base image is added without the owner's yes to its name, after seeing what it does and what it brings with it.

## Consequences

- Some features wait or are left out.
- We write more ourselves, and own its faults.

## Evidence

The decisions in the plan, and `tests/test_package_sources.py`.
