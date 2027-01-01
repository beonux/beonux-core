# What the owner decided on the day of signing

- Status: Accepted
- Date: 2027-01-01
- Plan: D325, D326, D327, D328, D329, D330, D331

## Context

The owner looked at image dev.299 on the morning of 1 January 2027, tried a real security key on it, and answered what the forms of the night had left open.

## Decision

- **A disc as well.** Some programs for virtual computers take only an `.iso`. The image gets the header of a disc in the free space behind its partition table, so one file starts from a stick and from a disc drive. The release has the same bytes under two names, and both are signed.
- **Plain words.** The website says that Macs with an M chip come later. The privacy text says what the store of apps learns.
- **Passkey stays.** The test with a real key passed, so the app is part of 0.0.1.
- **One size of icon.** An app that brings its own picture stands on the tile of Beonux, in the dock, the launcher, folders, messages and the lock screen.
- **Windows of our apps.** Audio Player and Video Player open in the row, and float once something plays. Calculator is as wide as its keys need. Calendar and Preview get the layout that the owner asked for.
- **The words.** All 76 wordings for the release are approved, in English and French.
- **Terminal first.** Terminal shows its sessions in a list at the left. The release waits for it, which moves the date.

## Consequences

- Nothing can be written to a disc, so what a person changes is kept in memory and is gone when the computer stops. `docs/LIVE-ISO.md` says so.
- The window manager reads rules that follow the title of a window and can set its width.
- We wrote the header ourselves, because the tool that would do it is newer than the one on GitHub's computers, and a further program was not wanted.
- Every picture that shows Terminal is looked at again, and its manual is written again. Its keys stay, so the image tests stay as well.
- What the test of the key did not show stays open: a real security chip, a key that asks for its PIN, and Beonux directly on a PC.

## Evidence

The owner's answers by form and messages on 2027-01-01, between 10:20 and 12:35. `tests/test_disc_header.py`, `tests/test_vm_disc.py`, `tests/test_passkey_package.py`, `app-plate.test.mjs` in beonux-shell, and `linux/tests/rules_test.py` in beonux-makiniri. The image test `disc` started Beonux from a virtual disc and installed it in CI run 53132749145; the installed disk then failed on F584, which is repaired.
