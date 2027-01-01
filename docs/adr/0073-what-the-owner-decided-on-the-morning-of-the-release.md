# What the owner decided on the morning of the release

- Status: Accepted
- Date: 2027-01-01
- Plan: D318, D319, D320, D321, D322, D323, D324

## Context

The night of 31 December left questions that only the owner can answer: what the file is called, what we promise about updates, a few texts, and the day. A first try of the way back with really signed versions would need a second signed version, and there is only one.

## Decision

- **Day.** 0.0.1 is signed on 1 January 2027 and published on 2 January.
- **File.** The image for a stick is called `beonux-v0.0.1.raw.xz`. The files for updates keep the name that an update looks for.
- **The way back.** No text of 0.0.1 promises that a person can take an update back. What was tried stays: if a new version does not start, the computer starts the one before, and we have tested this in virtual computers.
- **Texts in the system.** The sign-in screen names the first password while it counts, the welcome window tells French people where the language is, and the start screen speaks French. System Settings has new words for a keyboard, for an app that is open, for a VPN that goes off and for a change to the people of a computer.
- **What it cannot do yet.** The fourth highlight of the release says that it was tried in virtual computers only, and that NVIDIA cards and Macs with an M chip are not supported yet.
- **Repair.** Adding a security key in System Settings is repaired in 0.0.1.
- **Two screens.** The second screen extends the first. There is one dock, on the main screen, and a person chooses that screen in System Settings.

## Consequences

- The button that goes back and its manual pages stay; only the promise leaves. It returns with 0.0.2, when two signed versions exist.
- The choice of the main screen belongs to the shell, so System Settings shows it only when the shell knows it.

## Evidence

The owner's answers by form on 2027-01-01, between 09:35 and 09:42, and two messages that morning: "this repair must go in this release" and "the second plug screen extends the main screen by default". `tests/test_sign_image.py`, `tests/test_release.py`, `tests/test_generators.py`, and `layout-resolver.test.mjs` in beonux-shell. One dock on two screens has not been seen yet.
