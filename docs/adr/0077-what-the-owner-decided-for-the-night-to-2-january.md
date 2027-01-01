# 0.0.1 waits for dotfiles 0.2.585, and the store fetches its list after the first sign-in

- Status: Accepted
- Date: 2027-01-01
- Plan: D341, D342, D343, D344, D345

## Context

Before the night from 1 to 2 January the owner got a page with eight decisions, each with a recommendation and what a Yes and a No mean. The answers came between 17:19 and 17:22. Two of them went against the recommendation: the one on dotfiles and the one on the store.

## Decision

- **0.0.1 waits for dotfiles 0.2.585.** The advice was to ship 0.2.584. This confirms [record 0059](0059-the-scores-come-before-the-date.md), which named 0.2.585 first.
- **The store fetches its list of apps in the background after the first sign-in.** The advice was to leave it as it is, so that signing in contacts nobody. Before anyone signs in, Beonux still asks for the time only.
- **Calendar's colours and labels go into 0.0.1 only if they are proven by 04:00 on 2 January.** Otherwise they come with 0.0.2. The owner sees the drawing first.
- **Terminal stops changing for 0.0.1** after the repair for a computer that has no more files to open. After that only faults are repaired.
- **The words on Beonux AI follow the proof.** If nobody can show the real model answering without a network, the texts say "The assistant whose model stays on your computer."

## Consequences

- The last image comes after the owner has released dotfiles 0.2.584 and 0.2.585.
- The privacy text in the image and on the website names the store's list. The owner reads the new sentence before it goes in.
- Beonux cannot tell a network with a limit from another one, so the list is fetched on both, and no text promises more.

## Evidence

The owner's answers on the page for the night, 2027-01-01, 17:20 to 17:21: Q3 yes, Q4 yes, Q5 no, Q6 yes, Q7 no.
