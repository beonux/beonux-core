/-
  SPDX-FileCopyrightText: 2026 Sebastien Rousseau
  SPDX-License-Identifier: MIT OR Apache-2.0
-/
import BeonuxGate.Checks

/-- The image may be given to a person to test. -/
theorem image_is_ready : BeonuxGate.green = true := by decide +kernel
#print axioms image_is_ready
