import BeonuxGate.Facts
/-! One Bool for each rule, and the names of what breaks it. -/
namespace BeonuxGate
open Facts
structure Check where
  name : String
  ok : Bool
  total : Nat
  wrong : List String
def places : List (String × Bool) := (screen.map Screen.rules).getD []
def checks : List Check := [
  ⟨"App icons: ours, on the tile, light and dark", measured apps App.icon, apps.length, (apps.filter (!·.icon)).map (·.name)⟩,
  ⟨"App names and descriptions", measured apps App.words, apps.length, (apps.filter (!·.words)).map (·.name)⟩,
  ⟨"Text sizes on the golden scale", measured text (Size.on textScale), text.length, (text.filter (!·.on textScale)).map (·.name)⟩,
  ⟨"Spaces and corners on the golden scale", measured spaces (Size.on spaceScale), spaces.length, (spaces.filter (!·.on spaceScale)).map (·.name)⟩,
  ⟨"Text contrast, 7 to 1", measured pairs Pair.clear, pairs.length, (pairs.filter (!·.clear)).map (·.name)⟩,
  ⟨"Window shape is golden", measured windows Window.golden, windows.length, (windows.filter (!·.golden)).map (·.name)⟩,
  ⟨"Settings pages in the approved order", order == pageOrder, pageOrder.length, if order.isEmpty then pageOrder else ((pageOrder.zip order).filter fun (a, b) => a != b).map (·.1)⟩,
  ⟨"Window placement, measured on screen", measured places (·.2), places.length, if places.isEmpty then ["not measured yet"] else (places.filter (!·.2)).map (·.1)⟩]
def green : Bool := checks.all (·.ok)
end BeonuxGate
