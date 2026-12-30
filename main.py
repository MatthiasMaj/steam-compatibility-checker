"""Point d'entrée backend Decky Loader pour Steam Compatibility Checker."""

from __future__ import annotations

import os
import sys
from typing import Any

PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
if PLUGIN_DIR not in sys.path:
    sys.path.insert(0, PLUGIN_DIR)

from py_modules.comparator import compare_compatibility
from py_modules.hardware import detect_hardware
from py_modules.i18n import normalize_lang, t
from py_modules.steam_api import fetch_protondb_summary, fetch_steam_app, search_steam_games

try:
    import decky  # type: ignore
except ImportError:
    decky = None


class Plugin:
    _hardware_cache: dict[str, Any] | None = None

    async def _main(self) -> None:
        self._hardware_cache = detect_hardware()
        if decky:
            decky.logger.info(
                "Steam Compatibility Checker initialisé — CPU: %s | GPU: %s | RAM: %s Go",
                self._hardware_cache["cpu"]["name"],
                self._hardware_cache["gpu"]["name"],
                self._hardware_cache["ram_gb"],
            )

    async def _unload(self) -> None:
        if decky:
            decky.logger.info("Steam Compatibility Checker déchargé.")

    async def get_hardware(self, force_refresh: bool = False) -> dict[str, Any]:
        """Retourne la configuration matérielle détectée sur la machine."""
        if force_refresh or self._hardware_cache is None:
            self._hardware_cache = detect_hardware()
        return self._hardware_cache

    async def check_game(
        self,
        appid: int,
        force_refresh: bool = False,
        lang: str | None = None,
    ) -> dict[str, Any]:
        """Analyze hardware and ProtonDB compatibility for a given Steam game."""
        norm_lang = normalize_lang(lang)
        try:
            app_id_int = int(appid)
        except (TypeError, ValueError):
            return {"error": t("err_invalid_appid", norm_lang)}

        hw = await self.get_hardware(force_refresh=False)
        app_info = fetch_steam_app(app_id_int, force_refresh=force_refresh, lang=norm_lang)
        if not app_info:
            return {"error": t("err_fetch_steam", norm_lang, appid=app_id_int)}

        protondb = fetch_protondb_summary(app_id_int)
        return compare_compatibility(hw, app_info, protondb, lang=norm_lang)

    async def search_games(self, query: str, lang: str | None = None) -> list[dict[str, Any]]:
        """Search Steam games by title."""
        return search_steam_games(query, lang=lang)
