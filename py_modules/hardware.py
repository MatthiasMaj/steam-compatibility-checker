"""Détection matérielle locale sous Linux / SteamOS (PC fixe ou portable)."""

from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
from typing import Any


def _run_cmd(cmd: list[str], timeout: int = 3) -> str:
    try:
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return res.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _read_file(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().strip()
    except OSError:
        return ""


def _detect_cpu() -> dict[str, Any]:
    cpuinfo = _read_file("/proc/cpuinfo")
    model = ""
    threads = 0
    max_mhz = 0.0

    for line in cpuinfo.splitlines():
        if ":" not in line:
            continue
        key, value = [p.strip() for p in line.split(":", 1)]
        if key == "model name" and not model:
            model = value
        elif key == "processor":
            threads += 1
        elif key == "cpu MHz":
            try:
                mhz = float(value)
                if mhz > max_mhz:
                    max_mhz = mhz
            except ValueError:
                pass

    if not model:
        lscpu_out = _run_cmd(["lscpu"])
        for line in lscpu_out.splitlines():
            if line.lower().startswith("model name:") or line.lower().startswith("nom de modèle"):
                model = line.split(":", 1)[1].strip()
                break

    if not model:
        model = platform.processor() or "Processeur inconnu"

    # Nettoyage des mentions superflues
    model_clean = re.sub(r"\((R|TM|r|tm)\)", "", model)
    model_clean = re.sub(r"\s+", " ", model_clean).strip()

    cores = threads or os.cpu_count() or 0
    freq_ghz = round(max_mhz / 1000.0, 2) if max_mhz > 0 else None

    return {
        "name": model_clean,
        "threads": threads or os.cpu_count() or 0,
        "cores": cores,
        "freq_ghz": freq_ghz,
    }


def _detect_ram_gb() -> float:
    meminfo = _read_file("/proc/meminfo")
    for line in meminfo.splitlines():
        if line.startswith("MemTotal:"):
            parts = line.split()
            if len(parts) >= 2:
                kb = float(parts[1])
                gb = kb / (1024.0 * 1024.0)
                return round(gb, 1)
    return 0.0


def _is_dedicated_gpu(name: str) -> bool:
    low = name.lower()
    if any(k in low for k in ("rtx", "gtx", "rx ", "radeon pro", "arc a", "arc b")):
        return True
    if "nvidia" in low and "tegra" not in low:
        return True
    if "radeon" in low and not any(
        igpu in low for igpu in ("vega", "graphics", "raphael", "phoenix", "rembrandt", "barcelo")
    ):
        return True
    return False


def _detect_gpus() -> list[dict[str, Any]]:
    gpus: list[dict[str, Any]] = []
    seen: set[str] = set()

    lspci_out = _run_cmd(["lspci"])
    for line in lspci_out.splitlines():
        if not any(
            marker in line
            for marker in ("VGA compatible controller", "3D controller", "Display controller")
        ):
            continue
        desc = line.split(":", 2)[-1].strip() if line.count(":") >= 2 else line
        # Nettoyage des infos de révision PCI
        desc = re.sub(r"\s*\(rev\s+[0-9a-fA-F]+\)\s*$", "", desc).strip()
        if desc and desc not in seen:
            seen.add(desc)
            gpus.append({"name": desc, "dedicated": _is_dedicated_gpu(desc)})

    if not gpus:
        glx_out = _run_cmd(["glxinfo", "-B"])
        for line in glx_out.splitlines():
            if "Device:" in line or "OpenGL renderer string:" in line:
                desc = line.split(":", 1)[1].strip()
                desc = re.sub(r"\s*\([^)]*\)\s*$", "", desc).strip()
                if desc and desc not in seen:
                    seen.add(desc)
                    gpus.append({"name": desc, "dedicated": _is_dedicated_gpu(desc)})
                    break

    # Sur PC portable à double GPU (iGPU + dGPU), on place le GPU dédié en premier
    gpus.sort(key=lambda g: (0 if g["dedicated"] else 1))

    if not gpus:
        gpus.append({"name": "GPU inconnu", "dedicated": False})

    return gpus


def _detect_storage_gb() -> dict[str, float]:
    # Cherche d'abord le dossier home / bibliothèque Steam
    home = os.path.expanduser("~")
    target = home if os.path.exists(home) else "/"
    try:
        usage = shutil.disk_usage(target)
        return {
            "path": target,
            "total_gb": round(usage.total / (1024**3), 1),
            "free_gb": round(usage.free / (1024**3), 1),
        }
    except OSError:
        return {"path": target, "total_gb": 0.0, "free_gb": 0.0}


def _detect_os_info() -> dict[str, str]:
    pretty = "Linux"
    os_id = "linux"
    os_release = _read_file("/etc/os-release")
    for line in os_release.splitlines():
        if line.startswith("PRETTY_NAME="):
            pretty = line.split("=", 1)[1].strip().strip('"')
        elif line.startswith("ID="):
            os_id = line.split("=", 1)[1].strip().strip('"').lower()
    return {
        "name": pretty,
        "id": os_id,
        "kernel": platform.release(),
        "is_steamos": "steamos" in os_id or "bazzite" in os_id or "holo" in pretty.lower(),
    }


def _detect_form_factor() -> str:
    # Heuristique : présence d'une batterie = PC portable
    ps_dir = "/sys/class/power_supply"
    if os.path.isdir(ps_dir):
        for entry in os.listdir(ps_dir):
            if entry.startswith("BAT"):
                return "laptop"
    chassis = _read_file("/sys/class/dmi/id/chassis_type")
    if chassis in {"8", "9", "10", "11", "14", "30", "31", "32"}:
        return "laptop"
    return "desktop"


def detect_hardware() -> dict[str, Any]:
    """Retourne un résumé complet du matériel de la machine."""
    cpu = _detect_cpu()
    ram_gb = _detect_ram_gb()
    gpus = _detect_gpus()
    storage = _detect_storage_gb()
    os_info = _detect_os_info()
    form_factor = _detect_form_factor()

    return {
        "cpu": cpu,
        "ram_gb": ram_gb,
        "gpu": gpus[0],
        "all_gpus": gpus,
        "storage": storage,
        "os": os_info,
        "form_factor": form_factor,
    }
