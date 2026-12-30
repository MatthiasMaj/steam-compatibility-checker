"""Adaptateur backend Millennium (Steam Desktop) réutilisant py_modules."""

from __future__ import annotations

import json
import os
import sys
from typing import Any

# Permet de trouver py_modules à la fois dans le dépôt et une fois installé dans Millennium
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PLUGIN_ROOT = os.path.dirname(BACKEND_DIR)
REPO_ROOT = os.path.dirname(PLUGIN_ROOT)

for candidate in (PLUGIN_ROOT, REPO_ROOT):
    if os.path.isdir(os.path.join(candidate, "py_modules")) and candidate not in sys.path:
        sys.path.insert(0, candidate)

from py_modules.comparator import compare_compatibility
from py_modules.hardware import detect_hardware
from py_modules.i18n import normalize_lang, t
from py_modules.steam_api import fetch_protondb_summary, fetch_steam_app, search_steam_games

try:
    import Millennium  # type: ignore
except ImportError:
    Millennium = None

_hardware_cache: dict[str, Any] | None = None


def _ensure_hardware(force_refresh: bool = False) -> dict[str, Any]:
    global _hardware_cache
    if force_refresh or _hardware_cache is None:
        _hardware_cache = detect_hardware()
    return _hardware_cache


def get_hardware(force_refresh: bool = False) -> str:
    """Retourne la configuration matérielle détectée en JSON."""
    return json.dumps(_ensure_hardware(force_refresh=bool(force_refresh)), ensure_ascii=False)


def check_game(appid: int, force_refresh: bool = False, lang: str | None = None) -> str:
    """Return hardware + ProtonDB compatibility report as JSON."""
    norm_lang = normalize_lang(lang)
    try:
        app_id_int = int(appid)
    except (TypeError, ValueError):
        return json.dumps({"error": t("err_invalid_appid", norm_lang)}, ensure_ascii=False)

    hw = _ensure_hardware(force_refresh=False)
    app_info = fetch_steam_app(app_id_int, force_refresh=bool(force_refresh), lang=norm_lang)
    if not app_info:
        return json.dumps(
            {"error": t("err_fetch_steam", norm_lang, appid=app_id_int)},
            ensure_ascii=False,
        )

    protondb = fetch_protondb_summary(app_id_int)
    report = compare_compatibility(hw, app_info, protondb, lang=norm_lang)
    report["hardware"] = {
        "cpu": hw["cpu"]["name"],
        "gpu": hw["gpu"]["name"],
        "ram_gb": hw["ram_gb"],
        "free_gb": hw["storage"]["free_gb"],
        "form_factor": hw["form_factor"],
    }
    return json.dumps(report, ensure_ascii=False)


def search_games(query: str, lang: str | None = None) -> str:
    """Search Steam games by title and return results as JSON."""
    return json.dumps(search_steam_games(str(query), lang=lang), ensure_ascii=False)


class Plugin:
    def _load(self) -> None:
        _ensure_hardware(force_refresh=True)
        if Millennium is not None:
            Millennium.ready()

    def _unload(self) -> None:
        pass
