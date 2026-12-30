<p align="right">
  <strong>English</strong> | <a href="README.fr.md">Français</a>
</p>

# Steam Compatibility Checker

> **Instantly check whether your Linux / SteamOS PC (desktop or laptop) can run a Steam game — hardware + ProtonDB — with 100% local comparison.**

[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20SteamOS-1b2838)](#quick-install)
[![Languages](https://img.shields.io/badge/i18n-EN%20%7C%20FR-66c0f4)](#bilingual-support)
[![Privacy](https://img.shields.io/badge/PC%20specs-100%25%20local-2e8b57)](#privacy)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## Why this project?

On Linux and SteamOS, knowing whether a game will run smoothly requires checking **two things**:
1. **Your hardware** (CPU, dedicated GPU or integrated APU, RAM, free disk space).
2. **Linux / ProtonDB compatibility** (native Linux support or community rating: *Platinum / Gold / Silver / Bronze / Borked*).

**Steam Compatibility Checker** combines both in a single *Linux-first* tool without ever sending your PC specs to any remote server.

---

## Features

- **Automatic hardware detection** (desktop & laptop):
  - CPU (Intel Core, AMD Ryzen, `G` / `PRO G` APUs)
  - Dedicated GPU or integrated graphics (including `lspci` codenames such as `Raven Ridge` → `Vega 11`)
  - Total RAM and real free disk space
  - Laptop/desktop detection with realistic mobile GPU/CPU weighting
- **ProtonDB & native Linux status**:
  - Detects native Linux releases
  - Displays the ProtonDB tier and community report count
- **Bilingual (English & French)**:
  - Auto-detects system/browser/Steam locale (`fr` / `en`)
  - Includes a language switch in the Decky panel, companion app, and CLI (`--lang fr|en`)
- **One Python core (`py_modules/`), multiple frontends**:
  - **SteamOS / Gaming Mode** → **Decky Loader** plugin (`src/`, `main.py`, `plugin.json`)
  - **Steam Desktop (`.deb`)** → **Millennium** adapter (`millennium/`) showing a banner right on Steam store pages
  - **Any Steam (Snap, Flatpak, `.deb`, SteamOS)** → Local companion web app (`desktop_app/`)
  - **Terminal** → Quick CLI checker (`cli_check.py`)
- **Adaptive installer** (`install.sh`) that automatically detects Steam type (Snap / Flatpak / `.deb`), Decky Loader, and Millennium.

---

## Privacy

**No information about your PC ever leaves your machine.**

- Hardware detection (`/proc/cpuinfo`, `/proc/meminfo`, `lspci`, disk usage, `/etc/os-release`), the CPU/GPU scoring table, and the comparison logic are **100% local**.
- Only public game metadata is fetched read-only:
  - `store.steampowered.com/api/appdetails?appids=<id>&l=english|french`
  - `www.protondb.com/api/v1/reports/summaries/<id>.json`
  - `store.steampowered.com/api/storesearch/?term=<title>` *(only when searching by name)*
- The local companion app binds strictly to `127.0.0.1`.

---

## Quick install

```bash
git clone https://github.com/MatthiasMaj/steam-compatibility-checker.git
cd steam-compatibility-checker
chmod +x install.sh
./install.sh
```

---

## Usage

### CLI (no Decky or Millennium required)
```bash
python3 cli_check.py                 # Show detected hardware
python3 cli_check.py 1091500         # Check Cyberpunk 2077
python3 cli_check.py --lang en "Elden Ring"
python3 cli_check.py --lang fr "Elden Ring"
```

### Local companion app
```bash
python3 desktop_app/server.py
```
Opens `http://127.0.0.1:47832` (supports game title, AppID, or Steam URL).

### Decky Loader plugin (SteamOS / Big Picture)
```bash
npm install && npm run build
```

### Millennium plugin (Steam Desktop `.deb`)
```bash
cd millennium
./install.sh
```
Restart Steam Desktop and enable **Steam Compatibility Checker** under **Steam → Millennium → Plugins**.

---

## Repository structure

```text
steam-compatibility-checker/
├── py_modules/          # Independent Python core (hardware, scores, Steam/ProtonDB, i18n, comparator)
├── src/                 # React / TypeScript UI for Decky Loader
├── main.py              # Decky Loader backend entrypoint
├── plugin.json          # Decky Loader manifest
├── millennium/          # Millennium adapter for Steam Desktop (backend + webkit)
├── desktop_app/         # Local web companion app (Python stdlib + HTML/JS)
├── cli_check.py         # Standalone CLI tester
├── install.sh           # Adaptive installer
├── tests/               # Python unit tests
├── ROADMAP.md           # Bilingual roadmap
├── README.md            # English documentation
└── README.fr.md         # Documentation française
```

---

## Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## Disclaimer

Independent open-source community project ([MIT](LICENSE)).
**Not affiliated with Valve Corporation, Steam, or ProtonDB.**
