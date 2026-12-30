# The desktop has a limit for memory, and a laptop rests

- Status: Accepted
- Date: 2026-12-29
- Plan: D47, D123, D128, D165, D167

## Context

The owner: "500 MB it must be". The number has to be measured in the same way each time.

## Decision

Programs and the desktop may use less than 500 MB at rest, without the bookkeeping of the kernel, about 280 MB. A laptop on battery turns its screen off after 5 minutes and sleeps after 15. On the cable it does neither by itself.

## Consequences

- No protection is removed to reach the goal without asking the owner.
- A waiting terminal for fast windows was allowed below 40 MB. It took 111 and 150 MB, so there is none.
- systemd-homed and systemd-nsresourced are switched off.
- The goal is a limit for our tests and no promise to people.

## Evidence

`budgets.toml`, `scripts/vm_memory.py`, `mkosi.extra/usr/lib/systemd/system-preset/10-beonux.preset` and `mkosi.extra/usr/share/beonux/dms/settings.json`.
