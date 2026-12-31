# Beonux Design System Specification

**Beonux Ceramic & Beonux Symbols: a disciplined, two-tier visual system for `beonux-makiniri`, `beonux-shell`, `dux-greeter`, `beonux-terminal`, and GTK4/Qt6.**

What buttons, fields, choices, lists and tabs look like and how they work is written once for all apps: [CONTROLS.md](https://github.com/beonux/beonux-common/blob/night/2026-12-31/docs/CONTROLS.md) of beonux-common.

---

## 1. Naming, Licensing & Identity

- **Icon System Name:** **Beonux Symbols** (monoline symbolic icons) and **Beonux Ceramic** (dimensional app icons). Every drawing is our own. Copyright and terms are in the `LICENSE` of beonux-icons.
- **Typography:** [**Beonux Sans**](TYPOGRAPHY.md) for editorial headings (tracking `-0.02em`), **Beonux Sans** for UI chrome (`9.75pt`, 13px, tabular numerals in the bar), and **Beonux Sans Mono** for terminals and editors.
- **Window Chrome:** `beonux-makiniri` asks apps to leave out their own title bars. Windows have no buttons for their shape: their border says how the work in them stands, and a pill offers the actions that fit them (D77 of the plan). System Settings keeps its three buttons until the pill works. Window focus is communicated through a clean `1.5px` translucent focus ring, `13px` corners, and soft elevation shadows.

---

## 2. Concentric Radius Rule

Every nested surface obeys exact geometric concentricity:

```text
R_outer = R_inner + padding
```

| Container | Padding | Inner Radius | Outer Radius |
| :--- | :--- | :--- | :--- |
| Control Center card | `8px` | `13px` (tiles) | `21px` |
| Floating Dock | `8px` | `13px` (39px icons) | `21px` |

### Golden sizes

macOS decides the arrangement and the order. The golden ratio decides every size: each step is the one before it times 1.618, rounded.

| What | Steps |
| :--- | :--- |
| Spaces, corners, bars and panels | 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610 |
| Text | 11, 18, 29, 47, 76 and 13, 21, 34, 55, 89; 11 is for labels only |
| Top bar and dock | 34 high with 5 around it; 55 high |
| Sidebar | 233 wide |
| System Settings window | 1165 by 720 |
| Windows side by side | 38.2% and 61.8% of the width, 13 apart |

`sizes` in `tokens.json` holds the values. The icons inside the shell (16, 20, 24 and 32) are drawn by hand on their own pixel grids and are not on this scale yet.

---

## 3. Two-Tier Icon Architecture

### Tier 1: Beonux Ceramic App Icons (`scalable/apps/`, `24/apps/`, `16/apps/`)
- **Shape:** Smooth 4-cubic-Bézier continuous-curvature squircle (exponent ~5, smooth at 512px and 4K+, 10px baked shadow margin).
- **Default Material (Ceramic):** Distinct 30°-spaced hue per application, `+12%` top vertical gradient, top radial glazed sheen (`13%` white), `1px` top inner specular highlight, translucent glazed glyph fills (`20%` white), and baked SVG elevation drop shadow.
- **Size-Tuned Variants:** Dedicated `16/apps/` (`2.25px` grid stroke) and `24/apps/` (`1.95px` grid stroke) prevent thin-stroke mush in launchers, alt-tab, and notifications.
- **30°-Spaced Ceramic Colour Wheel (for core apps & third-party plating):**
  - Neutral Dark: `#2a303c -> #14171f` (`kitty`)
  - Brushed Silver-Titanium: `#7d8696 -> #525a68` (`beonux-ctl`)
  - Graphite-Teal (188° dark): `#2d6068 -> #183b41` (`beonux-hardware`)
  - Cobalt Blue (216°): `#2e78e6 -> #1852b0` (`yazi`)
  - Glacial Cyan (190°): `#169db2 -> #0c6d7d` (`beonux-updates`)
  - Emerald Jade (153°): `#209c64 -> #126b42` (`beonux-security`)
  - Warm Amber-Gold (41°): `#e0a11b -> #ad730a` (`beonux-power`)
  - Terracotta Coral-Red (9°): `#df533c -> #ab301e` (`beonux-apps`)
  - Rose Magenta (336°): `#c9447a -> #8e2550` (`beonux-dotfiles`)
  - Royal Indigo-Violet (250°): `#6d56e8 -> #4732b5` (`helix`)
- **Places & Folders (`scalable/places/`):** Unified glazed ceramic folder silhouette with embossed translucent glyphs (`folder`, `folder-home`, `folder-code`, `folder-documents`, `folder-downloads`) plus matching `-symbolic.svg` sidebar icons.
- **Optional Mode (Tinted / Mono):** `Beonux-Mono` and `Beonux-Mono-Light` remain available as opt-in themes.
- **One tile for every app:** 108 of 128 units with 10 around it, for our apps and for installed ones. An installed app keeps its own logo, unchanged, on the tile (`scripts/plate-icons.py`).
- **Third-Party Coverage:** `index.theme` inherits from `Papirus,Adwaita,hicolor`.

### Tier 2: Beonux Symbols (`16/symbolic/`, `24/symbolic/`)
- Single-colour `-symbolic.svg` files using `currentColor` for the top bar, Control Center, menus, and file rows.
- **Optical Keylines (24-unit grid):** Circle `20×20`, Square `18×18`, Portrait `16×20`, Landscape `20×16`.
- **Size-Specific Pixel-Snapped Strokes:** `1.25px` at `16px`, `1.5px` at `24px`, scaled proportionally for `48px+`.

---

## 4. Shell, Glass, Colour & Motion

- **Top Bar:** Symbolic icons only (`Wi-Fi`, `Bluetooth`, `Power Mode`, `Volume`) + clock as the sole text. **Quiet when healthy:** security status (`dm-verity` / Secure Boot) stays invisible when verified and surfaces an amber or red shield symbol only on failure.
- **Control Center:** No redundant title heading. Clear binary tiles: **On** = accent fill + white glyph; **Off** = neutral translucent grey. Secondary lines show real user state (`Studio-5G`, `AirPods Pro`, `Balanced`), never raw daemon/hardware strings. Non-toggles (A/B slot info) live in System Status / About.
- **Dock:** Exclusive-zone (never overlaps tiled windows or Control Center) with heavy frosting (blur of 40 pixels, 70% surface tint; the colours behind are not made stronger). Where a compositor does not blur behind layer-shell surfaces, DMS/Quickshell renders a pre-blurred copy of the active wallpaper under panels.
- **Colour Restraint:** Wallpaper-derived theming (`matugen`) is restricted to the **accent colour only**. Neutrals and semantic status colours (green, amber, red) remain fixed, with a value per theme: at least 7:1 on every surface in both (AAA).
- **Motion:** One curve for windows: the speed grows for 0.236 of the time, stays the same for 0.382 and falls for 0.382. One window takes 236 ms and a whole view 382 ms, and a change on the way never makes the speed jump. A window that comes grows from 0.8 of its size to full in 382 ms, at most 0.9 % past it. Reduce Motion leaves all of it out (D300).
- **Accessibility (First-Class Settings):** `reduce_transparency`, `increase_contrast`, and `reduce_motion` are exposed as first-class tokens in `/usr/share/beonux/theme/tokens.json` and wired into `beonux-shell` and `beonux-makiniri`.
- **Settings:** a new setting is no way around a decision about the design. Whoever proposes one says who needs it, and why a better default would not do.

---

## 5. Palette: Dusk and Porcelain

The palette comes from layered sheets lit along their edges, at two times of day. The full token set, contrast figures and component previews live in the Beonux Design System artifact; `mkosi.extra/usr/share/beonux/theme/tokens.json` ships the values the desktop reads.

| Role | Dusk (dark, primary) | Porcelain (light) |
| :--- | :--- | :--- |
| Page / card | `#0D0D18` / `#16172A` | `#F2ECE3` / `#FBF8F3` |
| Glass panel | `rgba(22, 21, 35, 0.70)` | `rgba(250, 246, 240, 0.72)` |
| Rim (outline) | `rgba(168, 172, 230, 0.16)` | `rgba(74, 58, 46, 0.12)` |
| Rim light (top edge) | `rgba(169, 174, 234, 0.45)` | `rgba(255, 251, 244, 0.95)` |
| Text primary / secondary | `#F1F0F8` / `#B6B6CF` | `#2A2320` / `#4A403A` |
| Accent / accent fill | `#ACB2FF` / `#4448C1` | `#393D8F` / `#393D8F` |
| Success / warning / danger | `#5AD08F` / `#F2B451` / `#FF8D80` | `#175933` / `#724300` / `#961F17` |

- **Light along the edge:** every raised surface (glass panels, tiles, headerbars) carries a 1px lit top edge (`rim_light`, CSS `inset 0 1px 0`) over its rim outline. Shadows are tinted: indigo-black in Dusk, warm umber in Porcelain.
- **Contrast on cards (Dusk / Porcelain):** text primary 15.6:1 / 14.6:1, text secondary 8.7:1 / 8.0:1, accent 7.6:1 / 8.1:1, white on the accent fill 7.1:1 / 8.6:1, status colours 7.9:1 or more. The Lean gate (`proofs/BeonuxGate`) refuses any text below 7:1 on the page, cards and raised surfaces; accent text belongs on the page and cards.
- **Our own values:** the first palette used another platform's system colours (`#0a84ff`, `#30d158`, `#ff9f0a`, `#ff453a`) and GitHub's Primer terminal and prompt colours. All are replaced.

## 6. Wallpaper contrast

`scripts/generate-wallpapers.py` renders the Dusk and Porcelain wallpapers. The design system's rule for every wallpaper: blurred at 64px (at 3840 wide) and covered by the glass panel, the worst pixel must still give text primary 7:1. The shipped 4K renders measure 13.2:1 (Dusk) and 11.7:1 (Porcelain) at the worst pixel.
