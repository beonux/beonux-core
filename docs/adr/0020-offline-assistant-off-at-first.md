# The assistant works on the computer and is off at first

- Status: Accepted
- Date: 2026-12-30
- Plan: D26, D49, D50, D54, D56, D108, D124, D197

## Context

The owner wants System Settings to lead with an assistant: people ask in their own words, get the setting itself or a checked repair, and choose what changes.

## Decision

It runs on the computer and sends nothing. It listens on a private socket, never on a port. It is off until the person says yes. It can only name settings and checks from a fixed list, and code, not the model, makes the change. Its name is Beonux, and "Beonux AI" where that could be confused with the system.

## Consequences

- The model is loaded for a question and leaves the memory after it.
- The model comes with the installer and goes onto the data partition, because it does not fit beside the system.
- The launcher finds files only once "Read your files" is on. The index service of GNOME is not in 0.0.1.
- The launcher keeps no questions to the assistant in its history.
- How large the model may become, and whether a microphone may listen all the time, is open.

## Evidence

`packages/beonux-ai/PKGBUILD`, `mkosi.extra/usr/libexec/beonux-ask`, `tests/test_ai_search.py` and `scripts/hide-global-search.py`.
