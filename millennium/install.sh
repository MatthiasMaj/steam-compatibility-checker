#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
DEST_DIR="${HOME}/.local/share/millennium/plugins/steam-compatibility-checker"

mkdir -p "$DEST_DIR" "${HOME}/.config/millennium" "${HOME}/.local/share/millennium/logs"
rm -rf "$DEST_DIR/backend" "$DEST_DIR/webkit" "$DEST_DIR/py_modules" "$DEST_DIR/.millennium"

cp "$SCRIPT_DIR/plugin.json" "$DEST_DIR/plugin.json"
cp -r "$SCRIPT_DIR/backend" "$DEST_DIR/backend"
cp -r "$SCRIPT_DIR/webkit" "$DEST_DIR/webkit"
cp -r "$REPO_ROOT/py_modules" "$DEST_DIR/py_modules"
mkdir -p "$DEST_DIR/.millennium/Dist"
cp "$SCRIPT_DIR/webkit/index.js" "$DEST_DIR/.millennium/Dist/webkit.js"

# Variables d'environnement persistantes pour Millennium v3 + SteamRT3 (session GNOME/systemd)
ENV_DIR="${HOME}/.config/environment.d"
mkdir -p "$ENV_DIR"
cat > "${ENV_DIR}/millennium.conf" <<EOF
MILLENNIUM__CONFIG_PATH=${HOME}/.config/millennium
MILLENNIUM__PLUGINS_PATH=${HOME}/.local/share/millennium/plugins
MILLENNIUM__LOGS_PATH=${HOME}/.local/share/millennium/logs
MILLENNIUM__STEAM_PATH=${HOME}/.steam/steam
MILLENNIUM__STEAM_EXE_PATH=${HOME}/.steam/steamrt64/steam
EOF

# Lanceur persistant ~/.local/bin/steam-millennium
BIN_DIR="${HOME}/.local/bin"
mkdir -p "$BIN_DIR"
cat > "${BIN_DIR}/steam-millennium" <<'EOF'
#!/usr/bin/env bash
export MILLENNIUM__CONFIG_PATH="${HOME}/.config/millennium"
export MILLENNIUM__PLUGINS_PATH="${HOME}/.local/share/millennium/plugins"
export MILLENNIUM__LOGS_PATH="${HOME}/.local/share/millennium/logs"
export MILLENNIUM__STEAM_PATH="${HOME}/.steam/steam"
export MILLENNIUM__STEAM_EXE_PATH="${HOME}/.steam/steamrt64/steam"
exec /usr/games/steam "$@"
EOF
chmod +x "${BIN_DIR}/steam-millennium"

# Met à jour le raccourci utilisateur Steam pour passer par steam-millennium
USER_DESKTOP="${HOME}/.local/share/applications/steam.desktop"
if [[ -L "$USER_DESKTOP" ]]; then
  TARGET="$(readlink -f "$USER_DESKTOP")"
  rm "$USER_DESKTOP"
  cp "$TARGET" "$USER_DESKTOP"
elif [[ ! -f "$USER_DESKTOP" && -f /usr/share/applications/steam.desktop ]]; then
  cp /usr/share/applications/steam.desktop "$USER_DESKTOP"
fi
if [[ -f "$USER_DESKTOP" ]]; then
  sed -i "s|^Exec=/usr/games/steam|Exec=${BIN_DIR}/steam-millennium|g" "$USER_DESKTOP"
  command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "${HOME}/.local/share/applications" 2>/dev/null || true
fi

# Vérifie les liens symboliques Millennium dans ~/.steam/ (corrige les installations faites avant le 1er lancement Steam .deb)
if [[ -d /usr/lib/millennium && -d "${HOME}/.steam/steamrt64" ]]; then
  ln -sf /run/host/usr/lib/millennium/libmillennium_bootstrap_x64.so "${HOME}/.steam/steamrt64/libXtst.so.6"
fi
if [[ -d /usr/lib/millennium && -d "${HOME}/.steam/ubuntu12_32" ]]; then
  ln -sf /usr/lib/millennium/libmillennium_bootstrap_x86.so "${HOME}/.steam/ubuntu12_32/libXtst.so.6"
fi
if [[ -d /usr/lib/millennium && -d "${HOME}/.steam/ubuntu12_64" ]]; then
  ln -sf /usr/lib/millennium/libmillennium_bootstrap_hhx64.so "${HOME}/.steam/ubuntu12_64/libXtst.so.6"
  ln -sf /usr/lib/millennium/libmillennium_hhx64.so "${HOME}/.steam/ubuntu12_64/libmillennium_hhx64.so"
fi

# Active automatiquement le plugin par défaut dans ~/.config/millennium/config.json
python3 - <<'PY'
import json
from pathlib import Path

cfg_path = Path.home() / ".config/millennium/config.json"
cfg_path.parent.mkdir(parents=True, exist_ok=True)
data = {}
if cfg_path.exists():
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        data = {}

plugins = data.setdefault("plugins", {})
enabled = plugins.get("enabledPlugins")
if not isinstance(enabled, list):
    enabled = []
if "steam-compatibility-checker" not in enabled:
    enabled.append("steam-compatibility-checker")
plugins["enabledPlugins"] = enabled
cfg_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY

echo "Plugin Millennium installé et activé par défaut dans : $DEST_DIR"
echo "Variables persistantes configurées dans : ${ENV_DIR}/millennium.conf"
echo "Lanceur configuré : ${BIN_DIR}/steam-millennium"
echo "Redémarre Steam Desktop : Steam Compatibility Checker sera déjà actif !"
