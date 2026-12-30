-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
-- SPDX-License-Identifier: MIT OR Apache-2.0
-- nvim --clean --headless -l test.lua beonux.lua: what the file does, and which of its lines ran.
local path, ran, failed = arg[1], {}, 0
jit.off()
debug.sethook(function(_, line)
  if debug.getinfo(2, "S").source == "@" .. path then
    ran[line] = true
  end
end, "l")
local function bg()
  local value = vim.api.nvim_get_hl(0, { name = "Normal" }).bg
  return value and ("#%06X"):format(value) or "none"
end
local function expect(name, want)
  local ok = bg() == want
  failed = failed + (ok and 0 or 1)
  print(ok and "ok" or "NO", name, bg())
end
-- How far two colours stand apart, from 1 to 21, as WCAG counts.
local function light(colour)
  local sum = 0
  for i, weight in ipairs({ 0.2126, 0.7152, 0.0722 }) do
    local part = math.floor(colour / 256 ^ (3 - i)) % 256 / 255
    sum = sum + weight * (part <= 0.04045 and part / 12.92 or ((part + 0.055) / 1.055) ^ 2.4)
  end
  return sum + 0.05
end
-- Every text of the editor on the ground of the terminal can be read. A
-- group with one colour for both is a mark and no text.
local function readable(name, ground)
  local normal, weak = vim.api.nvim_get_hl(0, { name = "Normal" }), {}
  for group in pairs(vim.api.nvim_get_hl(0, {})) do
    local look = vim.api.nvim_get_hl(0, { name = group, link = false })
    local fg, back = look.fg or normal.fg, look.bg or ground
    local far = light(fg) / light(back)
    local mark = fg == back or group == "Ignore" or group:match("^RedrawDebug") or group:match("Shadow")
    if (look.fg or look.bg) and not mark and math.max(far, 1 / far) < 7 then
      weak[#weak + 1] = ("%s %06X on %06X"):format(group, fg, back)
    end
  end
  failed = failed + #weak
  print(#weak == 0 and "ok" or "NO", name, "every text can be read", table.concat(weak, ", "))
end
vim.o.background = "dark"
expect("without the file", "#14161B")
dofile(path)
expect("dark", "none")
readable("dark", 0x0D0D18)
vim.o.background = "light"
vim.api.nvim_exec_autocmds("OptionSet", { pattern = "background" })
expect("light", "none")
readable("light", 0xF2ECE3)
vim.cmd.colorscheme("habamax")
expect("a scheme of the person", "#1C1C1C")
vim.cmd.colorscheme("default")
expect("back to the default", "none")
vim.cmd("highlight Normal guibg=#123456")
vim.api.nvim_exec_autocmds("OptionSet", { pattern = "background" })
expect("a colour of the person", "#123456")
debug.sethook()
-- LuaJIT counts the line that names a function at its "end", so both are left out.
local total, missed, number = 0, {}, 0
for line in io.lines(path) do
  number = number + 1
  if line:match("%S") and not line:match("^%s*%-%-") and not line:match("^%s*end%)?$") and not line:match("^local function") then
    total = total + 1
    if not ran[number] then
      missed[#missed + 1] = number .. ": " .. line
    end
  end
end
print(("%d of %d lines ran"):format(total - #missed, total), table.concat(missed, " | "))
os.exit(failed == 0 and #missed == 0 and 0 or 1)
