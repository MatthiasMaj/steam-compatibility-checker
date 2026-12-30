<p align="right">
  <a href="README.md">English</a> | <strong>Français</strong>
</p>

# Steam Compatibility Checker

> **Vérifie instantanément si ton PC Linux / SteamOS (fixe ou portable) peut faire tourner un jeu Steam — matériel + ProtonDB — avec comparaison 100 % locale.**

[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20SteamOS-1b2838)](#installation-rapide)
[![Langues](https://img.shields.io/badge/i18n-FR%20%7C%20EN-66c0f4)](#support-bilingue)
[![Privacy](https://img.shields.io/badge/specs%20PC-100%25%20local-2e8b57)](#respect-de-la-vie-priv%C3%A9e)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## Pourquoi ce projet ?

Sur Linux et SteamOS, savoir si un jeu va bien tourner demande de vérifier **deux choses** à la fois :
1. **La puissance matérielle** de la machine (CPU, GPU dédié ou APU intégré, RAM, espace disque libre).
2. **La compatibilité Linux / ProtonDB** (jeu natif Linux ou note communautaire *Platinum / Gold / Silver / Bronze / Borked*).

**Steam Compatibility Checker** regroupe les deux dans un seul outil, pensé *Linux-first* et sans jamais envoyer ta configuration matérielle sur un serveur tiers.

---

## Fonctionnalités

- **Détection matérielle automatique** (PC fixe & portable) :
  - CPU (Intel Core, AMD Ryzen, APU `G` / `PRO G`)
  - GPU dédié ou intégré (y compris noms de code `lspci` comme `Raven Ridge` → `Vega 11`)
  - RAM totale et espace disque libre réel
  - Détection fixe / portable et pondération des puces mobiles
- **Compatibilité ProtonDB & Linux natif** :
  - Détecte les versions Linux natives
  - Affiche le niveau ProtonDB et le nombre de retours communautaires
- **Support bilingue (Français & Anglais)** :
  - Détection automatique selon la langue système / navigateur / Steam (`fr` / `en`)
  - Sélecteur de langue intégré dans le panneau Decky, l'app compagnon et le CLI (`--lang fr|en`)
- **Un seul moteur Python (`py_modules/`), plusieurs interfaces** :
  - **SteamOS / Gaming Mode** → Plugin **Decky Loader** (`src/`, `main.py`, `plugin.json`)
  - **Steam Desktop (`.deb`)** → Adaptateur **Millennium** (`millennium/`) affichant un bandeau directement sur la page magasin du jeu
  - **Tous les Steam (Snap, Flatpak, `.deb`, SteamOS)** → Application compagnon web locale (`desktop_app/`)
  - **Terminal** → Utilitaire CLI rapide (`cli_check.py`)
- **Installeur auto-adaptatif** (`install.sh`) qui détecte automatiquement ton environnement Steam (Snap / Flatpak / `.deb`), Decky Loader et Millennium.

---

## Respect de la vie privée

**Aucune information sur ton PC ne quitte jamais ta machine.**

- La détection matérielle (`/proc/cpuinfo`, `/proc/meminfo`, `lspci`, espace disque, `/etc/os-release`), la table de scores CPU/GPU et la comparaison sont **100 % locales**.
- Seules les fiches publiques des jeux demandés sont téléchargées en lecture seule :
  - `store.steampowered.com/api/appdetails?appids=<id>&l=french|english`
  - `www.protondb.com/api/v1/reports/summaries/<id>.json`
  - `store.steampowered.com/api/storesearch/?term=<titre>` *(uniquement lors d'une recherche par nom)*
- L'application compagnon écoute exclusivement sur `127.0.0.1`.

---

## Installation rapide

```bash
git clone https://github.com/MatthiasMaj/steam-compatibility-checker.git
cd steam-compatibility-checker
chmod +x install.sh
./install.sh
```

---

## Utilisation

### CLI (sans Decky ni Millennium)
```bash
python3 cli_check.py                 # Affiche la config détectée
python3 cli_check.py 1091500         # Vérifie Cyberpunk 2077
python3 cli_check.py --lang fr "Elden Ring"
python3 cli_check.py --lang en "Elden Ring"
```

### Application compagnon locale
```bash
python3 desktop_app/server.py
```
Ouvre `http://127.0.0.1:47832` (recherche par nom, AppID ou URL Steam).

### Plugin Decky Loader (SteamOS / Big Picture)
```bash
npm install && npm run build
```

### Plugin Millennium (Steam Desktop `.deb`)
```bash
cd millennium
./install.sh
```
Redémarre Steam Desktop et active **Steam Compatibility Checker** dans **Steam → Millennium → Plugins**.

---

## Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## Avertissement

Projet communautaire indépendant et open source (licence [MIT](LICENSE)).
**Non affilié à Valve Corporation, Steam ou ProtonDB.**
