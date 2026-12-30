-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
-- SPDX-License-Identifier: MIT OR Apache-2.0

-- The shortcuts of the desktop, in the text editor. The window manager hands
-- Super and a letter to a terminal as Control, Shift and that letter. Keys
-- that a person has set stay as they are.
local function map(modes, key, does)
  for mode in modes:gmatch(".") do
    if vim.fn.maparg(key, mode) == "" then
      vim.keymap.set(mode, key, does)
    end
  end
end

-- Control and Z would stop the editor. The desktop starts it without a
-- shell, so nobody could wake it, and what was not saved would be lost.
for _, key in ipairs({ "<C-z>", "<C-S-z>" }) do
  map("n", key, "u")
  map("i", key, "<C-o>u")
  map("x", key, "<Esc>u")
  map("s", key, "<Esc>u")
end

local function write(name)
  local ok, why = pcall(vim.cmd.write, { args = { name }, mods = { silent = true } })
  if not ok then
    vim.notify(why, vim.log.levels.ERROR)
  end
end

map("nix", "<C-S-s>", function()
  if vim.api.nvim_buf_get_name(0) ~= "" then
    return write()
  end
  local french = (vim.env.LC_ALL or vim.env.LANG or ""):find("^fr")
  vim.ui.input({ prompt = french and "Enregistrer sous : " or "Save as: ", completion = "file" }, function(name)
    if (name or "") ~= "" then
      write(vim.fn.fnameescape(name))
    end
  end)
end)

map("nx", "<C-S-a>", "<Esc>ggVG")
map("i", "<C-S-a>", "<Esc>ggVG")
map("n", "<C-S-f>", "/")
map("x", "<C-S-f>", "<Esc>/")
map("i", "<C-S-f>", "<C-o>/")
map("x", "<C-S-c>", '"+y')
map("x", "<C-S-x>", '"+d')

-- The terminal has uses of its own for some of these keys. It leaves them
-- to the editor while this is set; see the README of
-- beonux-terminal.
local function tell(event, text)
  vim.api.nvim_create_autocmd(event, {
    callback = function()
      vim.api.nvim_ui_send("\27]1337;SetUserVar=beonux_editor" .. text .. "\7")
    end,
  })
end
tell("UIEnter", "=MQ==")
tell("VimLeavePre", "")
