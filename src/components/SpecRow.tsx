import React from "react";
import type { CompatLevel } from "../types";
import { CompatBadge } from "./CompatBadge";

interface SpecRowProps {
  title: string;
  localText: string;
  minText?: string | null;
  recText?: string | null;
  status: CompatLevel;
}

export const SpecRow: React.FC<SpecRowProps> = ({
  title,
  localText,
  minText,
  recText,
  status,
}) => {
  return (
    <div
      style={{
        padding: "8px 10px",
        marginBottom: "6px",
        borderRadius: "6px",
        backgroundColor: "rgba(255, 255, 255, 0.05)",
        fontSize: "12px",
      }}
    >
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: "4px",
        }}
      >
        <strong style={{ color: "#e5ecf5" }}>{title}</strong>
        <CompatBadge level={status} />
      </div>
      <div style={{ color: "#c4d1e0", marginBottom: "2px" }}>
        <span>PC : </span>
        <span style={{ color: "#ffffff" }}>{localText}</span>
      </div>
      {minText && (
        <div style={{ color: "#93a4b8", fontSize: "11px" }}>Min : {minText}</div>
      )}
      {recText && (
        <div style={{ color: "#93a4b8", fontSize: "11px" }}>Rec : {recText}</div>
      )}
    </div>
  );
};
