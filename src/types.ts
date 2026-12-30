export type CompatLevel =
  | "recommended"
  | "minimum"
  | "insufficient"
  | "incompatible"
  | "unknown";

export type ProtonStatus = "ok" | "warning" | "fail" | "unknown";

export interface HardwareInfo {
  cpu: {
    name: string;
    threads: number;
    cores: number;
    freq_ghz: number | null;
  };
  ram_gb: number;
  gpu: {
    name: string;
    dedicated: boolean;
  };
  all_gpus: Array<{
    name: string;
    dedicated: boolean;
  }>;
  storage: {
    path: string;
    total_gb: number;
    free_gb: number;
  };
  os: {
    name: string;
    id: string;
    kernel: string;
    is_steamos: boolean;
  };
  form_factor: "laptop" | "desktop";
}

export interface ProtonDBReport {
  available: boolean;
  tier: string;
  best_tier: string | null;
  confidence: string | null;
  score: number | null;
  total_reports: number;
  url: string;
  status: ProtonStatus;
  label: string;
  detail: string;
}

export interface ComponentCheck {
  status: CompatLevel;
  local: string;
  local_match: string | null;
  local_confidence: "exact" | "estimated" | "unknown";
  local_score: number | null;
  min_raw: string | null;
  min_score: number | null;
  rec_raw: string | null;
  rec_score: number | null;
}

export interface NumericCheck {
  status: CompatLevel;
  local_gb?: number;
  local_free_gb?: number;
  min_gb: number | null;
  rec_gb: number | null;
}

export interface CompatibilityReport {
  appid: number;
  name: string;
  header_image?: string | null;
  native_linux: boolean;
  overall: CompatLevel;
  hardware_verdict: CompatLevel;
  summary: string;
  protondb: ProtonDBReport;
  checks: {
    cpu: ComponentCheck;
    gpu: ComponentCheck;
    ram: NumericCheck;
    storage: NumericCheck;
  };
  error?: string;
}

export interface SearchGameItem {
  appid: number;
  name: string;
  tiny_image?: string | null;
}
