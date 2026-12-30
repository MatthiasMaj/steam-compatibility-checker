#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
DEST_DIR="${HOME}/.local/share/millennium/plugins/steam-compatibility-checker"

mkdir -p "$DEST_DIR"
rm -rf "$DEST_DIR/backend" "$DEST_DIR/webkit" "$DEST_DIR/py_modules" "$DEST_DIR/.millennium"

cp "$SCRIPT_DIR/plugin.json" "$DEST_DIR/plugin.json"
cp -r "$SCRIPT_DIR/backend" "$DEST_DIR/backend"
cp -r "$SCRIPT_DIR/webkit" "$DEST_DIR/webkit"
cp -r "$REPO_ROOT/py_modules" "$DEST_DIR/py_modules"
mkdir -p "$DEST_DIR/.millennium/Dist"
cp "$SCRIPT_DIR/webkit/index.js" "$DEST_DIR/.millennium/Dist/webkit.js"

echo "Plugin Millennium installé dans : $DEST_DIR"
echo "Redémarre Steam Desktop puis active 'Steam Compatibility Checker' dans les paramètres Millennium."
