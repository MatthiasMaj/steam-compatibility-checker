-- Backend Lua natif pour Millennium v3 (Steam Desktop).
-- Délègue le calcul 100% local au moteur Python (cli_json.py + py_modules/).

local millennium = require("millennium")

local function script_dir()
  local info = debug.getinfo(1, "S")
  local source = info and info.source or ""
  local path = source:gsub("^@", "")
  return path:match("(.*/)") or "./"
end

local BACKEND_DIR = script_dir()
local CLI_PATH = BACKEND_DIR .. "cli_json.py"

local function shell_quote(s)
  return "'" .. tostring(s or ""):gsub("'", "'\\''") .. "'"
end

local function escape_json(s)
  return tostring(s or ""):gsub("\\", "\\\\"):gsub('"', '\\"'):gsub("\n", " "):gsub("\r", " ")
end

local function find_python()
  local candidates = {
    "/usr/bin/python3",
    "/run/host/usr/bin/python3",
    "python3",
  }
  for _, bin in ipairs(candidates) do
    local ok = os.execute(shell_quote(bin) .. " --version >/dev/null 2>&1")
    if ok == true or ok == 0 then
      return bin
    end
  end
  return "python3"
end

local PYTHON_BIN = find_python()

local function run_cli(args)
  local host_env = "env -u LD_PRELOAD"
  if PYTHON_BIN:sub(1, 10) == "/run/host/" then
    host_env = "env -u LD_PRELOAD LD_LIBRARY_PATH=/run/host/lib/x86_64-linux-gnu:/run/host/usr/lib/x86_64-linux-gnu"
  else
    host_env = "env -u LD_PRELOAD -u LD_LIBRARY_PATH"
  end
  local cmd = host_env .. " " .. shell_quote(PYTHON_BIN) .. " " .. shell_quote(CLI_PATH) .. " " .. args .. " 2>&1"
  local handle = io.popen(cmd, "r")
  if not handle then
    return '{"error":"Unable to start local Python helper."}'
  end
  local output = handle:read("*a") or ""
  handle:close()
  output = output:gsub("^%s+", ""):gsub("%s+$", "")
  if output == "" then
    return '{"error":"Empty response from ' .. escape_json(cmd) .. '"}'
  end
  -- Si la sortie n'est pas du JSON valide, la remonter proprement
  if output:sub(1, 1) ~= "{" and output:sub(1, 1) ~= "[" then
    return '{"error":"' .. escape_json(output) .. '"}'
  end
  return output
end

function get_hardware()
  return run_cli("get_hardware")
end

function check_game(appid, lang)
  -- Supporte à la fois les appels (appid, lang) et un objet { appid = ..., lang = ... }
  if type(appid) == "table" then
    lang = appid.lang or lang
    appid = appid.appid or appid[1]
  end
  local safe_id = shell_quote(tostring(appid or ""))
  local safe_lang = shell_quote(tostring(lang or "en"))
  return run_cli("check_game " .. safe_id .. " " .. safe_lang)
end

function search_games(query, lang)
  if type(query) == "table" then
    lang = query.lang or lang
    query = query.query or query[1]
  end
  local safe_q = shell_quote(tostring(query or ""))
  local safe_lang = shell_quote(tostring(lang or "en"))
  return run_cli("search_games " .. safe_q .. " " .. safe_lang)
end

local function on_load()
  millennium.ready()
end

local function on_unload()
end

return {
  on_load = on_load,
  on_unload = on_unload,
}
