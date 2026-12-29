// CadRoam API client: convert STEP, IGES, DXF, DWG, ACIS and Inventor files to
// GLB, STL, OBJ or measurements. Zero dependencies, Node 20+.
//
//   import { Client } from "cadroam";
//   const client = new Client();               // reads CADROAM_API_KEY
//   const r = await client.convert("part.step", { to: "glb" });
//   console.log(r.output, r.measurements.volume_mm3, r.conversionsRemaining);
//
// Every conversion uses one conversion from your plan or top-up credits.
import { openAsBlob } from "node:fs";
import { access, rename, rm } from "node:fs/promises";
import { createWriteStream } from "node:fs";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import path from "node:path";

export const VERSION = "0.1.1";
export const DEFAULT_BASE_URL = "https://api.cadroam.com";
export const INPUT_EXTENSIONS = ["step", "stp", "p21", "iges", "igs", "dxf", "dwg", "sat", "sab", "ipt", "iam"];
export const OUTPUT_FORMATS = ["glb", "stl", "obj", "json"];

export const HINTS = {
  401: "Missing or invalid API key. Set CADROAM_API_KEY (free trial key: https://api.cadroam.com/trial).",
  402: "No conversions left this period. Upgrade or add a top-up at https://api.cadroam.com/dashboard.",
  408: "The upload stalled or was too slow (needs about 64 KB/s). Not charged.",
  413: "The file is larger than your plan allows (Starter 50 MB, Pro 100 MB, Scale 130 MB).",
  415: "Not a supported CAD file, or the content does not match the file name.",
  422: "The file could not be converted (no geometry, too complex, or over the time limit). Not charged.",
  429: "Rate limit or too many conversions at once. Wait and retry.",
  503: "The converter is busy. Retry after the Retry-After delay. Not charged.",
};

export class CadroamError extends Error {
  constructor(message, { status = 0, code = "", retryAfter = null } = {}) {
    const hint = HINTS[status] ?? "";
    super(hint && !message.includes(hint) ? `${message} (${hint})` : message);
    this.name = "CadroamError";
    this.status = status;
    this.code = code;
    this.retryAfter = retryAfter;
    this.hint = hint;
  }
}

const toInt = (v) => (v == null || v === "" || Number.isNaN(Number(v)) ? null : Number(v));
const exists = (p) => access(p).then(() => true, () => false);

export class Client {
  constructor({ apiKey, baseUrl, timeoutMs = 330_000 } = {}) {
    this.apiKey = apiKey ?? process.env.CADROAM_API_KEY ?? "";
    this.baseUrl = (baseUrl ?? process.env.CADROAM_API_URL ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
    this.timeoutMs = timeoutMs;
  }

  /** Convert a CAD file. Writes `output` (default: input name with the new extension)
   *  unless to === "json", which returns measurements only. */
  async convert(file, { to = "glb", output, overwrite = false } = {}) {
    this.#requireKey();
    to = String(to).toLowerCase();
    if (!OUTPUT_FORMATS.includes(to)) throw new CadroamError(`'to' must be one of ${OUTPUT_FORMATS.join(", ")}`);
    const name = path.basename(file);
    const ext = path.extname(name).slice(1).toLowerCase();
    if (!INPUT_EXTENSIONS.includes(ext)) {
      throw new CadroamError(`Unsupported input '${name}'. Supported: ${INPUT_EXTENSIONS.join(", ")}`);
    }
    let out = null;
    if (to !== "json") {
      out = output ?? file.slice(0, file.length - path.extname(file).length) + "." + to;
      if (!overwrite && (await exists(out))) throw new CadroamError(`${out} already exists (pass overwrite: true)`);
    }
    let body;
    try {
      body = await openAsBlob(file);
    } catch (err) {
      throw new CadroamError(`Cannot read ${file}: ${err.message}`);
    }
    const q = new URLSearchParams({ to, filename: name });
    const res = await this.#fetch(`/v1/convert?${q}`, {
      method: "POST",
      body,
      headers: { "Content-Type": "application/octet-stream" },
    });
    const conversionsRemaining = toInt(res.headers.get("x-conversions-remaining"));
    const conversionMs = toInt(res.headers.get("x-conversion-ms"));
    if (to === "json") {
      return { format: to, output: null, bytesWritten: 0, measurements: await res.json(), conversionsRemaining, conversionMs };
    }
    const measurements = JSON.parse(res.headers.get("x-measurements") || "{}");
    const tmp = out + ".part";
    let bytesWritten = 0;
    try {
      const counter = async function* (src) {
        for await (const chunk of src) {
          bytesWritten += chunk.length;
          yield chunk;
        }
      };
      await pipeline(Readable.fromWeb(res.body), counter, createWriteStream(tmp));
      await rename(tmp, out);
    } catch (err) {
      await rm(tmp, { force: true });
      throw err;
    }
    return { format: to, output: out, bytesWritten, measurements, conversionsRemaining, conversionMs };
  }

  /** Bounding box (mm), volume, surface area, triangles, watertightness. Uses one conversion. */
  async measure(file) {
    return (await this.convert(file, { to: "json" })).measurements;
  }

  /** Plan, remaining conversions, top-up credits and limits. Free. */
  async usage() {
    return (await this.#fetch("/v1/usage", { method: "GET" })).json();
  }

  #requireKey() {
    if (!this.apiKey) throw new CadroamError("No API key. Set CADROAM_API_KEY or pass { apiKey }.", { status: 401, code: "unauthorized" });
  }

  async #fetch(route, init) {
    this.#requireKey();
    let res;
    try {
      res = await fetch(this.baseUrl + route, {
        ...init,
        headers: { ...init.headers, Authorization: `Bearer ${this.apiKey}`, "User-Agent": `cadroam-node/${VERSION}` },
        signal: AbortSignal.timeout(this.timeoutMs),
      });
    } catch (err) {
      throw new CadroamError(`Network error: ${err.cause?.message ?? err.message}`);
    }
    if (!res.ok) {
      let code = "";
      let message = res.statusText;
      try {
        const e = (await res.json()).error;
        code = e.code ?? "";
        message = e.message ?? message;
      } catch {}
      throw new CadroamError(`HTTP ${res.status}${code ? " " + code : ""}: ${message}`, {
        status: res.status,
        code,
        retryAfter: toInt(res.headers.get("retry-after")),
      });
    }
    return res;
  }
}
