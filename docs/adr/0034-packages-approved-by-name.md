# Which packages and tools were approved

- Status: Accepted
- Date: 2026-12-30
- Plan: D33, D103, D149, D158, D193, D194, D198, D232, D233

## Context

Each new dependency needs the owner's yes to its name ([0010](0010-few-named-dependencies.md)). This record lists the answers that no other record has.

## Decision

Approved are `petitcarnets` for our tools in the terminal, never in a core; `sof-firmware` and `wireless-regdb` for drivers; `gst-plugin-va` and `gst-plugin-dav1d` for films; `wrangler` 4.173.1 for beonux-typography; `attest-build-provenance` for the release build; and `cargo-deny` for the four repositories that did not have it. `llama.cpp`, `mise` and the kernel for ARM are built from source by us.

## Consequences

- `beonux-t2bce` was approved too and turned out not to be needed.
- `gst-plugins-ugly` is not taken, so .wmv and .wma do not open.
- The help pages of the tldr project (CC BY 4.0) come into the image as texts, named in Attributions.
- The package files that went into a release are kept beside our build, because Arch removes old versions.
- An approval covers the package that it names and nothing else.

## Evidence

`mkosi.conf`, `.github/workflows/release.yml` and `tests/test_package_sources.py`.
