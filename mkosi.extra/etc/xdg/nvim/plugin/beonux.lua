-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
-- SPDX-License-Identifier: MIT OR Apache-2.0

-- Neovim's default look paints its own grey. Leave that out, so that the
-- terminal's background shows. Any other background is a person's choice
-- and stays.
local dark = vim.api.nvim_get_color_by_name("NvimDarkGrey2")
local light = vim.api.nvim_get_color_by_name("NvimLightGrey2")

-- The colours of the default look that cannot be read well, and what they
-- become: at least 7 to 1 on the ground of the terminal. First as text, then
-- as a ground under it.
local text = { dark = { [0x4F5258] = 0x999DA4 } }
text.light = { [0x007373] = 0x005757, [0x4F5258] = 0x4C4E54, [0x6B5300] = 0x614B00, [0x9B9EA4] = 0x4C4E54 }
local ground = { dark = { [0x4F5258] = 0x43464B, [0x007373] = 0x005757, [0x6B5300] = 0x564200 } }
ground.light = { [0x9B9EA4] = 0xA1A4AA, [0x6B5300] = 0x614B00 }

local function readable()
  local as_text, below = text[vim.o.background], ground[vim.o.background]
  for name, look in pairs(vim.api.nvim_get_hl(0, {})) do
    local fg, bg = as_text[look.fg], below[look.bg]
    if fg or bg then
      look.fg, look.bg = fg or look.fg, bg or look.bg
      vim.api.nvim_set_hl(0, name, look)
    end
  end
end

local function clear()
  local normal = vim.api.nvim_get_hl(0, { name = "Normal" })
  if normal.bg == dark or normal.bg == light then
    normal.bg = nil
    vim.api.nvim_set_hl(0, "Normal", normal)
  end
  if (vim.g.colors_name or "default") == "default" then
    readable()
  end
end

local group = vim.api.nvim_create_augroup("beonux", {})
vim.api.nvim_create_autocmd({ "ColorScheme", "VimEnter" }, { group = group, callback = clear })
vim.api.nvim_create_autocmd("OptionSet", { group = group, pattern = "background", callback = clear })
clear()
