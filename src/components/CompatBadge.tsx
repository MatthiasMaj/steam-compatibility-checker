import React from "react";
import type { CompatLevel, ProtonStatus } from "../types";

const LEVEL_STYLES: Record<CompatLevel, { bg: string; fg: string; label: string }> = {
  recommended: { bg: "#1f6f43", fg: "#d8ffe8", label: "Recommandée" },
  minimum: { bg: "#8a5a00", fg: "#fff1c2", label: "Minimale" },
  insufficient: { bg: "#8f2424", fg: "#ffd8d8", label: "Insuffisante" },
  incompatible: { bg: "#6b1111", fg: "#ffcccc", label: "Incompatible" },
  unknown: { bg: "#3a414d", fg: "#d5dce6", label: "Inconnu" },
};

const PROTON_STYLES: Record<string, { bg: string; fg: string }> = {
  native: { bg: "#1a6f5c", fg: "#d6fff5" },
  platinum: { bg: "#7d8fb3", fg: "#0e1522" },
  gold: { bg: "#b58900", fg: "#fff8d6" },
  silver: { bg: "#6c757d", fg: "#f1f3f5" },
  bronze: { bg: "#8c4a1c", fg: "#ffe2cc" },
  borked: { bg: "#8f1d1d", fg: "#ffd6d6" },
  pending: { bg: "#3a414d", fg: "#d5dce6" },
  unknown: { bg: "#3a414d", fg: "#d5dce6" },
};

export const CompatBadge: React.FC<{ level: CompatLevel; text?: string }> = ({
  level,
  text,
}) => {
  const style = LEVEL_STYLES[level] ?? LEVEL_STYLES.unknown;
  return (
    <span
      style={{
        display: "inline-block",
        padding: "2px 8px",
        borderRadius: "999px",
        backgroundColor: style.bg,
        color: style.fg,
        fontSize: "11px",
        fontWeight: 700,
        letterSpacing: "0.02em",
      }}
    >
      {text ?? style.label}
    </span>
  );
};

export const ProtonBadge: React.FC<{ tier: string; status: ProtonStatus; label: string }> = ({
  tier,
  label,
}) => {
  const key = tier.toLowerCase();
  const style = PROTON_STYLES[key] ?? PROTON_STYLES.unknown;
  return (
    <span
      style={{
        display: "inline-block",
        padding: "2px 8px",
        borderRadius: "999px",
        backgroundColor: style.bg,
        color: style.fg,
        fontSize: "11px",
        fontWeight: 700,
      }}
    >
      {label}
    </span>
  );
};
