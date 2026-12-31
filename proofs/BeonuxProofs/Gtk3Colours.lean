/-
  SPDX-FileCopyrightText: 2026 Sebastien Rousseau
  SPDX-License-Identifier: MIT OR Apache-2.0
-/
import BeonuxGate.Rules
namespace BeonuxProofs

/-- Text and ground in Disks and other GTK 3 apps. tests/test_gtk3_theme.py compares them with the sheets. -/
def gtk3Colours : List (String × Nat × Nat) := [
  ("light fg on window", 0x2A2320, 0xF2ECE3),
  ("light fg on side", 0x2A2320, 0xFBF8F3),
  ("light fg on raised", 0x2A2320, 0xFFFFFF),
  ("light quiet on window", 0x4A403A, 0xF2ECE3),
  ("light quiet on side", 0x4A403A, 0xFBF8F3),
  ("light quiet on raised", 0x4A403A, 0xFFFFFF),
  ("light accent on window", 0x393D8F, 0xF2ECE3),
  ("light accent on side", 0x393D8F, 0xFBF8F3),
  ("light fg on top", 0x2A2320, 0xF1EAE0),
  ("light on on accent", 0xFFFFFF, 0x393D8F),
  ("light white on chosen", 0xFFFFFF, 0x1D2160),
  ("light white on button", 0xFFFFFF, 0x393D8F),
  ("light white on red", 0xFFFFFF, 0x961F17),
  ("light redtext on window", 0x961F17, 0xF2ECE3),
  ("dark fg on window", 0xF1F0F8, 0x0D0D18),
  ("dark fg on side", 0xF1F0F8, 0x16172A),
  ("dark fg on raised", 0xF1F0F8, 0x1D1E33),
  ("dark quiet on window", 0xB6B6CF, 0x0D0D18),
  ("dark quiet on side", 0xB6B6CF, 0x16172A),
  ("dark quiet on raised", 0xB6B6CF, 0x1D1E33),
  ("dark accent on window", 0xACB2FF, 0x0D0D18),
  ("dark accent on side", 0xACB2FF, 0x16172A),
  ("dark fg on top", 0xF1F0F8, 0x1E1D33),
  ("dark on on accent", 0x0D0D18, 0xACB2FF),
  ("dark white on chosen", 0xFFFFFF, 0x4448C1),
  ("dark white on button", 0xFFFFFF, 0x4448C1),
  ("dark white on red", 0xFFFFFF, 0x961F17),
  ("dark redtext on window", 0xFF8D80, 0x0D0D18)]

/-- Every text stands out from its ground by 7 to 1 or more, which WCAG calls AAA. -/
theorem gtk3_text_is_clear :
    (gtk3Colours.all fun (_, text, ground) => BeonuxGate.contrast 70 text ground) = true := by decide +kernel

/-- The rule refuses what the test found first: the accent on the ground that menus had in the dark. -/
theorem accent_on_a_menu_is_refused : BeonuxGate.contrast 70 0x9CA2FF 0x1F2036 = false := by decide +kernel

end BeonuxProofs
