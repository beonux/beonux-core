/-
  SPDX-FileCopyrightText: 2026 Sebastien Rousseau
  SPDX-License-Identifier: MIT OR Apache-2.0
-/
namespace BeonuxProofs.Pin

/-! A window that stays at one side while the others scroll. The formulas are those of
`crates/makiniri-rules/src/pin.rs` in beonux-makiniri, in whole units. This proves the formulas,
not the compiled code: that is for Anneal, in that repository. -/

/-- The window's length: what it would like, but at most 400520 of 2^20 parts, the lesser golden share. -/
def length (wish room : Int) : Int :=
  if wish < room * 400520 / 1048576 then wish else room * 400520 / 1048576

/-- Where the window starts. -/
def start (length edge room gap : Int) (first : Bool) : Int :=
  if first then edge + gap else edge + room - gap - length

/-- Where the space for the others starts. -/
def rest (length edge gap : Int) (first : Bool) : Int :=
  if first then edge + gap + length else edge

/-- The others keep at least the greater golden share, before the gap. -/
theorem others_keep_the_greater_share (wish room : Int) :
    room * 648056 ≤ (room - length wish room) * 1048576 := by
  unfold length; split <;> omega

/-- The window is never longer than it would like to be. -/
theorem no_longer_than_wished (wish room : Int) : length wish room ≤ wish := by
  unfold length; split <;> omega

/-- The window lies in the space with a gap on both sides. -/
theorem window_is_inside (l edge room gap : Int) (first : Bool) (fits : l + 2 * gap ≤ room) :
    edge + gap ≤ start l edge room gap first ∧
      start l edge room gap first + l + gap ≤ edge + room := by
  cases first <;> simp [start] <;> omega

/-- The space for the others lies in the space too. -/
theorem others_are_inside (l edge room gap : Int) (first : Bool) (hl : 0 ≤ l) (hg : 0 ≤ gap) :
    edge ≤ rest l edge gap first ∧
      rest l edge gap first + (room - l - gap) ≤ edge + room := by
  cases first <;> simp [rest] <;> omega

/-- The window and the others never lie over each other. -/
theorem they_are_apart (l edge room gap : Int) (first : Bool) :
    start l edge room gap first + l ≤ rest l edge gap first ∨
      rest l edge gap first + (room - l - gap) ≤ start l edge room gap first := by
  cases first <;> simp [start, rest] <;> omega

end BeonuxProofs.Pin
