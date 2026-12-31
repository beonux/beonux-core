# One even movement, and a small pop

- Status: Accepted
- Date: 2026-12-31
- Plan: D300

## Context

The owner found the sliding of windows "not smooth and fast enough" and asked for "a small pop animation when a new window come into the screen". The settings file named seven springs that beonux-makiniri never read. In truth a window began at its highest speed and only got slower, and a new window was there at once.

## Decision

- One curve moves all windows. The speed grows for 0.236 of the time, stays the same for 0.382 and falls for 0.382. The owner chose it on a film, as "Even glide".
- One window takes 236 ms, a whole view 382 ms.
- A new goal on the way adds a movement to those that still run, so neither place nor speed jumps.
- A window that opens, slides into sight or returns from the dock grows from 0.8 of its size and clear to full and solid in 382 ms. Between two screens it does not.
- Reduce Motion leaves all of it out.

## Consequences

- The springs are gone from the settings file.
- The websites show the same curve.

## Evidence

Tests in beonux-makiniri ebcc7b6 hold the curve, the parts of its time, the speed of a held key and the pop; its window tests pass on virtual screens. It has not been seen on a real screen yet, and the time for a picture with ten windows is not measured.
