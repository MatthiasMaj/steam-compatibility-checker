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

local function run_cli(args)
  local cmd = "python3 " .. shell_quote(CLI_PATH) .. " " .. args
  local handle = io.popen(cmd, "r")
  if not handle then
    return '{"error":"Unable to start local Python helper."}'
  end
  local output = handle:read("*a") or ""
  handle:close()
  if output == "" then
    return '{"error":"Empty response from local Python helper."}'
  end
  return output
end

function get_hardware()
  return run_cli("get_hardware")
end

function check_game(appid, lang)
  local safe_id = shell_quote(tostring(appid or ""))
  local safe_lang = shell_quote(tostring(lang or "en"))
  return run_cli("check_game " .. safe_id .. " " .. safe_lang)
end

function search_games(query, lang)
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
