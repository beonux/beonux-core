# Updates come from GitHub until there is a server

- Status: Accepted
- Date: 2026-12-28
- Plan: D10, D12

## Context

A server of our own costs money and care, and nothing has been released yet.

## Decision

Images and updates are files of the releases of beonux-core. A place of our own can follow. The address of the project is beonux.com.

## Consequences

- GitHub sees the address of each computer that asks for an update, so a computer asks only when its owner starts it.
- If GitHub is away, so are updates. The installed system goes on working.

## Evidence

`mkosi.extra/usr/lib/sysupdate.d/`.
