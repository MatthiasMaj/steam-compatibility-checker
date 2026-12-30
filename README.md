<p align="right">
  <strong>English</strong> | <a href="README.fr.md">Français</a>
</p>

# Steam Compatibility Checker

> **Instantly check whether your PC or Mac (Linux / SteamOS, Windows, macOS) can run any Steam game — hardware + OS/ProtonDB compatibility — with 100% local comparison.**

[![Platforms](https://img.shields.io/badge/platforms-Linux%20%7C%20SteamOS%20%7C%20Windows%20%7C%20macOS-1b2838)](#features)
[![Languages](https://img.shields.io/badge/i18n-EN%20%7C%20FR-66c0f4)](#bilingual-support)
[![Privacy](https://img.shields.io/badge/PC%20specs-100%25%20local-2e8b57)](#privacy)
[![Millennium](https://img.shields.io/badge/Millennium-v3%20Lua-5c7e9e)](#installation)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

![Steam Compatibility Checker inside Steam Desktop](assets/screenshot-steam-desktop.jpg)

---

## Color-coded verdicts

When you open a game's store page inside **Steam Desktop**, a Steam-styled banner appears **right below the video/screenshots carousel** — before promos, Steam Awards, and Early Access boxes:

| Color | Status | Meaning |
| :--- | :--- | :--- |
| **Green** | **Recommended** (`Min: ✓` `Rec: ✓`) | Everything is OK: recommended specs met + compatible OS / ProtonDB *Platinum* or *Gold*. |
| **Orange** | **Minimum / Tweaks** (`Min: ✓` `Rec: ✕`) | Tight / may lag or need settings tweaks: minimum specs met, or ProtonDB *Silver* / *Bronze*, or non-native macOS. |
| **Red** | **Insufficient / Incompatible** (`Min: ✕`) | Likely won't run properly: below minimum hardware requirements or ProtonDB *Borked*. |

Whenever minimum specs are met, **both `Min` and `Rec` statuses** are shown in the banner header and on every component row (**CPU, GPU, RAM, free storage**). Click **Show details** / **Hide details** to toggle the breakdown.

---

## How it works

```text
Steam Store Page (store.steampowered.com/app/<id>)
        │
        ▼  Injected in Millennium v3 isolated CDP world (.millennium/Dist/webkit.js — bypasses Steam CSP)
  Banner UI (EN / FR)
        │
        ▼  window.Millennium.callServerMethod(...)
  Native Millennium v3 Lua backend (millennium/backend/main.lua)
        │
        ▼  Runs locally (cross-platform: Linux SteamRT3, Windows, macOS)
  Python engine (cli_json.py + py_modules/)
        ├── hardware.py    → Detects local CPU, GPU/APU, RAM, free disk, OS, desktop/laptop
        ├── benchmarks.py  → Local static relative performance table (NVIDIA, AMD, Intel, Apple M1–M4)
        ├── steam_api.py   → Read-only public game requirements (Steam API) & ProtonDB summary
        ├── i18n.py        → French / English localization
        └── comparator.py  → Produces final local verdict (Green / Orange / Red)
```

- **No Python backend legacy warning**: Millennium v3 deprecated direct Python backends. This plugin uses a native **Lua v3 backend** (`backendType: "lua"`) that delegates computation to the shared Python engine so all frontends share a single codebase.
- **No Steam CSP issues**: the webkit overlay is installed at `.millennium/Dist/webkit.js` so Millennium executes it inside an isolated CDP world instead of a blocked external `<script>` tag.
- **Enabled by default**: both installers (`install.sh` and `install.ps1`) automatically register `"steam-compatibility-checker"` in Millennium's `config.json`.

---

## Features

- **Cross-platform hardware detection** (desktop & laptop):
  - **Linux / SteamOS**: `/proc/cpuinfo`, `/proc/meminfo`, `lspci` (handles AMD APU codenames like `Raven Ridge` → `Vega 11`), free disk space, laptop battery check.
  - **Windows**: PowerShell `Get-CimInstance` (`Win32_Processor`, `Win32_ComputerSystem` + `ctypes` fallback, `Win32_VideoController` with dedicated GPU priority, `Win32_Battery`).
  - **macOS**: `sysctl`, `system_profiler SPDisplaysDataType`, `sw_vers`, Apple Silicon **M1 / M2 / M3 / M4** (base, Pro, Max, Ultra) & Intel Macs.
- **Smart requirement parser** (FR & EN):
  - Handles classic games (e.g., *Fallout: New Vegas*: `Double cœur`, `Disque dur`, `GeForce séries 6`, `ATI séries 1300XT`) and missing `Recommended` sections.
  - Handles generic VRAM / OpenGL indie specs (e.g., *Project Zomboid*: `4 GB VRAM`, `OpenGL 2.1`).
  - Normalizes modern Radeon GPUs without `RX` prefix (`Radeon 5600XT`, `6700XT`) and hyphenless Intel CPUs (`i5 8400`) while preventing bare numeric collisions (`i7-2600K`, `2600 MHz`).
- **OS-aware compatibility**:
  - **Linux / SteamOS**: detects native Linux builds or queries **ProtonDB** rating + report count.
  - **Windows**: marks games as **Native Windows** (ignores ProtonDB).
  - **macOS**: reads `mac_requirements` and displays **Native macOS** or **Not native macOS**.
- **One Python core, multiple frontends**:
  - **Steam Desktop** → **Millennium v3** plugin (`millennium/`)
  - **SteamOS / Gaming Mode** → **Decky Loader** plugin (`src/`, `main.py`, `plugin.json`)
  - **Any Steam (Snap, Flatpak, `.deb`, Windows, macOS)** → Local companion web app (`desktop_app/`)
  - **Terminal** → Standalone CLI (`cli_check.py`)

---

## Bilingual support

The entire solution and documentation are available in **English** and **French**:
- Auto-detects system / browser / Steam page language (`en` / `fr`).
- Includes a **FR / EN** switch in the companion web app and Decky Loader panel.
- CLI accepts `--lang en` or `--lang fr`.
- Documentation: [`README.md`](README.md) (English) | [`README.fr.md`](README.fr.md) (Français).

---

## Privacy

**No information about your PC or Mac ever leaves your machine.**

- Hardware detection, the CPU/GPU scoring table, and the comparison logic run **100% locally**.
- Only public game metadata is fetched read-only:
  - `store.steampowered.com/api/appdetails?appids=<id>&l=english|french`
  - `www.protondb.com/api/v1/reports/summaries/<id>.json`
  - `store.steampowered.com/api/storesearch/?term=<title>` *(only when searching by name)*
- The companion web app listens exclusively on `127.0.0.1`.

---

## Installation

### 1. Steam Desktop (Millennium v3) — **enabled automatically**

**Linux / macOS:**
```bash
git clone https://github.com/MatthiasMaj/steam-compatibility-checker.git
cd steam-compatibility-checker
chmod +x millennium/install.sh
./millennium/install.sh
```
On Linux, `millennium/install.sh` automatically:
- installs the plugin + `.millennium/Dist/webkit.js`,
- enables `"steam-compatibility-checker"` in `~/.config/millennium/config.json`,
- configures persistent `MILLENNIUM__*` variables in `~/.config/environment.d/millennium.conf`,
- sets up `~/.local/bin/steam-millennium` and updates `~/.local/share/applications/steam.desktop`,
- repairs SteamRT3 Millennium symlinks inside `~/.steam/` if needed.

**Windows (PowerShell):**
```powershell
git clone https://github.com/MatthiasMaj/steam-compatibility-checker.git
cd steam-compatibility-checker\millennium
.\install.ps1
```
Restart Steam Desktop — the plugin is already active!

### 2. SteamOS / Gaming Mode (Decky Loader)
```bash
npm install && npm run build
```

### 3. Local companion app (no Millennium/Decky required)
```bash
python3 desktop_app/server.py
```
Opens `http://127.0.0.1:47832` (search by game name, AppID, or Steam URL).

### 4. CLI
```bash
python3 cli_check.py                         # Show detected hardware
python3 cli_check.py 1091500                 # Check Cyberpunk 2077
python3 cli_check.py --lang en "Elden Ring"
python3 cli_check.py --lang fr "Elden Ring"
```

---

## Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## Feedback & Testing (Windows / macOS / SteamOS)

Linux Desktop (**Millennium v3**) is tested live. **Windows**, **macOS** (Intel & Apple Silicon), and **SteamOS / Decky Loader** support is implemented and covered by unit tests, and community testing feedback is very welcome!

- Open an issue with your OS, CPU/GPU, and game AppID: **[GitHub Issues](https://github.com/MatthiasMaj/steam-compatibility-checker/issues)**

---

## Disclaimer

Independent open-source community project ([MIT](LICENSE)).
**Not affiliated with Valve Corporation, Steam, or ProtonDB.**
