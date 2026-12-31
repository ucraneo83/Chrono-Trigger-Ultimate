-- Mesen, driven from Python (tests/emu_mesen.py) over two named pipes: at the end of a frame it waits for commands until one says "run".
-- run N MASK | w OFF LEN + bytes (work ram) | s OFF LEN + bytes (save ram) | W | S (read all of it) | p (picture, PNG) | Y (answers Y) | save | load LEN + bytes | reset | quit
local W, S = emu.memType.snesWorkRam, emu.memType.snesSaveRam
local cmd, out, left, mask, want, hook
local KEYS = { [0] = "b", "y", "select", "start", "up", "down", "left", "right", "a", "x", "l", "r" }

emu.addEventCallback(function()
  local inp = {}
  for i = 0, 11 do inp[KEYS[i]] = (mask or 0) >> i & 1 == 1 end
  emu.setInput(inp, 0)
end, emu.eventType.inputPolled)

local function dump(kind, size)
  local t, F = {}, string.rep("<I4", 1) .. string.rep("I4", 63)
  local v = {}
  for a = 0, size - 1, 256 do
    for i = 0, 63 do v[i + 1] = emu.read32(a + 4 * i, kind, false) end
    t[#t + 1] = string.pack(F, table.unpack(v, 1, 64))
  end
  out:write(table.concat(t))
end

local function put(kind, off, len)
  local d = cmd:read(len)
  for i = 1, len do emu.write(off + i - 1, d:byte(i), kind) end
end

local function blob(d) out:write(string.pack("<I4", #d)); out:write(d) end

-- inside: this is an exec callback, the only place where Mesen lets a script save and load states
local function serve(inside)
  while true do
    out:flush()
    if not want then
      local l = cmd:read("l")
      if not l then emu.stop(0); left = 1 << 40; return end
      want = {}
      for x in l:gmatch("%S+") do want[#want + 1] = x end
    end
    local c, a, b = want[1], tonumber(want[2]), tonumber(want[3])
    if (c == "save" or c == "load") and not inside then return end       -- goes on in the exec callback
    want = nil
    if c == "run" then left, mask = a, b; return
    elseif c == "w" then put(W, a, b)
    elseif c == "s" then put(S, a, b)
    elseif c == "W" then dump(W, 0x20000)
    elseif c == "Y" then out:write("Y")                                    -- here I am, waiting: now the host may hand out the memory
    elseif c == "S" then local n = emu.getMemorySize(S); out:write(string.pack("<I4", n)); dump(S, n)
    elseif c == "p" then blob(emu.takeScreenshot())
    elseif c == "save" then blob(emu.createSavestate())
    elseif c == "load" then out:write(emu.loadSavestate(cmd:read(a)) and "1" or "0")
    elseif c == "reset" then emu.reset(); left = 1; return
    elseif c == "quit" then emu.stop(0); left = 1 << 40; return
    end
  end
end

emu.addEventCallback(function()
  if hook then emu.removeMemoryCallback(hook, emu.callbackType.exec, 0, 0xFFFFFF, emu.cpuType.snes, emu.memType.snesMemory); hook = nil end
  if not cmd then
    cmd = io.open(os.getenv("BRIDGE") .. "/cmd", "rb"); out = io.open(os.getenv("BRIDGE") .. "/out", "wb"); left = 1
  end
  left = left - 1
  if left > 0 then return end
  serve(false)
  if want then
    hook = emu.addMemoryCallback(function() if want then serve(true) end end, emu.callbackType.exec, 0, 0xFFFFFF, emu.cpuType.snes, emu.memType.snesMemory)
  end
end, emu.eventType.endFrame)
