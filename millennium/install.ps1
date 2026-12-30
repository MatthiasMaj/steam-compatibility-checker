# Windows installer for Steam Compatibility Checker (Millennium v3)
$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir
$PluginName = "steam-compatibility-checker"

$MillenniumBase = Join-Path $env:LOCALAPPDATA "Millennium"
if (Test-Path (Join-Path $env:ProgramFiles "Steam\plugins")) {
  $PluginsDir = Join-Path $env:ProgramFiles "Steam\plugins"
} else {
  $PluginsDir = Join-Path $MillenniumBase "plugins"
}
$DestDir = Join-Path $PluginsDir $PluginName

New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
foreach ($sub in @("backend", "webkit", "py_modules", ".millennium")) {
  $target = Join-Path $DestDir $sub
  if (Test-Path $target) { Remove-Item -Recurse -Force $target }
}

Copy-Item (Join-Path $ScriptDir "plugin.json") (Join-Path $DestDir "plugin.json") -Force
Copy-Item (Join-Path $ScriptDir "backend") (Join-Path $DestDir "backend") -Recurse -Force
Copy-Item (Join-Path $ScriptDir "webkit") (Join-Path $DestDir "webkit") -Recurse -Force
Copy-Item (Join-Path $RepoRoot "py_modules") (Join-Path $DestDir "py_modules") -Recurse -Force

$DistDir = Join-Path $DestDir ".millennium\Dist"
New-Item -ItemType Directory -Force -Path $DistDir | Out-Null
Copy-Item (Join-Path $ScriptDir "webkit\index.js") (Join-Path $DistDir "webkit.js") -Force

# Auto-enable plugin in Millennium config.json
$CfgPath = Join-Path $MillenniumBase "config.json"
New-Item -ItemType Directory -Force -Path $MillenniumBase | Out-Null
$Config = @{}
if (Test-Path $CfgPath) {
  try {
    $Config = Get-Content $CfgPath -Raw | ConvertFrom-Json -AsHashtable
  } catch {
    $Config = @{}
  }
}
if (-not $Config.ContainsKey("plugins")) { $Config["plugins"] = @{} }
if (-not $Config["plugins"].ContainsKey("enabledPlugins")) { $Config["plugins"]["enabledPlugins"] = @() }
if ($Config["plugins"]["enabledPlugins"] -notcontains $PluginName) {
  $Config["plugins"]["enabledPlugins"] += $PluginName
}
$Config | ConvertTo-Json -Depth 10 | Set-Content -Path $CfgPath -Encoding UTF8

Write-Host "Installed and enabled $PluginName by default in: $DestDir" -ForegroundColor Green
Write-Host "Restart Steam Desktop to start using Steam Compatibility Checker."
