/- Written by scripts/image-facts.py for the tests. Do not edit. -/
import BeonuxGate.Rules

namespace BeonuxGate.Facts
def image : String := "a made-up image that breaks each rule once"
def apps : List App := [
  ⟨"Set Up Beonux AI", true, true, true, true, true⟩,
  ⟨"Software Update", true, true, true, true, true⟩,
  ⟨"Terminal", true, true, true, true, true⟩,
  ⟨"Files", true, true, true, true, true⟩,
  ⟨"System Settings", true, true, true, true, true⟩,
  ⟨"Notepad", true, true, true, true, false⟩,
  ⟨"System Monitor", true, false, true, false, true⟩,
  ⟨"Color Picker", true, true, true, true, true⟩,
  ⟨"QR Generator", true, true, true, true, true⟩]
/-- Apps whose light drawing also serves the dark theme. No rule: a person looks at them on dark. -/
def lightOnly : List String := [
  ]
def text : List Size := [
  ⟨"text label", 110⟩,
  ⟨"text small", 130⟩,
  ⟨"text body", 105⟩,
  ⟨"text large", 180⟩,
  ⟨"text title", 210⟩,
  ⟨"text heading", 290⟩,
  ⟨"text display", 340⟩,
  ⟨"text hero", 550⟩,
  ⟨"ui_size_pt", 130⟩,
  ⟨"mono_size_pt", 130⟩,
  ⟨"fontSizeXSmall", 110⟩,
  ⟨"fontSizeSmall", 130⟩,
  ⟨"fontSizeMedium", 130⟩,
  ⟨"fontSizeLarge", 180⟩,
  ⟨"fontSizeXLarge", 210⟩,
  ⟨"fontSizeXXLarge", 290⟩,
  ⟨"fontSizeDisplay", 340⟩,
  ⟨"fontSizeDisplayLarge", 550⟩]
def spaces : List Size := [
  ⟨"space xxs", 20⟩,
  ⟨"space xs", 50⟩,
  ⟨"space s", 80⟩,
  ⟨"space m", 120⟩,
  ⟨"space l", 130⟩,
  ⟨"space xl", 210⟩,
  ⟨"window_radius_px", 130⟩,
  ⟨"control_center_padding_px", 80⟩,
  ⟨"control_center_tile_radius_px", 130⟩,
  ⟨"control_center_outer_radius_px", 210⟩,
  ⟨"dock_padding_px", 80⟩,
  ⟨"dock_icon_radius_px", 130⟩,
  ⟨"dock_outer_radius_px", 210⟩,
  ⟨"spacingXXS", 20⟩,
  ⟨"spacingXS", 50⟩,
  ⟨"spacingS", 80⟩,
  ⟨"spacingM", 130⟩,
  ⟨"spacingL", 130⟩,
  ⟨"spacingXL", 210⟩]
def pairs : List Pair := [
  ⟨"dark: primary text on page", 0xF1F0F8, 0x0D0D18, 70⟩,
  ⟨"dark: secondary text on page", 0xB6B6CF, 0x0D0D18, 70⟩,
  ⟨"dark: tertiary text on page", 0xB6B6CF, 0x0D0D18, 70⟩,
  ⟨"dark: success text on page", 0x5AD08F, 0x0D0D18, 70⟩,
  ⟨"dark: warning text on page", 0xF2B451, 0x0D0D18, 70⟩,
  ⟨"dark: danger text on page", 0xFF8D80, 0x0D0D18, 70⟩,
  ⟨"dark: primary text on card", 0xF1F0F8, 0x16172A, 70⟩,
  ⟨"dark: secondary text on card", 0xB6B6CF, 0x16172A, 70⟩,
  ⟨"dark: tertiary text on card", 0xB6B6CF, 0x16172A, 70⟩,
  ⟨"dark: success text on card", 0x5AD08F, 0x16172A, 70⟩,
  ⟨"dark: warning text on card", 0xF2B451, 0x16172A, 70⟩,
  ⟨"dark: danger text on card", 0xFF8D80, 0x16172A, 70⟩,
  ⟨"dark: primary text on raised", 0xF1F0F8, 0x1D1E33, 70⟩,
  ⟨"dark: secondary text on raised", 0xB6B6CF, 0x1D1E33, 70⟩,
  ⟨"dark: tertiary text on raised", 0xB6B6CF, 0x1D1E33, 70⟩,
  ⟨"dark: success text on raised", 0x5AD08F, 0x1D1E33, 70⟩,
  ⟨"dark: warning text on raised", 0xF2B451, 0x1D1E33, 70⟩,
  ⟨"dark: danger text on raised", 0xFF8D80, 0x1D1E33, 70⟩,
  ⟨"dark: accent text on page", 0xACB2FF, 0x0D0D18, 70⟩,
  ⟨"dark: accent text on card", 0xACB2FF, 0x16172A, 70⟩,
  ⟨"dark: white on the accent fill", 0xFFFFFF, 0x5357C6, 70⟩,
  ⟨"light: primary text on page", 0x2A2320, 0xF2ECE3, 70⟩,
  ⟨"light: secondary text on page", 0x4A403A, 0xF2ECE3, 70⟩,
  ⟨"light: tertiary text on page", 0x4A403A, 0xF2ECE3, 70⟩,
  ⟨"light: success text on page", 0x175933, 0xF2ECE3, 70⟩,
  ⟨"light: warning text on page", 0x724300, 0xF2ECE3, 70⟩,
  ⟨"light: danger text on page", 0x961F17, 0xF2ECE3, 70⟩,
  ⟨"light: primary text on card", 0x2A2320, 0xFBF8F3, 70⟩,
  ⟨"light: secondary text on card", 0x4A403A, 0xFBF8F3, 70⟩,
  ⟨"light: tertiary text on card", 0x4A403A, 0xFBF8F3, 70⟩,
  ⟨"light: success text on card", 0x175933, 0xFBF8F3, 70⟩,
  ⟨"light: warning text on card", 0x724300, 0xFBF8F3, 70⟩,
  ⟨"light: danger text on card", 0x961F17, 0xFBF8F3, 70⟩,
  ⟨"light: primary text on raised", 0x2A2320, 0xFFFFFF, 70⟩,
  ⟨"light: secondary text on raised", 0x4A403A, 0xFFFFFF, 70⟩,
  ⟨"light: tertiary text on raised", 0x4A403A, 0xFFFFFF, 70⟩,
  ⟨"light: success text on raised", 0x175933, 0xFFFFFF, 70⟩,
  ⟨"light: warning text on raised", 0x724300, 0xFFFFFF, 70⟩,
  ⟨"light: danger text on raised", 0x961F17, 0xFFFFFF, 70⟩,
  ⟨"light: accent text on page", 0x393D8F, 0xF2ECE3, 70⟩,
  ⟨"light: accent text on card", 0x393D8F, 0xFBF8F3, 70⟩,
  ⟨"light: white on the accent fill", 0xFFFFFF, 0x393D8F, 70⟩]
def windows : List Window := [⟨"System Settings", 1100, 940⟩]
/-- The pages that System Settings shows, in order; empty when it is not in the image. -/
def order : List String := [
  "bluetooth", "wifi", "network", "power",
  "general", "about", "accessibility", "appearance", "bar", "launcher", "dock", "displays", "wallpaper",
  "notifications", "sound", "focus", "screen-time", "lock", "privacy", "users", "passkeys", "tools",
  "keyboard", "mouse", "printers", "ai", "apps", "plugins", "windows"]
/-- Measured on the running image; none until that has been done. -/
def screen : Option Screen :=
  some ⟨(1280, 800), ⟨5, 5, 1270, 34⟩, ⟨12, 50, 622, 678⟩, ⟨506, 745, 268, 55⟩⟩
end BeonuxGate.Facts
