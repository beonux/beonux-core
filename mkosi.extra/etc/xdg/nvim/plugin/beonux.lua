-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
-- SPDX-License-Identifier: MIT OR Apache-2.0

-- Neovim's default look paints its own grey. Leave that out, so that the
-- terminal's background shows. Any other background is a person's choice
-- and stays.
local dark = vim.api.nvim_get_color_by_name("NvimDarkGrey2")
local light = vim.api.nvim_get_color_by_name("NvimLightGrey2")

local function clear()
  local normal = vim.api.nvim_get_hl(0, { name = "Normal" })
  if normal.bg == dark or normal.bg == light then
    normal.bg = nil
    vim.api.nvim_set_hl(0, "Normal", normal)
  end
end

local group = vim.api.nvim_create_augroup("beonux", {})
vim.api.nvim_create_autocmd({ "ColorScheme", "VimEnter" }, { group = group, callback = clear })
vim.api.nvim_create_autocmd("OptionSet", { group = group, pattern = "background", callback = clear })
clear()
