# Terminal is repaired before the release

- Status: Accepted
- Date: 2027-01-01
- Plan: D312

## Context

Beonux Terminal has a limit of 40 MB for its own memory. Eight tabs that wrote without a pause had 48.2 MB after 19 minutes, and it was still rising. The history of a tab left holes in the memory. A repair was written and measured, and it changes the engine of the program a few hours before the image is frozen. Two sessions had agreed to keep it for 0.0.2.

## Decision

The repair is in 0.0.1. The image waits for it, and not the other way round.

## Consequences

- One more image is built and tested, and the hour of the freeze may move.
- The change is read by a session that did not write it. The long run is repeated on the image, and the history, the selection, the search and the restored tabs are tried by hand.
- An image without the repair is not put forward for the release.

## Evidence

The owner's words in the session, 2027-01-01, about 00:30: "Terminal must be repaired for 0.0.1 no matter what". The measurements are of beonux-a9 on image 0.0.1-dev.281 and of beonux-terminal on the GEEKOM, 2026-12-31.
