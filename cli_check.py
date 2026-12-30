#!/usr/bin/env python3
"""Standalone CLI tester for hardware detection and Steam/ProtonDB compatibility.

Examples / Exemples:
    python3 cli_check.py                  # Hardware only / Config détectée
    python3 cli_check.py 1091500          # Check Cyberpunk 2077
    python3 cli_check.py "Elden Ring"     # Search and check
    python3 cli_check.py --lang en 1091500
    python3 cli_check.py --lang fr 1091500
"""

from __future__ import annotations

import sys

from py_modules.comparator import compare_compatibility
from py_modules.hardware import detect_hardware
from py_modules.i18n import normalize_lang
from py_modules.steam_api import fetch_protondb_summary, fetch_steam_app, search_steam_games


def _parse_args(argv: list[str]) -> tuple[str, list[str]]:
    lang = normalize_lang()
    rest: list[str] = []
    i = 0
    while i < len(argv):
        if argv[i] == "--lang" and i + 1 < len(argv):
            lang = normalize_lang(argv[i + 1])
            i += 2
        elif argv[i].startswith("--lang="):
            lang = normalize_lang(argv[i].split("=", 1)[1])
            i += 1
        else:
            rest.append(argv[i])
            i += 1
    return lang, rest


def print_hardware(hw: dict, lang: str) -> None:
    if lang == "fr":
        kind = "PC portable" if hw["form_factor"] == "laptop" else "PC de bureau"
        print(f"=== Configuration détectée ({kind}) ===")
        print(f"OS       : {hw['os']['name']} (kernel {hw['os']['kernel']})")
        print(f"CPU      : {hw['cpu']['name']} ({hw['cpu']['threads']} threads)")
        print(f"GPU      : {hw['gpu']['name']}")
        print(f"RAM      : {hw['ram_gb']} Go")
        print(f"Stockage : {hw['storage']['free_gb']} Go libres / {hw['storage']['total_gb']} Go")
    else:
        kind = "Laptop" if hw["form_factor"] == "laptop" else "Desktop"
        print(f"=== Detected hardware ({kind}) ===")
        print(f"OS       : {hw['os']['name']} (kernel {hw['os']['kernel']})")
        print(f"CPU      : {hw['cpu']['name']} ({hw['cpu']['threads']} threads)")
        print(f"GPU      : {hw['gpu']['name']}")
        print(f"RAM      : {hw['ram_gb']} GB")
        print(f"Storage  : {hw['storage']['free_gb']} GB free / {hw['storage']['total_gb']} GB")
    print()


def main() -> int:
    lang, args = _parse_args(sys.argv[1:])
    hw = detect_hardware()
    print_hardware(hw, lang)

    if not args:
        msg = (
            "Astuce : passe un AppID ou un nom de jeu en argument pour tester la compatibilité."
            if lang == "fr"
            else "Tip: pass a Steam AppID or game title as an argument to check compatibility."
        )
        print(msg)
        return 0

    arg = " ".join(args).strip()
    if arg.isdigit():
        appid = int(arg)
    else:
        results = search_steam_games(arg, limit=1, lang=lang)
        if not results:
            print(f"Aucun jeu trouvé pour : {arg}" if lang == "fr" else f"No game found for: {arg}")
            return 1
        appid = results[0]["appid"]
        print(
            f"Jeu trouvé : {results[0]['name']} (AppID {appid})"
            if lang == "fr"
            else f"Found game: {results[0]['name']} (AppID {appid})"
        )

    app = fetch_steam_app(appid, lang=lang)
    if not app:
        print(
            f"Impossible de récupérer la fiche Steam pour AppID {appid}."
            if lang == "fr"
            else f"Unable to fetch Steam store details for AppID {appid}."
        )
        return 1

    protondb = fetch_protondb_summary(appid)
    report = compare_compatibility(hw, app, protondb, lang=lang)

    if lang == "fr":
        print(f"\n=== Rapport : {report['name']} (AppID {appid}) ===")
        print(f"Verdict global : {report['overall'].upper()} — {report['summary']}")
        print(f"ProtonDB       : {report['protondb']['label']} ({report['protondb']['total_reports']} retours)")
        storage_label, unit = "Stockage", "Go"
    else:
        print(f"\n=== Report: {report['name']} (AppID {appid}) ===")
        print(f"Overall verdict : {report['overall'].upper()} — {report['summary']}")
        print(f"ProtonDB        : {report['protondb']['label']} ({report['protondb']['total_reports']} reports)")
        storage_label, unit = "Storage", "GB"

    for key, label in (("cpu", "CPU"), ("gpu", "GPU"), ("ram", "RAM"), ("storage", storage_label)):
        check = report["checks"][key]
        extra = ""
        if key in ("cpu", "gpu"):
            local_info = check.get("local_match") or ("non reconnu" if lang == "fr" else "unrecognized")
            score_info = check.get("local_score")
            min_score = check.get("min_score")
            rec_score = check.get("rec_score")
            extra = f" (PC: {local_info} [{score_info}] | Min: {min_score} | Rec: {rec_score})"
        elif key == "ram":
            extra = f" (PC: {check.get('local_gb')} {unit} | Min: {check.get('min_gb')} {unit} | Rec: {check.get('rec_gb')} {unit})"
        elif key == "storage":
            free_word = "libre" if lang == "fr" else "free"
            extra = f" (PC {free_word}: {check.get('local_free_gb')} {unit} | Min: {check.get('min_gb')} {unit} | Rec: {check.get('rec_gb')} {unit})"
        print(f"  - {label:<8} : {check['status']}{extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
