/- No image has been measured, so the gate is red. scripts/image-ready.sh puts the
   facts of an image here while it runs, and this file back afterwards. -/
import BeonuxGate.Rules

namespace BeonuxGate.Facts
def image : String := "no image"
def apps : List App := []
/-- Apps whose light drawing also serves the dark theme. No rule: a person looks at them on dark. -/
def lightOnly : List String := []
def text : List Size := []
def spaces : List Size := []
def pairs : List Pair := []
def windows : List Window := []
/-- The pages that System Settings shows, in order; empty when it is not in the image. -/
def order : List String := []
/-- Measured on the running image; none until that has been done. -/
def screen : Option Screen := none
end BeonuxGate.Facts
