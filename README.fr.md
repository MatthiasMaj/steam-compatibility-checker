<p align="right">
  <a href="README.md">English</a> | <strong>Français</strong>
</p>

# Steam Compatibility Checker

> **Vérifie instantanément si ton PC ou Mac (Linux / SteamOS, Windows, macOS) peut faire tourner un jeu Steam — matériel + compatibilité OS/ProtonDB — avec comparaison 100 % locale.**

[![Platforms](https://img.shields.io/badge/platforms-Linux%20%7C%20SteamOS%20%7C%20Windows%20%7C%20macOS-1b2838)](#fonctionnalit%C3%A9s)
[![Langues](https://img.shields.io/badge/i18n-FR%20%7C%20EN-66c0f4)](#support-bilingue)
[![Privacy](https://img.shields.io/badge/specs%20PC-100%25%20local-2e8b57)](#respect-de-la-vie-priv%C3%A9e)
[![Millennium](https://img.shields.io/badge/Millennium-v3%20Lua-5c7e9e)](#installation)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

![Steam Compatibility Checker dans Steam Desktop](assets/screenshot-steam-desktop.jpg)

---

## Code couleur des verdicts

Quand tu ouvres la page magasin d'un jeu dans **Steam Desktop**, un bandeau au style Steam s'affiche **juste sous la vidéo et les captures** — avant les publicités, bannières *Steam Awards* et encarts *Accès anticipé* :

| Couleur | Statut | Signification |
| :--- | :--- | :--- |
| **Vert** | **Recommandée** (`Min: ✓` `Rec: ✓`) | Tout est OK : configuration recommandée atteinte + OS compatible / ProtonDB *Platinum* ou *Gold*. |
| **Orange** | **Minimale / Réglages** (`Min: ✓` `Rec: ✕`) | Trop juste / risque de ramer ou réglages à prévoir : config minimale atteinte, ou ProtonDB *Silver* / *Bronze*, ou non natif macOS. |
| **Rouge** | **Insuffisante / Incompatible** (`Min: ✕`) | Ça ne va pas marcher correctement : matériel sous le minimum requis ou ProtonDB *Borked*. |

Dès que la config minimale est OK, les **deux statuts `Min` et `Rec`** sont affichés dans le bandeau et sur chaque ligne (**CPU, GPU, RAM, stockage libre**). Clique sur **Voir les détails** / **Masquer les détails** pour déplier ou replier la comparaison.

---

## Comment ça fonctionne

```text
Page magasin Steam (store.steampowered.com/app/<id>)
        │
        ▼  Injecté dans le monde isolé CDP Millennium v3 (.millennium/Dist/webkit.js — contourne la CSP Steam)
  Bandeau UI (FR / EN)
        │
        ▼  window.Millennium.callServerMethod(...)
  Backend Lua natif Millennium v3 (millennium/backend/main.lua)
        │
        ▼  Exécuté en local (multi-plateforme : Linux SteamRT3, Windows, macOS)
  Moteur Python (cli_json.py + py_modules/)
        ├── hardware.py    → Détecte CPU, GPU/APU, RAM, disque libre, OS, fixe/portable
        ├── benchmarks.py  → Table locale statique de scores relatifs (NVIDIA, AMD, Intel, Apple M1–M4)
        ├── steam_api.py   → Fiches publiques en lecture seule (API Steam) & résumé ProtonDB
        ├── i18n.py        → Localisation Français / Anglais
        └── comparator.py  → Calcule le verdict local final (Vert / Orange / Rouge)
```

- **Aucun avertissement *obsolète*** : Millennium v3 ayant déprécié les backends Python directs, ce plugin utilise un **backend Lua v3 natif** (`backendType: "lua"`) qui délègue le calcul au moteur Python partagé.
- **Aucun blocage CSP Steam** : le script webkit est installé dans `.millennium/Dist/webkit.js` pour être exécuté dans le monde isolé CDP de Millennium (sans balise `<script>` externe bloquée).
- **Activé par défaut** : les deux installeurs (`install.sh` et `install.ps1`) ajoutent automatiquement `"steam-compatibility-checker"` dans `config.json`.

---

## Fonctionnalités

- **Détection matérielle multi-plateforme** (fixe & portable) :
  - **Linux / SteamOS** : `/proc/cpuinfo`, `/proc/meminfo`, `lspci` (gère les noms de code APU AMD comme `Raven Ridge` → `Vega 11`), espace disque libre, détection batterie.
  - **Windows** : PowerShell `Get-CimInstance` (`Win32_Processor`, `Win32_ComputerSystem` + fallback `ctypes`, `Win32_VideoController` avec priorité GPU dédié, `Win32_Battery`).
  - **macOS** : `sysctl`, `system_profiler SPDisplaysDataType`, `sw_vers`, puces Apple Silicon **M1 / M2 / M3 / M4** (base, Pro, Max, Ultra) et Macs Intel.
- **Parseur intelligent des exigences** (FR & EN) :
  - Gère les jeux classiques (ex. *Fallout: New Vegas* : `Double cœur`, `Disque dur`, `GeForce séries 6`, `ATI séries 1300XT`) et les fiches sans section *Recommandée*.
  - Gère les exigences génériques VRAM / OpenGL des jeux indés (ex. *Project Zomboid* : `4 GB VRAM`, `OpenGL 2.1`).
  - Normalise les Radeon modernes sans préfixe `RX` (`Radeon 5600XT`, `6700XT`) et les CPU Intel sans tiret (`i5 8400`) en évitant les collisions numériques (`i7-2600K`, `2600 MHz`).
- **Compatibilité adaptée à l'OS** :
  - **Linux / SteamOS** : détecte les jeux natifs Linux ou interroge **ProtonDB** (note + nombre de retours).
  - **Windows** : affiche **Natif Windows** (ignore ProtonDB).
  - **macOS** : lit `mac_requirements` et affiche **Natif macOS** ou **Non natif macOS**.
- **Un seul cœur Python, plusieurs interfaces** :
  - **Steam Desktop** → Plugin **Millennium v3** (`millennium/`)
  - **SteamOS / Gaming Mode** → Plugin **Decky Loader** (`src/`, `main.py`, `plugin.json`)
  - **Tous les Steam (Snap, Flatpak, `.deb`, Windows, macOS)** → App compagnon web locale (`desktop_app/`)
  - **Terminal** → Utilitaire CLI (`cli_check.py`)

---

## Support bilingue

Toute la solution et la documentation sont disponibles en **Français** et en **Anglais** :
- Détection automatique de la langue système / navigateur / page Steam (`fr` / `en`).
- Sélecteur **FR / EN** intégré dans l'application compagnon et le panneau Decky Loader.
- Option CLI `--lang fr` ou `--lang en`.
- Documentation : [`README.md`](README.md) (English) | [`README.fr.md`](README.fr.md) (Français).

---

## Respect de la vie privée

**Aucune information sur ton PC ou Mac ne quitte jamais ta machine.**

- La détection matérielle, la table de scores CPU/GPU et la comparaison s'exécutent **100 % en local**.
- Seules les métadonnées publiques du jeu sont téléchargées en lecture seule :
  - `store.steampowered.com/api/appdetails?appids=<id>&l=french|english`
  - `www.protondb.com/api/v1/reports/summaries/<id>.json`
  - `store.steampowered.com/api/storesearch/?term=<titre>` *(uniquement lors d'une recherche par nom)*
- L'application compagnon écoute exclusivement sur `127.0.0.1`.

---

## Installation

### 1. Steam Desktop (Millennium v3) — **activé automatiquement**

**Linux / macOS :**
```bash
git clone https://github.com/MatthiasMaj/steam-compatibility-checker.git
cd steam-compatibility-checker
chmod +x millennium/install.sh
./millennium/install.sh
```
Sous Linux, `millennium/install.sh` s'occupe automatiquement de :
- installer le plugin + `.millennium/Dist/webkit.js`,
- activer `"steam-compatibility-checker"` dans `~/.config/millennium/config.json`,
- créer `~/.config/environment.d/millennium.conf` (variables persistantes),
- configurer `~/.local/bin/steam-millennium` et mettre à jour `~/.local/share/applications/steam.desktop`,
- réparer les liens symboliques Millennium SteamRT3 dans `~/.steam/` si nécessaire.

**Windows (PowerShell) :**
```powershell
git clone https://github.com/MatthiasMaj/steam-compatibility-checker.git
cd steam-compatibility-checker\millennium
.\install.ps1
```
Redémarre Steam Desktop : le plugin est déjà actif !

### 2. SteamOS / Gaming Mode (Decky Loader)
```bash
npm install && npm run build
```

### 3. Application compagnon locale (sans Millennium ni Decky)
```bash
python3 desktop_app/server.py
```
Ouvre `http://127.0.0.1:47832` (recherche par nom, AppID ou URL Steam).

### 4. CLI
```bash
python3 cli_check.py                         # Affiche la config détectée
python3 cli_check.py 1091500                 # Vérifie Cyberpunk 2077
python3 cli_check.py --lang fr "Elden Ring"
python3 cli_check.py --lang en "Elden Ring"
```

---

## Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## Retours & tests (Windows / macOS / SteamOS)

Linux Desktop (**Millennium v3**) est testé en conditions réelles. Le support **Windows**, **macOS** (Intel & Apple Silicon) et **SteamOS / Decky Loader** est implémenté et couvert par les tests unitaires — vos retours de test sont les bienvenus !

- Ouvre une issue avec ton OS, CPU/GPU et l'AppID du jeu : **[GitHub Issues](https://github.com/MatthiasMaj/steam-compatibility-checker/issues)**

---

## Avertissement

Projet communautaire indépendant et open source (licence [MIT](LICENSE)).
**Non affilié à Valve Corporation, Steam ou ProtonDB.**
