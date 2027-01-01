# What the owner decided once the words were approved

- Status: Accepted
- Date: 2027-01-01
- Plan: D332, D333, D334, D335, D336, D337, D338, D339

## Context

The words of the release were approved at midday ([record 0074](0074-what-the-owner-decided-on-the-day-of-signing.md)). In the afternoon the owner looked at the pictures of image dev.303, and answered the forms of four sessions.

## Decision

- **No date.** 0.0.1 comes when it is ready. The owner names the day once the last image is green.
- **Two repairs must be in it.** The pill lay over the title of its window, and some symbols in Files had heavier lines than the rest. The first changes [record 0052](0052-a-handle-on-every-window.md): while the pill is open its window stands 51 units lower, right below it, and goes back when the pill closes. It stays in its place while only Super is held, while a hand drags it, and when it fills the screen.
- **The new Calendar too.** It is built as drawn, and 0.0.1 waits for it. 0.0.1 gets its first step: a calm week, a plan for tasks with a reason for each move, and the windows of a task that come back. It moves nothing by itself: it shows a plan. That step has no AI and no account, so "This computer only" stays true. AI, other providers and online calendars come in later versions, off at first, and the privacy text changes with them.
- **Terminal.** A person can drag its sessions into an order and give them names. Six words say how each one stands.
- **Clock says its limits.** Alarms ring only while a person is signed in and the computer is awake. What a timer does after sleep is written only once it was seen.
- **QR codes by our own program.** The desktop draws them with `qrc` in 0.0.1, and two parts from others leave.
- **Smaller ones.** Settings no longer speaks of going back in its list of changes. One recipe for Arch is enough for the shell, and common waits for crates.io: both keep their 7 for packaging.

## Consequences

- The image changes again: Calendar, the shell with `qrc`, and the repairs need a new build and all tests.
- The pictures of Files, of an open pill and of Calendar are made again before any page shows them.
- The condition of 8 in every category (D267) has two exceptions that the owner accepted by name.

## Evidence

The owner's messages and answers by form on 2027-01-01, in the early afternoon, to beonux-core, beonux-a9, beonux-terminal and beonux-qr. `linux/tests/pill_test.py` in beonux-makiniri moves a real window and measures it. In beonux-icons the 21 names of Files are in the list of required ones.
