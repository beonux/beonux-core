/-
  SPDX-FileCopyrightText: 2026 Sebastien Rousseau
  SPDX-License-Identifier: MIT OR Apache-2.0

  What a finished Beonux image must satisfy before a person is asked to test it.
  macOS decides the arrangement and the order; the golden ratio decides the sizes.
  A fact that was not measured is `none`, and `none` never passes.
-/
import BeonuxGate.Golden
import BeonuxGate.Light

namespace BeonuxGate
open BeonuxIconsProofs.Golden

/-! ## Sizes -/

/-- Spaces, corners, bars and panels. Each is the one above it divided by the golden ratio. -/
def spaceScale : List Nat := [2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610]
/-- Text and picture sizes: two golden ladders, so there is a step between 13 and 21. -/
def textScale : List Nat := [11, 13, 18, 21, 29, 34, 47, 55, 76, 89]

def ladder : List Nat → Bool
  | a :: b :: rest => goldenStep 1 b a && ladder (b :: rest)
  | _ => true

theorem space_scale_is_golden : ladder spaceScale = true := by decide +kernel
theorem text_scale_is_golden :
    ladder [11, 18, 29, 47, 76] = true ∧ ladder [13, 21, 34, 55, 89] = true := by decide +kernel

/-- A size in tenths, so that 10.5 can be stated and refused. -/
structure Size where
  name : String
  tenths : Nat

def Size.on (scale : List Nat) (s : Size) : Bool := scale.any (· * 10 == s.tenths)

structure Window where
  name : String
  width : Nat
  height : Nat

def Window.golden (w : Window) : Bool :=
  goldenStep 1 (max w.width w.height) (min w.width w.height)

/-! ## Colours: WCAG 2 contrast, in whole numbers -/

/-- Every entry is right: the WCAG curve raised to the fifth power, so no root is taken. -/
theorem light_is_wcag : ((List.range 256).all fun v =>
    let t := light[v]!
    if v ≤ 10 then decide (t * 32946 ≤ v * 10^10 ∧ v * 10^10 < (t + 1) * 32946)
    else decide (t^5 * 269025^12 ≤ (1000 * v + 14025)^12 * (10^9)^5 ∧
      (1000 * v + 14025)^12 * (10^9)^5 < (t + 1)^5 * 269025^12)) = true := by decide +kernel

/-- Luminance times 10^13: a bound below (`up = 0`) or above (`up = 1`). -/
def luminance (up rgb : Nat) : Nat :=
  2126 * (light[rgb / 65536 % 256]! + up) + 7152 * (light[rgb / 256 % 256]! + up) +
    722 * (light[rgb % 256]! + up)

def brighter (tenths a b : Nat) : Bool :=
  decide (tenths * (luminance 1 b + 500000000000) ≤ 10 * (luminance 0 a + 500000000000))

/-- The contrast of the two colours is at least `tenths`/10 to 1. -/
def contrast (tenths a b : Nat) : Bool := brighter tenths a b || brighter tenths b a

structure Pair where
  name : String
  front : Nat
  back : Nat
  least : Nat

def Pair.clear (p : Pair) : Bool := contrast p.least p.front p.back

/-! ## Apps -/

structure App where
  name : String
  /-- The icon used comes from the Beonux theme for light, and from the one for dark. -/
  ownLight : Bool
  ownDark : Bool
  /-- That drawing has the one approved tile outline. -/
  tileLight : Bool
  tileDark : Bool
  /-- No other project's name, no command and no lower-case "beonux" in its name or description. -/
  words : Bool

def App.icon (a : App) : Bool := a.ownLight && a.ownDark && a.tileLight && a.tileDark

/-! ## Order and place -/

/-- The approved order of System Settings. -/
def pageOrder : List String := [
  "wifi", "bluetooth", "network", "power",
  "general", "about", "accessibility", "appearance", "bar", "launcher", "dock", "displays", "wallpaper",
  "notifications", "sound", "focus", "screen-time", "lock", "privacy", "users", "passkeys", "tools",
  "keyboard", "mouse", "printers", "ai", "apps", "plugins", "windows"]

structure Box where
  x : Nat
  y : Nat
  w : Nat
  h : Nat

/-- What measure.py found on the running image, in pixels at scale 1. -/
structure Screen where
  size : Nat × Nat
  bar : Box
  window : Box
  dock : Box

def onSpace (n : Nat) : Bool := spaceScale.contains n

/-- As central as whole pixels allow: both sides are equal, or one pixel apart when an odd width makes that the closest. -/
def centred (whole x w : Nat) : Bool :=
  let right := whole - (x + w)
  x + w ≤ whole && (x - right) + (right - x) == (whole + w) % 2

/-- Arrangement as on macOS: bar on top, dock centred below, windows between them. Sizes are golden. -/
def Screen.rules (s : Screen) : List (String × Bool) :=
  let gap := s.window.x
  let under := s.bar.y + s.bar.h
  [("the bar's height", onSpace s.bar.h),
   ("the space around the bar", onSpace s.bar.y && s.bar.x == s.bar.y),
   ("the bar is centred", 2 * s.bar.x + s.bar.w == s.size.1),
   ("the dock's height", onSpace s.dock.h),
   ("the dock is centred", centred s.size.1 s.dock.x s.dock.w),
   ("the dock is at the bottom", s.dock.y + s.dock.h == s.size.2),
   ("the gap around a window", onSpace gap),
   ("the same gap below the bar and above the dock",
     s.window.y == under + gap && s.window.y + s.window.h + gap == s.dock.y),
   ("a window's share of the width",
     goldenStep 1 (s.size.1 - gap) (s.window.w + gap) || goldenStep 2 (s.size.1 - gap) (s.window.w + gap))]

/-- Something had to be measured, and all of it is right. -/
def measured (list : List α) (ok : α → Bool) : Bool := !list.isEmpty && list.all ok

/-- For every size: no other whole-pixel place is nearer to the middle. -/
theorem centred_is_best (whole x w : Nat) : centred whole x w = true ↔
    x + w ≤ whole ∧ ∀ y, y + w ≤ whole →
      (x - (whole - (x + w))) + ((whole - (x + w)) - x) ≤ (y - (whole - (y + w))) + ((whole - (y + w)) - y) := by
  simp only [centred, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq]
  constructor
  · rintro ⟨h, e⟩
    exact ⟨h, fun y hy => by omega⟩
  · rintro ⟨h, best⟩
    refine ⟨h, ?_⟩
    have := best ((whole - w) / 2) (by omega)
    omega

/-! ## The rules refuse what is wrong -/

theorem centred_is_exact : centred 1280 506 268 = true ∧ centred 1280 519 243 = true ∧ centred 1280 518 243 = true ∧
    centred 1280 507 268 = false ∧ centred 1280 520 243 = false ∧ centred 1280 1200 243 = false := by decide +kernel

theorem accepts_good : Size.on textScale ⟨"13", 130⟩ = true ∧ Window.golden ⟨"narrow", 520, 841⟩ = true ∧
    contrast 209 0xFFFFFF 0x000000 = true ∧ contrast 45 0x767676 0xFFFFFF = true := by decide +kernel
theorem refuses_bad : Size.on textScale ⟨"12", 120⟩ = false ∧ Window.golden ⟨"old", 1100, 940⟩ = false ∧
    contrast 211 0xFFFFFF 0x000000 = false ∧ contrast 45 0x777777 0xFFFFFF = false ∧
    measured ([] : List App) App.icon = false := by decide +kernel

end BeonuxGate
