#!/usr/bin/env python3
"""Application compagnon locale pour Steam Compatibility Checker (sans dépendance externe).

Fonctionne en parallèle de n'importe quelle version de Steam (Snap, Flatpak, .deb, SteamOS).
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

APP_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(APP_DIR)
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from py_modules.comparator import compare_compatibility
from py_modules.hardware import detect_hardware
from py_modules.steam_api import fetch_protondb_summary, fetch_steam_app, search_steam_games

STATIC_HTML = os.path.join(APP_DIR, "index.html")
HARDWARE_CACHE: dict[str, Any] = {}


def _extract_appid(raw: str) -> int | None:
    s = (raw or "").strip()
    if s.isdigit():
        return int(s)
    m = re.search(r"/app/(\d{2,10})\b", s)
    if m:
        return int(m.group(1))
    return None


def _get_hw(force: bool = False) -> dict[str, Any]:
    global HARDWARE_CACHE
    if force or not HARDWARE_CACHE:
        HARDWARE_CACHE = detect_hardware()
    return HARDWARE_CACHE


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, data: Any, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)

        if parsed.path in ("/", "/index.html"):
            try:
                with open(STATIC_HTML, "rb") as f:
                    body = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except OSError:
                self._send_json({"error": "index.html introuvable."}, 404)
            return

        if parsed.path == "/api/hardware":
            force = params.get("refresh", ["0"])[0] == "1"
            self._send_json(_get_hw(force=force))
            return

        if parsed.path == "/api/search":
            q = params.get("q", [""])[0].strip()
            lang = params.get("lang", [None])[0]
            if not q:
                self._send_json([])
                return
            appid = _extract_appid(q)
            if appid:
                app = fetch_steam_app(appid, lang=lang)
                if app:
                    self._send_json(
                        [{"appid": app["appid"], "name": app["name"], "tiny_image": app.get("header_image")}]
                    )
                    return
            self._send_json(search_steam_games(q, limit=10, lang=lang))
            return

        if parsed.path == "/api/check":
            raw_id = params.get("appid", [""])[0]
            lang = params.get("lang", [None])[0]
            appid = _extract_appid(raw_id)
            if not appid:
                self._send_json({"error": "Invalid Steam AppID or URL."}, 400)
                return
            force = params.get("refresh", ["0"])[0] == "1"
            app = fetch_steam_app(appid, force_refresh=force, lang=lang)
            if not app:
                self._send_json(
                    {"error": f"Unable to fetch Steam store details for AppID {appid}."}, 404
                )
                return
            protondb = fetch_protondb_summary(appid)
            report = compare_compatibility(_get_hw(), app, protondb, lang=lang)
            self._send_json(report)
            return

        self._send_json({"error": "Route inconnue."}, 404)


def main() -> int:
    port = int(os.environ.get("SCC_PORT", "47832"))
    no_browser = "--no-browser" in sys.argv
    _get_hw(force=True)

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}"
    print(f"Steam Compatibility Checker démarré sur {url} (Ctrl+C pour arrêter)")
    if not no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
