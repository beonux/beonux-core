-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
-- SPDX-License-Identifier: MIT OR Apache-2.0
-- Write down which lines of $LUA_FILE ran, into $LUA_LINES, when Neovim ends.
local ran = {}
jit.off()
jit.flush()
debug.sethook(function(_, line)
  if debug.getinfo(2, "S").source == "@" .. vim.env.LUA_FILE then
    ran[line] = true
  end
end, "l")
vim.api.nvim_create_autocmd("VimLeavePre", {
  callback = function()
    vim.api.nvim_create_autocmd("VimLeave", {
      callback = function()
        vim.fn.writefile(vim.tbl_map(tostring, vim.tbl_keys(ran)), vim.env.LUA_LINES)
      end,
    })
  end,
})
