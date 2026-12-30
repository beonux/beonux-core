# Architecture Decision Records (D1–D12)

These records describe design decisions. Check [release evidence](../RELEASE-CHECKS.md) before treating a decision as a shipped feature.

| ID | Decision | State |
| --- | --- | --- |
| D1 | Hermetic `/usr` image (EROFS + dm-verity); `/` is an encrypted Btrfs partition seeded from `/usr/share/factory` | Planned, verify on image |
| D2 | Two `/usr` slots of 4 GiB each, ESP of 1 GiB | Planned, verify on image |
| D3 | TPM2 unlock bound to PCR 7 plus a signed PCR 11 policy | Planned, verify on image |
| D4 | Slot blessed only after a health check of greeter and shell (`beonux-health.service`) | Planned, verify on image |
| D5 | Kernel `linux-cachyos-bore` (7.x line) with `linux-cachyos-lts` (6.18) as rescue UKI | Open |
| D6 | Three image variants: `v3`, `v4`, `znver4` | Active |
| D7 | Desktop: `niri` `v26.04`, DankMaterialShell (`dux-shell`) with `beonux/beonux-shell` overlay (`v0.0.1`), DMS greeter (`dux-greeter`) built from pinned source | Replaced: the window manager is beonux-makiniri since D70 |
| D8 | NVIDIA only through a signed `beonux-nvidia` sysext | Planned, verify on image |
| D9 | Default terminal: `kitty` | Active |
| D10 | Update hosting: GitHub Releases of this repository. A place of our own on Cloudflare R2 may follow; `updates.beonux.org` does not exist | First release |
| D11 | Versioning per `AGENTS.md` §3: `v0.0.1`, steps of `0.0.1`, rollover `0.0.999` to `0.1.0` | Done |
| D12 | Repository and organisation name (`beonux`) | Open |
