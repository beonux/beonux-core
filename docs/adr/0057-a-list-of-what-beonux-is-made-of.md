# A list of what Beonux is made of

- Status: Accepted
- Date: 2026-12-31
- Plan: D271, D272, D273

## Context

The image has 679 packages, and 247 libraries inside our own programs. A list with their licences was in the image, but nobody could search it, and it did not say what a part does or why it is there. Some parts were there for no reason: a second updater that Beonux never used, a service that had no rules to work with, files for building programs, and texts in languages that cannot be chosen. The owner asked for an inventory of all dependencies, for unneeded ones to go, and for a fast search over the list, on the website and in Beonux.

## Decision

- `parts.toml` says in plain words, in English and French, what each part does that we ask for, and why it is there. `scripts/inventory.py` joins it with what the system knows and writes `inventory.json` into the image and beside it.
- A package without its words fails a test, and so do words without a package.
- The format, the rules of the search and its tests live in a public repository of their own, `beonux-inventory`, so that the website and System Settings find the same.
- The search works without a network. The local assistant may only choose from what the search found, and never writes facts.
- A newer list is a file of each release, under the same two signatures as an update. Beonux gets it when a person presses a button for it, or together with an update that they asked for. It never asks for it by itself.
- A part leaves the image when nobody would miss it. What a person could miss goes to the owner first.

## Consequences

- The search field in System Settings and the one on the website answer from the same file.
- Adding a package now takes two sentences that a person can read.
- The privacy text gets one more sentence, about the button. The owner approved it on 2026-12-31.

## Evidence

`tests/test_inventory.py` compares `parts.toml` with every file of mkosi. The first list was made from image 0.0.1-dev.259: 932 parts.
