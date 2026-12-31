# The manuals come with the release

- Status: Accepted
- Date: 2026-12-31
- Plan: D280, D281, D282

## Context

Every repository has a manual that is built and tested, and none is online: the handbook also tells how to install a file that nobody can download yet. The category for documents asks for a manual that is live. Two smaller questions were open as well: whether `make uninstall` may delete files, and five tools that were in use before each dependency needed a yes by name.

## Decision

- The manuals go online at docs.beonux.com together with 0.0.1. Until then a manual that is built and tested can count as 8 for documents.
- `make uninstall` in beonux-shell, beonux-plymouth, beonux-icons and beonux-ai deletes what `make install` put there: each file by its exact name, never a whole folder. A test shows that nothing else goes.
- Lighthouse, axe-core, picosvg, reuse and chardet stay. They check and build, and none of them is part of Beonux.

## Consequences

- Nobody can read a manual before the release, except in its repository.
- A file that a newer version adds has to be added to the list of `make uninstall` too, and the test finds one that is missing.

## Evidence

The owner answered all three in forms on 2026-12-31.
