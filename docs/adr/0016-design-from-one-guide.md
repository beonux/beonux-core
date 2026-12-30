# One guide rules every picture and every size

- Status: Accepted
- Date: 2026-12-28
- Plan: D18, D19, D20, D21, D22, D36, D48, D58, D59, D66, D80, D82

## Context

Icons, apps and websites are made in many repositories. The owner decided on one design, one written language and one programming language across it.

## Decision

The Design Guidelines and the Build Workbook rule every visual. macOS decides the arrangement and the order. The golden ratio decides every size. Every app has an icon in one style on the same tile, and an installed app keeps its own logo on it. The Beonux symbol stands bare, black on light and white on dark.

## Consequences

- No image goes to the owner for testing before a gate has checked icons, colours, sizes, placement and order, and somebody has looked at a picture of every screen.
- Text has a contrast of 7 to 1. For that, two colours changed. The ink of the icons reaches 3 to 1 on both colours of its tile, against the guide.
- The guide and the workbook are published on cloudcdn.pro and not kept in a repository.
- The icon themes take the names of the guide in lower case and fall back on Papirus, Adwaita and hicolor. The two icons of the print window were drawn differently from each other.

## Evidence

`docs/DESIGN-SYSTEM.md`, `proofs/BeonuxGate/`, `scripts/image-facts.py` and `mkosi.extra/usr/share/beonux/theme/tokens.json`.
