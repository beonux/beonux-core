# Our Rust has no unsafe code, but for named places

- Status: Accepted
- Date: 2026-12-30
- Plan: D240, D241

## Context

Rust checks who may use a piece of memory, and for how long. Code marked `unsafe` leaves that check. A few calls to Linux, to a graphics card or to a library written in C cannot be made without it.

## Decision

Every crate root begins with `#![forbid(unsafe_code)]` and `#![warn(missing_docs)]`: programs, libraries, tests, benchmarks and fuzz targets.

The owner approved these exceptions by name. Each is a small file, gives its reason at each place, and a check in CI fails when unsafe code stands anywhere else:

- the calls to the kernel in `core/` of beonux-common, for the Mac also `core/src/lock/mac.rs` and its test `core/tests/support/lock_mac.rs`;
- the start of the graphics card in beonux-makiniri;
- the interface for C in beonux-terminal;
- the hand-over of pictures in beonux-video (`app/src/texture.rs`, `decoder/src/picture.rs` and one test);
- `src/page/peer.rs` in beonux-passkey;
- `heif.rs`, `links.rs` and `places.rs` in the reader of beonux-preview.

Every parser has a fuzz target under ClusterFuzzLite. The inputs that were kept run with every test, and the tests are to reach every line and region.

## Consequences

- A new exception needs a new yes of the owner.
- A line that no test can reach is written differently or removed.

## Evidence

Tests named after this rule run in each repository. Where coverage is below 100 %, the plan of that repository names the number.
