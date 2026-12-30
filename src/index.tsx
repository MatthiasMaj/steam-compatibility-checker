import React, { useCallback, useEffect, useState } from "react";
import {
  ButtonItem,
  PanelSection,
  PanelSectionRow,
  TextField,
  staticClasses,
} from "@decky/ui";
import { callable, definePlugin } from "@decky/api";
import { FaMicrochip } from "react-icons/fa";

import { CompatBadge, ProtonBadge } from "./components/CompatBadge";
import { SpecRow } from "./components/SpecRow";
import { detectCurrentAppId } from "./utils/steam";
import type { CompatibilityReport, HardwareInfo, SearchGameItem } from "./types";

type Lang = "fr" | "en";

const UI_TEXT: Record<Lang, Record<string, string>> = {
  fr: {
    hwSection: "Ma configuration",
    type: "Type",
    laptop: "PC portable",
    desktop: "PC de bureau",
    ram: "RAM",
    free: "Libre",
    unit: "Go",
    detecting: "Détection du matériel en cours...",
    analyzing: "Analyse en cours...",
    analyzeBtn: "Analyser le jeu sélectionné",
    infoSection: "Information",
    noGameDetected:
      "Aucun jeu détecté sur l'écran actuel. Ouvre une fiche de jeu ou utilise la recherche ci-dessous.",
    reports: "retours",
    cpuTitle: "Processeur (CPU)",
    gpuTitle: "Carte graphique (GPU)",
    ramTitle: "Mémoire vive (RAM)",
    storageTitle: "Stockage libre",
    searchSection: "Rechercher un jeu",
    searchLabel: "Nom du jeu Steam",
    searchBtn: "Rechercher",
    noResults: "Aucun jeu trouvé pour cette recherche.",
    switchLang: "Switch to English (EN)",
  },
  en: {
    hwSection: "My hardware",
    type: "Type",
    laptop: "Laptop",
    desktop: "Desktop",
    ram: "RAM",
    free: "Free",
    unit: "GB",
    detecting: "Detecting hardware...",
    analyzing: "Analyzing...",
    analyzeBtn: "Check selected game",
    infoSection: "Info",
    noGameDetected:
      "No game detected on the current screen. Open a game page or use the search below.",
    reports: "reports",
    cpuTitle: "Processor (CPU)",
    gpuTitle: "Graphics (GPU)",
    ramTitle: "Memory (RAM)",
    storageTitle: "Free storage",
    searchSection: "Search a game",
    searchLabel: "Steam game title",
    searchBtn: "Search",
    noResults: "No games found for this query.",
    switchLang: "Passer en français (FR)",
  },
};

const getHardware = callable<[forceRefresh?: boolean], HardwareInfo>("get_hardware");
const checkGame = callable<
  [appid: number, forceRefresh?: boolean, lang?: string],
  CompatibilityReport
>("check_game");
const searchGames = callable<[query: string, lang?: string], SearchGameItem[]>(
  "search_games"
);

const initialLang = (): Lang =>
  (navigator.language || "en").toLowerCase().startsWith("fr") ? "fr" : "en";

const Content: React.FC = () => {
  const [lang, setLang] = useState<Lang>(initialLang);
  const [hardware, setHardware] = useState<HardwareInfo | null>(null);
  const [report, setReport] = useState<CompatibilityReport | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [searchResults, setSearchResults] = useState<SearchGameItem[]>([]);
  const [activeAppId, setActiveAppId] = useState<number | null>(null);

  const t = UI_TEXT[lang];

  const runCheck = useCallback(
    async (appid: number, forceRefresh = false, targetLang: Lang = lang) => {
      setLoading(true);
      setError(null);
      setActiveAppId(appid);
      try {
        const result = await checkGame(appid, forceRefresh, targetLang);
        if (result.error) {
          setError(result.error);
          setReport(null);
        } else {
          setReport(result);
        }
      } catch (e) {
        setError(String(e));
      } finally {
        setLoading(false);
      }
    },
    [lang]
  );

  useEffect(() => {
    getHardware(false)
      .then((hw) => setHardware(hw))
      .catch((e) => setError(String(e)));

    const current = detectCurrentAppId();
    if (current) {
      void runCheck(current, false, lang);
    }
  }, [runCheck, lang]);

  const handleToggleLang = () => {
    const next: Lang = lang === "fr" ? "en" : "fr";
    setLang(next);
    if (activeAppId) {
      void runCheck(activeAppId, false, next);
    }
  };

  const handleDetectCurrent = async () => {
    const current = detectCurrentAppId();
    if (!current) {
      setError(t.noGameDetected);
      return;
    }
    await runCheck(current, true, lang);
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    setError(null);
    try {
      const items = await searchGames(searchQuery.trim(), lang);
      setSearchResults(items);
      if (items.length === 0) {
        setError(t.noResults);
      }
    } catch (e) {
      setError(String(e));
    }
  };

  return (
    <div>
      <PanelSection title={t.hwSection}>
        {hardware ? (
          <PanelSectionRow>
            <div style={{ fontSize: "11px", color: "#c4d1e0", lineHeight: 1.45 }}>
              <div>
                <strong>{t.type}:</strong>{" "}
                {hardware.form_factor === "laptop" ? t.laptop : t.desktop} (
                {hardware.os.name})
              </div>
              <div>
                <strong>CPU:</strong> {hardware.cpu.name}
              </div>
              <div>
                <strong>GPU:</strong> {hardware.gpu.name}
              </div>
              <div>
                <strong>{t.ram}:</strong> {hardware.ram_gb} {t.unit} |{" "}
                <strong>{t.free}:</strong> {hardware.storage.free_gb} {t.unit}
              </div>
            </div>
          </PanelSectionRow>
        ) : (
          <PanelSectionRow>
            <div style={{ fontSize: "12px", color: "#93a4b8" }}>{t.detecting}</div>
          </PanelSectionRow>
        )}
        <PanelSectionRow>
          <ButtonItem layout="below" onClick={handleDetectCurrent} disabled={loading}>
            {loading ? t.analyzing : t.analyzeBtn}
          </ButtonItem>
        </PanelSectionRow>
        <PanelSectionRow>
          <ButtonItem layout="below" onClick={handleToggleLang} disabled={loading}>
            {t.switchLang}
          </ButtonItem>
        </PanelSectionRow>
      </PanelSection>

      {error && (
        <PanelSection title={t.infoSection}>
          <PanelSectionRow>
            <div style={{ fontSize: "12px", color: "#ffb3b3" }}>{error}</div>
          </PanelSectionRow>
        </PanelSection>
      )}

      {report && (
        <PanelSection title={report.name}>
          <PanelSectionRow>
            <div
              style={{
                display: "flex",
                flexWrap: "wrap",
                gap: "6px",
                alignItems: "center",
                marginBottom: "6px",
              }}
            >
              <CompatBadge level={report.overall} />
              <ProtonBadge
                tier={report.protondb.tier}
                status={report.protondb.status}
                label={report.protondb.label}
              />
            </div>
            <div style={{ fontSize: "12px", color: "#d5dce6", marginBottom: "8px" }}>
              {report.summary}
            </div>
            <div style={{ fontSize: "11px", color: "#93a4b8" }}>
              {report.protondb.detail}
              {report.protondb.total_reports > 0
                ? ` (${report.protondb.total_reports} ${t.reports})`
                : ""}
            </div>
          </PanelSectionRow>

          <PanelSectionRow>
            <SpecRow
              title={t.cpuTitle}
              localText={report.checks.cpu.local}
              minText={report.checks.cpu.min_raw}
              recText={report.checks.cpu.rec_raw}
              status={report.checks.cpu.status}
            />
            <SpecRow
              title={t.gpuTitle}
              localText={report.checks.gpu.local}
              minText={report.checks.gpu.min_raw}
              recText={report.checks.gpu.rec_raw}
              status={report.checks.gpu.status}
            />
            <SpecRow
              title={t.ramTitle}
              localText={`${report.checks.ram.local_gb ?? "?"} ${t.unit}`}
              minText={
                report.checks.ram.min_gb
                  ? `${report.checks.ram.min_gb} ${t.unit}`
                  : null
              }
              recText={
                report.checks.ram.rec_gb
                  ? `${report.checks.ram.rec_gb} ${t.unit}`
                  : null
              }
              status={report.checks.ram.status}
            />
            <SpecRow
              title={t.storageTitle}
              localText={`${report.checks.storage.local_free_gb ?? "?"} ${t.unit}`}
              minText={
                report.checks.storage.min_gb
                  ? `${report.checks.storage.min_gb} ${t.unit}`
                  : null
              }
              recText={
                report.checks.storage.rec_gb
                  ? `${report.checks.storage.rec_gb} ${t.unit}`
                  : null
              }
              status={report.checks.storage.status}
            />
          </PanelSectionRow>
        </PanelSection>
      )}

      <PanelSection title={t.searchSection}>
        <PanelSectionRow>
          <TextField
            label={t.searchLabel}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <ButtonItem layout="below" onClick={handleSearch} disabled={loading}>
            {t.searchBtn}
          </ButtonItem>
        </PanelSectionRow>
        {searchResults.map((item) => (
          <PanelSectionRow key={item.appid}>
            <ButtonItem
              layout="below"
              onClick={() => runCheck(item.appid, false, lang)}
              disabled={loading}
            >
              {activeAppId === item.appid ? `• ${item.name}` : item.name}
            </ButtonItem>
          </PanelSectionRow>
        ))}
      </PanelSection>
    </div>
  );
};

export default definePlugin(() => ({
  name: "Steam Compatibility Checker",
  title: <div className={staticClasses.Title}>Steam Compatibility Checker</div>,
  content: <Content />,
  icon: <FaMicrochip />,
}));
