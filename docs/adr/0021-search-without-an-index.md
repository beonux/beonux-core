# Search keeps an index in the home folder of the person

- Status: Accepted
- Date: 2026-12-31
- Plan: D25

## Context

Search needs either an index, which holds a copy of parts of the files, or time to look at them. The choices were no index, one of our own with the SQLite that Python brings, and `rusqlite`, a new dependency with code in C. The first recommendation was to look on demand. What was built has an index, because the launcher shows results while a person types.

## Decision

`beonux-search` keeps an index with SQLite's FTS5, which comes with Python, so it adds no dependency.

- It reads no file before the person allows it.
- The index is `~/.local/share/beonux/search.db`. It holds names, places and the beginning of texts, and stays on the computer.
- Keys, password databases, hidden folders and whatever `.aiignore` names are left out.

## Consequences

- There is a second copy of parts of a person's texts, in their own home folder and on the same encrypted disk.
- After the permission is switched off, the next search writes the index anew without any file. Until then the old copy is still there.

## Evidence

`mkosi.extra/usr/bin/beonux-search` and `tests/test_ai_search.py`.
