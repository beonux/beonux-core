# Every repository reaches eight

- Status: Accepted
- Date: 2026-12-31
- Plan: D267, D268, D269, D270

## Context

The owner read the report of the night and did not accept it: too many faults were open, and the scores of the repositories were between 4.5 and 7.6. The order was to go on until every category of the Repository Standard stands at 8 or more. Four things could not be decided by an agent.

## Decision

- **Releases.** Everything else reaches 8 first. Each repository rehearses its release up to the last step: files, checksums, list of parts and notes. The release itself waits for the owner's word (D137), so category 4 stays below 8 until then and says so.
- **Workspace.** Every repository has a `.devcontainer` on the official image `ubuntu:26.04`, fixed by its digest.
- **Other Linux systems.** The official images of Debian, Fedora and Arch Linux, each fixed by its digest, are used in tests on GitHub, and nowhere else. They show that our packages install and start there.
- **Security reports.** Whoever reports a fault gets an answer within 14 days, in every repository. No second term is promised.

## Consequences

- A person who has never seen a repository opens it in a container and runs its checks.
- What we say about other systems is tried on each change.
- One promise about answers is the same in all repositories. The earlier 7 and 30 days are gone.
- 0.0.1 comes later than the morning of 31 December.

## Evidence

Section 5 of the plan has the score of each repository, who gave it and when. Nobody scores what they build.
