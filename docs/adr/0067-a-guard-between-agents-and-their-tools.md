# A guard between agents and their tools

- Status: Accepted, not built yet
- Date: 2026-12-31
- Plan: D301, D302

## Context

[ADR 0023](0023-agents-ask-every-time.md) covers what an agent sees and clicks. An agent also uses other tools: files, notes, mail, databases. Beonux asks nobody about those. A tool that an agent starts has all the rights of the person.

Tunnelward, a public project of the owner, checks such tools, decides on each call by rules, and writes a signed log. It was built for servers. On 2026-12-31 its simplest mode opened two local ports and let in every program of the computer without a password.

## Decision

Beonux 0.0.1 gets the guard, not the tunnel. The guard stands between an agent and one tool, on the pipe that the agent uses already, and opens no port. It compares the tool with the one that the person allowed, asks through the desktop, gives the tool a clean environment, locks it in, and writes the log.

The guard is a program of its own from Tunnelward, under GPL-3.0-only, with its source beside the release. No code of it is linked into programs under MIT or Apache-2.0.

The connector may follow later, off at first. The gateway, the control plane and the operator stay out of the image. The tools for the screen never go through a tunnel.

`passmcp` 0.0.11 checks `beonux-agent` in the tests of beonux-ai on GitHub, fixed by its checksum. It is not in the image.

## Consequences

- 0.0.1 waits for the guard, its tests and a trial with a real agent.
- An agent that can run commands can go around the guard. The guide for people says so.
- The check of words finds crude attacks only. A politely worded one passed it in our trial, so the question to the person is the protection.
- Tunnelward has had no security review from outside.

## Evidence

The owner by form on 2026-12-31: "Guard first (Recommended)", "In 0.0.1" and "Yes, add it (Recommended)". The trial of Tunnelward 0.0.38 at `de67992` the same day: our nine tools passed its check, a call came back, a page from the web was refused, and a changed line in the log was found.
