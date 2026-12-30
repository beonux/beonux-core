/-
  SPDX-FileCopyrightText: 2026 Sebastien Rousseau
  SPDX-License-Identifier: MIT OR Apache-2.0

  Says which rules an image meets. The proof in BeonuxGate.lean does not depend on this.
-/
import BeonuxGate.Checks
open BeonuxGate

def main : IO UInt32 := do
  IO.println s!"Image: {Facts.image}"
  for check in checks do
    IO.println s!"{if check.ok then "GREEN" else "RED  "}  {check.name} ({check.total} measured)"
    for name in check.wrong do IO.println s!"         {name}"
  IO.println s!"LOOK   Dark shows the light drawing ({Facts.lightOnly.length}); check these on a dark picture"
  for name in Facts.lightOnly do IO.println s!"         {name}"
  return if green then 0 else 1
