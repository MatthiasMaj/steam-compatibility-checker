"""Tests unitaires pour le parseur Steam, les scores CPU/GPU et le comparateur."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from py_modules.benchmarks import score_cpu, score_gpu, split_alternatives
from py_modules.comparator import compare_compatibility
from py_modules.steam_api import parse_requirements_html


class TestBenchmarks(unittest.TestCase):
    def test_gpu_exact_scores_ordering(self) -> None:
        s_1060, _, c_1060 = score_gpu("NVIDIA GeForce GTX 1060 6GB")
        s_3060, _, c_3060 = score_gpu("NVIDIA GeForce RTX 3060")
        s_4070, _, c_4070 = score_gpu("RTX 4070")
        self.assertEqual(c_1060, "exact")
        self.assertEqual(c_3060, "exact")
        self.assertEqual(c_4070, "exact")
        self.assertIsNotNone(s_1060)
        self.assertIsNotNone(s_3060)
        self.assertIsNotNone(s_4070)
        self.assertLess(s_1060, s_3060)
        self.assertLess(s_3060, s_4070)

    def test_gpu_laptop_discount(self) -> None:
        desktop, _, _ = score_gpu("NVIDIA GeForce RTX 4060")
        laptop, _, _ = score_gpu("NVIDIA GeForce RTX 4060 Laptop GPU")
        self.assertLess(laptop, desktop)

    def test_cpu_exact_and_heuristic(self) -> None:
        s_i5_8400, _, c1 = score_cpu("Intel Core i5-8400")
        s_r5_5600, _, c2 = score_cpu("AMD Ryzen 5 5600")
        s_est, _, c3 = score_cpu("Intel Core i5-15400")
        self.assertEqual(c1, "exact")
        self.assertEqual(c2, "exact")
        self.assertEqual(c3, "estimated")
        self.assertLess(s_i5_8400, s_r5_5600)
        self.assertIsNotNone(s_est)

    def test_split_alternatives(self) -> None:
        parts = split_alternatives("GTX 1060 6GB / RX 580 or equivalent")
        self.assertEqual(parts, ["GTX 1060 6GB", "RX 580"])


class TestRequirementsParser(unittest.TestCase):
    def test_parse_french_requirements(self) -> None:
        sample = """
        <strong>Minimale :</strong><br>
        <ul class="bb_ul">
          <li><strong>Système d'exploitation :</strong> Windows 10 64-bit</li>
          <li><strong>Processeur :</strong> Intel Core i5-8400 / AMD Ryzen 5 2600</li>
          <li><strong>Mémoire vive :</strong> 12 Go de mémoire</li>
          <li><strong>Graphiques :</strong> GTX 1060 6GB / RX 580</li>
          <li><strong>Espace disque :</strong> 70 Go d'espace disque disponible</li>
        </ul>
        """
        parsed = parse_requirements_html(sample)
        self.assertEqual(parsed["ram_gb"], 12.0)
        self.assertEqual(parsed["storage_gb"], 70.0)
        self.assertIn("i5-8400", parsed["cpu"])
        self.assertIn("GTX 1060", parsed["gpu"])

    def test_parse_english_tb_storage(self) -> None:
        sample = "<ul><li><strong>Memory:</strong> 16 GB RAM</li><li><strong>Storage:</strong> 1 TB available space</li></ul>"
        parsed = parse_requirements_html(sample)
        self.assertEqual(parsed["ram_gb"], 16.0)
        self.assertEqual(parsed["storage_gb"], 1024.0)


class TestComparator(unittest.TestCase):
    def _sample_hw(self, cpu: str, gpu: str, ram: float, free_gb: float) -> dict:
        return {
            "cpu": {"name": cpu, "threads": 12, "cores": 6, "freq_ghz": 4.2},
            "gpu": {"name": gpu, "dedicated": True},
            "ram_gb": ram,
            "storage": {"path": "/home/deck", "total_gb": 512.0, "free_gb": free_gb},
            "os": {"name": "SteamOS", "id": "steamos", "kernel": "6.5", "is_steamos": True},
            "form_factor": "desktop",
        }

    def _sample_app(self) -> dict:
        return {
            "appid": 1091500,
            "name": "Test Game",
            "native_linux": False,
            "minimum": {
                "cpu": "Intel Core i5-8400 / AMD Ryzen 5 2600",
                "gpu": "GTX 1060 6GB / RX 580",
                "ram_gb": 8.0,
                "storage_gb": 50.0,
            },
            "recommended": {
                "cpu": "AMD Ryzen 5 5600",
                "gpu": "RTX 3060 / RX 6600 XT",
                "ram_gb": 16.0,
                "storage_gb": 70.0,
            },
        }

    def test_recommended_with_gold_protondb(self) -> None:
        hw = self._sample_hw("AMD Ryzen 5 5600X", "NVIDIA GeForce RTX 4060", 16.0, 200.0)
        proton = {"available": True, "tier": "gold", "total_reports": 1200}
        report = compare_compatibility(hw, self._sample_app(), proton)
        self.assertEqual(report["overall"], "recommended")
        self.assertEqual(report["protondb"]["status"], "ok")

    def test_borked_protondb_overrides_hardware(self) -> None:
        hw = self._sample_hw("AMD Ryzen 7 7800X3D", "NVIDIA GeForce RTX 4090", 32.0, 500.0)
        proton = {"available": True, "tier": "borked", "total_reports": 300}
        report = compare_compatibility(hw, self._sample_app(), proton)
        self.assertEqual(report["overall"], "incompatible")
        self.assertEqual(report["protondb"]["status"], "fail")

    def test_insufficient_gpu_and_ram(self) -> None:
        hw = self._sample_hw("Intel Core i5-8400", "Intel UHD 630", 8.0, 100.0)
        proton = {"available": True, "tier": "platinum", "total_reports": 500}
        report = compare_compatibility(hw, self._sample_app(), proton)
        self.assertEqual(report["overall"], "insufficient")
        self.assertEqual(report["checks"]["gpu"]["status"], "insufficient")

    def test_ryzen_pro_apu_raven_ridge_insufficient_for_aaa(self) -> None:
        hw = self._sample_hw(
            "AMD Ryzen 5 PRO 2400G with Radeon Vega Graphics",
            "Advanced Micro Devices, Inc. [AMD/ATI] Raven Ridge [Radeon Vega Series / Radeon Vega Mobile Series]",
            29.8,
            347.0,
        )
        hw["gpu"]["dedicated"] = False
        proton = {"available": True, "tier": "gold", "total_reports": 2800}
        report = compare_compatibility(hw, self._sample_app(), proton)
        self.assertEqual(report["checks"]["cpu"]["local_match"], "2400G")
        self.assertEqual(report["checks"]["gpu"]["local_match"], "VEGA 11")
        self.assertEqual(report["checks"]["gpu"]["status"], "insufficient")
        self.assertEqual(report["overall"], "insufficient")

    def test_unknown_cpu_gpu_never_claims_recommended(self) -> None:
        hw = self._sample_hw("CPU Mystère XYZ", "GPU Mystère ABC", 32.0, 500.0)
        hw["gpu"]["dedicated"] = True
        proton = {"available": True, "tier": "gold", "total_reports": 100}
        report = compare_compatibility(hw, self._sample_app(), proton)
        self.assertEqual(report["checks"]["cpu"]["status"], "unknown")
        self.assertEqual(report["checks"]["gpu"]["status"], "unknown")
        self.assertEqual(report["overall"], "unknown")

    def test_windows_ignores_protondb_borked(self) -> None:
        hw = self._sample_hw("AMD Ryzen 5 5600X", "NVIDIA GeForce RTX 4060", 16.0, 200.0)
        hw["os"] = {"name": "Windows 11", "id": "windows", "platform": "windows", "kernel": "10.0", "is_steamos": False}
        proton = {"available": True, "tier": "borked", "total_reports": 300}
        report = compare_compatibility(hw, self._sample_app(), proton, lang="en")
        self.assertEqual(report["overall"], "recommended")
        self.assertEqual(report["protondb"]["label"], "Native Windows")

    def test_macos_apple_silicon_scores_and_non_native(self) -> None:
        hw = self._sample_hw("Apple M3 Pro", "Apple M3 Pro", 18.0, 250.0)
        hw["os"] = {"name": "macOS 15", "id": "macos", "platform": "macos", "kernel": "24.0", "is_steamos": False}
        app = self._sample_app()
        app["native_mac"] = False
        proton = {"available": False, "tier": "unknown", "total_reports": 0}
        report = compare_compatibility(hw, app, proton, lang="fr")
        self.assertEqual(report["checks"]["cpu"]["local_match"], "M3 PRO")
        self.assertEqual(report["checks"]["gpu"]["local_match"], "APPLE M3 PRO")
        self.assertEqual(report["checks"]["gpu"]["status"], "minimum")
        self.assertEqual(report["protondb"]["status"], "warning")
        self.assertEqual(report["overall"], "minimum")

    def test_classic_game_fallout_nv_style_is_recommended(self) -> None:
        hw = self._sample_hw(
            "AMD Ryzen 5 PRO 2400G with Radeon Vega Graphics",
            "Advanced Micro Devices, Inc. [AMD/ATI] Raven Ridge [Radeon Vega Series / Radeon Vega Mobile Series]",
            29.8,
            342.0,
        )
        hw["gpu"]["dedicated"] = False
        classic_app = {
            "appid": 22380,
            "name": "Fallout: New Vegas",
            "native_linux": False,
            "minimum": parse_requirements_html(
                "<ul><li><strong>Processeur :</strong> Double cœur 2.0 GHz</li>"
                "<li><strong>Mémoire vive :</strong> 2 Go de RAM</li>"
                "<li><strong>Disque dur :</strong> 10 Go d'espace disque disponible</li>"
                "<li><strong>Carte graphique :</strong> NVIDIA GeForce séries 6 , ATI séries 1300XT</li></ul>"
            ),
            "recommended": {},
        }
        proton = {"available": True, "tier": "gold", "total_reports": 731}
        report = compare_compatibility(hw, classic_app, proton, lang="fr")
        self.assertEqual(report["checks"]["cpu"]["status"], "recommended")
        self.assertEqual(report["checks"]["gpu"]["status"], "recommended")
        self.assertEqual(report["checks"]["ram"]["status"], "recommended")
        self.assertEqual(report["checks"]["storage"]["status"], "recommended")
        self.assertEqual(report["overall"], "recommended")

    def test_generic_vram_opengl_indie_game_project_zomboid(self) -> None:
        hw = self._sample_hw(
            "AMD Ryzen 5 PRO 2400G with Radeon Vega Graphics",
            "Advanced Micro Devices, Inc. [AMD/ATI] Raven Ridge [Radeon Vega Series / Radeon Vega Mobile Series]",
            29.8,
            342.0,
        )
        hw["gpu"]["dedicated"] = False
        app = {
            "appid": 108600,
            "name": "Project Zomboid",
            "native_linux": True,
            "minimum": parse_requirements_html(
                "<ul><li><strong>Processor:</strong> Intel 2.77GHz Quad-core</li>"
                "<li><strong>Memory:</strong> 8 GB RAM</li>"
                "<li><strong>Storage:</strong> 10 GB available space</li>"
                "<li><strong>Graphics:</strong> Dedicated graphics card with 4 GB of VRAM minimum, OpenGL 2.1 and GLSL 1.2 support (generally 2012 or newer)</li></ul>"
            ),
            "recommended": {},
        }
        proton = {"available": True, "tier": "platinum", "total_reports": 306}
        report = compare_compatibility(hw, app, proton, lang="fr")
        self.assertEqual(report["checks"]["gpu"]["local_match"], "VEGA 11")
        self.assertEqual(report["checks"]["gpu"]["status"], "insufficient")
        self.assertEqual(report["overall"], "insufficient")

    def test_modern_radeon_without_rx_prefix_dune_awakening(self) -> None:
        s_5600xt, l_5600, c1 = score_gpu("AMD Radeon 5600XT (6 Go)")
        s_6700xt, l_6700, c2 = score_gpu("AMD Radeon 6700XT (12 Go)")
        self.assertEqual(c1, "exact")
        self.assertEqual(c2, "exact")
        self.assertEqual(l_5600, "RX 5600 XT")
        self.assertEqual(l_6700, "RX 6700 XT")
        self.assertGreater(s_5600xt, 300)
        self.assertGreater(s_6700xt, s_5600xt)

    def test_cpu_intel_hyphenless_and_no_ryzen_collision(self) -> None:
        s_i7_2600, l_i7_2600, c1 = score_cpu("Intel Core i7-2600K")
        s_i5_8400, l_i5_8400, c2 = score_cpu("Intel Core i5 8400")
        s_mhz, l_mhz, c3 = score_cpu("2600 MHz Dual-core")
        s_r5_2600, l_r5_2600, c4 = score_cpu("AMD Ryzen 5 2600")
        self.assertEqual((l_i7_2600, c1), ("I7-2600", "exact"))
        self.assertEqual((l_i5_8400, c2), ("I5-8400", "exact"))
        self.assertEqual((l_mhz, c3), ("2 cœurs", "estimated"))
        self.assertEqual((l_r5_2600, c4), ("2600", "exact"))
        self.assertLess(s_i7_2600, s_r5_2600)
        self.assertLess(s_mhz, s_r5_2600)
        self.assertEqual(s_i5_8400, 300)

    def test_darkest_dungeon_open_gl_space_and_omitted_cpu(self) -> None:
        hw = self._sample_hw(
            "AMD Ryzen 5 PRO 2400G with Radeon Vega Graphics",
            "Advanced Micro Devices, Inc. [AMD/ATI] Raven Ridge [Radeon Vega Series / Radeon Vega Mobile Series]",
            29.8,
            342.0,
        )
        hw["gpu"]["dedicated"] = False
        app = {
            "appid": 262060,
            "name": "Darkest Dungeon",
            "native_linux": True,
            "minimum": parse_requirements_html(
                "<ul><li><strong>Memory:</strong> 2 GB RAM</li>"
                "<li><strong>Graphics:</strong> Open GL 3.2+ Compliant</li>"
                "<li><strong>Storage:</strong> 2 GB available space</li></ul>"
            ),
            "recommended": parse_requirements_html(
                "<ul><li><strong>Memory:</strong> 2 GB RAM</li>"
                "<li><strong>Graphics:</strong> Open GL 3.2+ Compliant</li>"
                "<li><strong>Storage:</strong> 2 GB available space</li></ul>"
            ),
        }
        proton = {"available": True, "tier": "platinum", "total_reports": 98}
        report = compare_compatibility(hw, app, proton, lang="fr")
        self.assertEqual(report["checks"]["gpu"]["status"], "recommended")
        self.assertEqual(report["checks"]["ram"]["status"], "recommended")
        self.assertEqual(report["checks"]["storage"]["status"], "recommended")
        self.assertEqual(report["overall"], "recommended")

    def test_dota2_linux_legacy_gpus(self) -> None:
        for raw in ("NVIDIA GeForce 8600", "9600 GT", "AMD HD 2xxx à 4xxx", "AMD HD 5xxx+", "Intel HD 3000"):
            if "9600 GT" in raw:
                continue
            s, _, conf = score_gpu(raw)
            self.assertIsNotNone(s, f"Failed to score {raw}")
            self.assertEqual(conf, "estimated")
            self.assertLess(s, 100)

    def test_retro_low_spec_daggerfall_is_recommended(self) -> None:
        hw = self._sample_hw(
            "AMD Ryzen 5 PRO 2400G with Radeon Vega Graphics",
            "Advanced Micro Devices, Inc. [AMD/ATI] Raven Ridge [Radeon Vega Series / Radeon Vega Mobile Series]",
            29.8,
            343.0,
        )
        hw["gpu"]["dedicated"] = False
        app = {
            "appid": 1812390,
            "name": "The Elder Scrolls II: Daggerfall",
            "native_linux": False,
            "minimum": parse_requirements_html(
                "<ul><li><strong>Processor:</strong> Intel i486 DX2</li>"
                "<li><strong>Memory:</strong> 10 MB RAM</li>"
                "<li><strong>Storage:</strong> 20 MB available space</li></ul>"
            ),
            "recommended": {},
        }
        proton = {"available": True, "tier": "platinum", "total_reports": 22}
        report = compare_compatibility(hw, app, proton, lang="fr")
        self.assertEqual(report["checks"]["cpu"]["status"], "recommended")
        self.assertEqual(report["checks"]["gpu"]["status"], "recommended")
        self.assertEqual(report["overall"], "recommended")


if __name__ == "__main__":
    unittest.main()
