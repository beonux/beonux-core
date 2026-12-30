# An agent asks each time, and the person can always stop it

- Status: Accepted
- Date: 2026-12-30
- Plan: D164, D172, D178, D196

## Context

An agent is a program that works for a person. It can be wrong, or be misled by what it reads on the screen.

## Decision

Agents may see the screen, click and type through the window manager. This is off until a person switches it on. Beonux asks every time, and there is no "always allow". Stop stays in the bar. An agent pauses when the person touches a key or the pointer. It asks once more before it sees or types into a terminal.

## Consequences

- Work that needs many permissions is slower.
- The goals decided with it are less than 1 GB of memory after sign-in, and 0.1 s until a window of our own apps opens. They are goals, not measurements.

## Evidence

`linux/tests/agent_test.py`, `linux/tests/acts_test.py` and `crates/makiniri-rules/proofs/anneal/agent/` in [beonux-makiniri](https://github.com/beonux/beonux-makiniri).
