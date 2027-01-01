# No app asks the window manager, and a task brings no windows back in 0.0.1

- Status: Accepted
- Date: 2027-01-01
- Plan: D340

## Context

[Record 0075](0075-what-the-owner-decided-after-the-freeze-of-the-words.md) gave 0.0.1 the first step of the new Calendar, with the windows of a task that come back. For that, Calendar has to ask the window manager which windows are open, and to open and place them. Our apps talk to the desktop only through portals and MPRIS (D97 to D104, [record 0024](0024-own-apps-for-pictures-films-music.md)), and there is no portal for this. It was built and seen to work on image `1b63fd0`. beonux-a9 then asked the owner whether Calendar may be the one exception.

## Decision

- **No exception.** The rule stays as it is for every app.
- **The windows of a task leave 0.0.1.** Calendar keeps no windows, opens none and places none. When a task begins, its card says so, and that is all.
- The week, the plan for tasks and the reason for each move stay as record 0075 says.
- The command `PlaceWindows` leaves the window manager, because nothing else uses it.

## Consequences

- Calendar works the same on other distributions.
- No text, picture or pull request of 0.0.1 says that windows come back.
- A later version can offer this only by a way that keeps the rule, or after a new decision. The code of the command is in the history of beonux-makiniri, commit `5b38069`.

## Evidence

The owner's answer by form to beonux-a9 on 2027-01-01, about 16:05: "No exception". The form said what it means: "Windows that come back leave 0.0.1. The card then only tells you that a task begins."
