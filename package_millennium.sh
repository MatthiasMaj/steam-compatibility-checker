#!/usr/bin/env bash
set -euo pipefail

# Génère une archive .zip prête pour une GitHub Release / soumission Millennium Plugin Store.
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VERSION="$(python3 -c "import json; print(json.load(open('$REPO_ROOT/millennium/plugin.json'))['version'])")"
OUT_DIR="$REPO_ROOT/releases"
STAGE_DIR="$(mktemp -d)"
ARCHIVE="$OUT_DIR/steam-compatibility-checker-millennium-v${VERSION}.zip"

trap 'rm -rf "$STAGE_DIR"' EXIT

mkdir -p "$OUT_DIR" "$STAGE_DIR/.millennium/Dist"
cp "$REPO_ROOT/millennium/plugin.json" "$STAGE_DIR/plugin.json"
cp "$REPO_ROOT/millennium/install.sh" "$STAGE_DIR/install.sh"
cp "$REPO_ROOT/millennium/install.ps1" "$STAGE_DIR/install.ps1"
cp "$REPO_ROOT/millennium/README.md" "$STAGE_DIR/README.md"
cp -r "$REPO_ROOT/millennium/backend" "$STAGE_DIR/backend"
cp -r "$REPO_ROOT/millennium/webkit" "$STAGE_DIR/webkit"
cp -r "$REPO_ROOT/py_modules" "$STAGE_DIR/py_modules"
cp "$REPO_ROOT/millennium/webkit/index.js" "$STAGE_DIR/.millennium/Dist/webkit.js"
cp "$REPO_ROOT/LICENSE" "$STAGE_DIR/LICENSE"

# Nettoyage des caches Python
find "$STAGE_DIR" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
find "$STAGE_DIR" -name "*.pyc" -delete 2>/dev/null || true

rm -f "$ARCHIVE"
(
  cd "$STAGE_DIR"
  python3 - "$ARCHIVE" <<'PY'
import sys, zipfile
from pathlib import Path

out = Path(sys.argv[1])
with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for p in sorted(Path(".").rglob("*")):
        if p.is_file():
            zf.write(p, p.as_posix())
print(f"Archive created: {out} ({out.stat().st_size} bytes)")
PY
)
