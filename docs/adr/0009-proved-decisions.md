# Decisions that can destroy something are proved

- Status: Accepted
- Date: 2026-12-26
- Plan: D37

## Context

A test shows that some cases are right. Which disk may be erased and which version may start deserve more.

## Decision

These decisions stand in beonux-decisions, small functions in Rust that Anneal checks against their specification in Lean. The installer and the updater call them and decide nothing of that kind by themselves.

## Consequences

- A new decision takes longer to write.
- The other Lean models in `proofs/` describe ideas and have no link to the code that ships (F75). They are not evidence for it.

## Evidence

[beonux-decisions](https://github.com/beonux/beonux-decisions), and `proofs/`.
