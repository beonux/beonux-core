# Decision records

One page for each decision that somebody may question later: why it was made, what it costs and where the proof is. Every decision, also the small ones, stands in the [implementation plan](../IMPLEMENTATION-PLAN.md#2-decisions) with its number and date.

| Decision | Status | Date |
| --- | --- | --- |
| [The system is read-only and comes in two copies](0001-read-only-system.md) | Accepted | 2026-12-18 |
| [A new version must prove itself before it stays](0002-health-before-approval.md) | Accepted | 2026-12-18 |
| [The disk opens with a passphrase; the TPM comes later](0003-disk-opens-with-a-passphrase.md) | Accepted | 2026-12-26 |
| [Separate images for older and newer PC processors](0004-three-processor-variants.md) | Accepted | 2026-12-18 |
| [Beonux has a window manager of its own](0005-own-window-manager.md) | Accepted | 2026-12-27 |
| [NVIDIA drivers come as a signed extension](0006-nvidia-as-an-extension.md) | Accepted, not built yet | 2026-12-29 |
| [Updates come from GitHub until there is a server](0007-updates-from-github.md) | Accepted | 2026-12-28 |
| [An update needs two signatures](0008-two-signatures-on-updates.md) | Accepted | 2026-12-30 |
| [Decisions that can destroy something are proved](0009-proved-decisions.md) | Accepted | 2026-12-26 |
| [Each new dependency is approved by name](0010-few-named-dependencies.md) | Accepted | 2026-12-29 |
| [Macs with M1 and M2 get an image of their own](0011-macs-with-apple-chips.md) | Accepted, not built yet | 2026-12-30 |

To change a decision, write a new record that names the old one. Do not rewrite an accepted record, except to correct a fact.
