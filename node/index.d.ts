export declare const VERSION: string;
export declare const DEFAULT_BASE_URL: string;
export declare const INPUT_EXTENSIONS: readonly string[];
export declare const OUTPUT_FORMATS: readonly ["glb", "stl", "obj", "json"];
export declare const HINTS: Record<number, string>;

export type OutputFormat = "glb" | "stl" | "obj" | "json";

export interface Part {
  name: string;
  triangles: number;
  bbox_mm: Measurements["bbox_mm"];
  surface_area_mm2: number;
  volume_mm3: number | null;
  watertight: boolean;
}

export interface Measurements {
  input_bytes: number;
  triangles: number;
  vertices: number;
  parts: number;
  meters_per_unit: number | null;
  bbox_mm: { min: [number, number, number]; max: [number, number, number]; size: [number, number, number] } | null;
  surface_area_mm2: number | null;
  volume_mm3: number | null;
  watertight: boolean | null;
  open_edges: number;
  nonmanifold_edges: number;
  warning: string | null;
  engine: string;
  /** `to: "json"` / `measure()` only: the first 1,000 parts. `volume_mm3` is null when a part is not closed. */
  part_list?: Part[];
  [key: string]: unknown;
}

export interface ConversionResult {
  format: OutputFormat;
  output: string | null;
  bytesWritten: number;
  measurements: Measurements;
  conversionsRemaining: number | null;
  conversionMs: number | null;
}

export interface Usage {
  plan: string;
  status: string;
  period_end: number | null;
  monthly_quota: number;
  used_this_period: number;
  topup_credits: number;
  remaining: number;
  max_file_mb: number;
  timeout_s: number;
}

export declare class CadroamError extends Error {
  status: number;
  code: string;
  retryAfter: number | null;
  hint: string;
}

export declare class Client {
  constructor(options?: { apiKey?: string; baseUrl?: string; timeoutMs?: number });
  convert(file: string, options?: { to?: OutputFormat; output?: string; overwrite?: boolean }): Promise<ConversionResult>;
  measure(file: string): Promise<Measurements>;
  usage(): Promise<Usage>;
}
