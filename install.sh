#!/usr/bin/env bash
set -euo pipefail

# Installeur intelligent : détecte automatiquement l'environnement (Steam .deb / Snap / Flatpak,
# Decky Loader, Millennium) et installe uniquement les intégrations adaptées + l'app compagnon.

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DESKTOP_FILE="${HOME}/.local/share/applications/steam-compatibility-checker.desktop"

echo "=== Steam Compatibility Checker — Détection de l'environnement ==="

# 1. Détection de Steam
STEAM_TYPE="inconnu"
if command -v steam >/dev/null 2>&1; then
  STEAM_BIN="$(command -v steam)"
  if [[ "$STEAM_BIN" == *"/snap/"* ]]; then
    STEAM_TYPE="snap"
  else
    STEAM_TYPE="native"
  fi
fi
if command -v flatpak >/dev/null 2>&1 && flatpak list 2>/dev/null | grep -qi "com.valvesoftware.Steam"; then
  if [[ "$STEAM_TYPE" == "inconnu" ]]; then
    STEAM_TYPE="flatpak"
  else
    STEAM_TYPE="${STEAM_TYPE}+flatpak"
  fi
fi
echo "• Steam détecté : $STEAM_TYPE"

INSTALLED=()

# 2. Intégration Decky Loader (SteamOS / Gaming Mode)
DECKY_DIR="${HOME}/homebrew/plugins"
if [[ -d "$DECKY_DIR" ]]; then
  DEST_DECKY="${DECKY_DIR}/steam-compatibility-checker"
  mkdir -p "$DEST_DECKY"
  rm -rf "$DEST_DECKY/py_modules" "$DEST_DECKY/dist"
  cp "$REPO_ROOT/plugin.json" "$DEST_DECKY/"
  cp "$REPO_ROOT/main.py" "$DEST_DECKY/"
  cp -r "$REPO_ROOT/py_modules" "$DEST_DECKY/"
  if [[ -d "$REPO_ROOT/dist" ]]; then
    cp -r "$REPO_ROOT/dist" "$DEST_DECKY/"
  else
    echo "  [!] Bundle dist/ absent : lance 'npm install && npm run build' pour le plugin Decky."
  fi
  INSTALLED+=("Decky Loader ($DEST_DECKY)")
  echo "• Decky Loader détecté -> plugin installé."
else
  echo "• Decky Loader : non détecté (ignoré)."
fi

# 3. Intégration Millennium (Steam Desktop natif uniquement)
MILLENNIUM_BIN_FOUND=0
if command -v millennium >/dev/null 2>&1 || [[ -d "/usr/lib/millennium" ]] || [[ -d "/opt/millennium" ]]; then
  MILLENNIUM_BIN_FOUND=1
fi

if [[ "$MILLENNIUM_BIN_FOUND" -eq 1 && "$STEAM_TYPE" != "snap" ]]; then
  "$REPO_ROOT/millennium/install.sh"
  INSTALLED+=("Millennium (${HOME}/.local/share/millennium/plugins/steam-compatibility-checker)")
elif [[ "$STEAM_TYPE" == "snap" ]]; then
  echo "• Millennium : ignoré (Steam est installé en Snap, incompatible avec Millennium)."
else
  echo "• Millennium : non installé (ignoré)."
fi

# 4. Application compagnon locale (fonctionne avec TOUS les Steam : Snap, Flatpak, .deb, SteamOS)
mkdir -p "${HOME}/.local/share/applications"
chmod +x "$REPO_ROOT/desktop_app/server.py"
cat > "$APP_DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Steam Compatibility Checker
Comment=Vérifie la compatibilité matérielle et ProtonDB de vos jeux Steam
Exec=/usr/bin/env python3 ${REPO_ROOT}/desktop_app/server.py
Icon=utilities-system-monitor
Terminal=false
Categories=Game;Utility;
EOF
INSTALLED+=("App compagnon locale (menu Applications → Steam Compatibility Checker)")
echo "• App compagnon installée -> lanceable depuis le menu Applications ou via:"
echo "  python3 $REPO_ROOT/desktop_app/server.py"

echo ""
echo "=== Résumé ==="
for item in "${INSTALLED[@]}"; do
  echo "  ✓ $item"
done
