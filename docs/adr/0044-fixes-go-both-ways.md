# Fixes go both ways between Dux Shell and Beonux

- Status: Accepted
- Date: 2026-12-29
- Plan: D160

## Context

beonux-shell is a fork of Dux Shell. The owner wants its fixes here, and ours there where they help.

## Decision

Fixes of Dux Shell are brought into beonux-shell. A fix of ours that helps Dux Shell is offered there as a pull request, fully tested and shown.

## Consequences

- The owner writes the sentences of each pull request, as that project asks.
- The author of niri does not want pull requests that are mostly written by an LLM, so none go there.

## Evidence

`packages/beonux-shell/PKGBUILD`, and `upstream.lock` in [beonux-shell](https://github.com/beonux/beonux-shell).
