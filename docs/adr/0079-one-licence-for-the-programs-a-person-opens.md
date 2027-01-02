# The programs that a person opens have one licence, and say so

- Status: Accepted
- Date: 2027-01-02
- Plan: D351, D352

## Context

Calendar, Calculator and Preview were under the GPL-3.0-or-later. Clock, both players, Terminal and System Settings were under MIT or Apache-2.0. A person could not see which, and we had no reason for the difference. The owner asked for one licence, "unless there are issues".

## Decision

- **GPL-3.0-or-later** for each app, and for Terminal, System Settings, Recovery and Upgrade.
- **MIT or Apache-2.0 stays** for the parts without a window that other programs build in: the libraries of the apps, of Terminal and of System Settings, and beonux-common.
- **The b menu of each app ends with "About" and its name.** The window shows the version and the licence. It comes from beonux-common.

## Consequences

- `beonux-install` is under MIT or Apache-2.0 and builds in the library of System Settings. It may stay so, because that library does.
- The change comes before the release, because the release names the licence.
- Another project may use our libraries in a closed program, and our apps only under the GPL.

## Evidence

The owner's words to the session beonux-a9 in the night to 2 January 2027, and their answer "All four programs" to the session beonux-terminal. No program in beonux-core builds in the library of beonux-upgrade: seen in the `Cargo.toml` files of `cli/`.
