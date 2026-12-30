# Search looks at the files when it is asked

- Status: Open
- Date: 2026-12-26
- Plan: D25

## Context

Search needs either an index, which holds a copy of parts of the files, or time to look at them. The choices are no index, one of our own, and `rusqlite`, which is a new dependency with code in C.

## Decision

The recommendation is to look on demand, with `fd` and `ripgrep`, which are in the image. An index of our own is added only if the goal for the time of a search is missed. This is still open.

## Consequences

- Nothing stores a copy of anybody's files.
- A search in a very large folder may take longer than with an index.

## Evidence

`mkosi.extra/usr/bin/beonux-search` and `tests/test_ai_search.py`.
