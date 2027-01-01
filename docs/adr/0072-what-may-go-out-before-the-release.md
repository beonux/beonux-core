# What may go out before the release, and from which commit

- Status: Accepted
- Date: 2027-01-01
- Plan: D317

## Context

Beonux brings the short commands of dotfiles 0.2.583, which was not public yet. It needs four small programs, dot-ai, dot-ui, dot-mcp and dot-policy, and each of them has a repository of its own. A release can only be built from what everybody can fetch.

Another reading found that a tag on an older commit of `main` would have been accepted, although nobody had looked at that commit there.

## Decision

- **dotfiles first.** dotfiles 0.2.583 and its four programs may be published once all their checks are green. The owner starts the command.
- **Green, and on main.** A tag of beonux-core makes a release only when the checks of that very commit passed on `main`. The program that signs looks again, and also at open issues and alerts, before it asks for a password.

## Consequences

- An image that is put forward holds 0.2.583 only after it is public. Until then it keeps 0.2.582.
- After the merge the owner waits for the checks, about fifteen minutes, and tags then.

## Evidence

The owner's answer by form, 2027-01-01, about 01:10: "Yes, when all is green (Recommended)". `preflight` and `unchecked` in `scripts/release.py`, `tests/test_release.py` and `tests/test_sign_release.py`.
