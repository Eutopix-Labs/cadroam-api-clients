import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { spawn, execFileSync } from "node:child_process";
import { mkdtempSync, writeFileSync, readFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { Client, CadroamError } from "../index.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const fake = path.join(here, "..", "..", "python", "tests", "fake_api.py");
let proc, url, dir, step;

before(async () => {
  proc = spawn("python3", ["-I", fake], { stdio: ["pipe", "pipe", "inherit"] });
  url = await new Promise((resolve) => proc.stdout.once("data", (d) => resolve(String(d).trim())));
  dir = mkdtempSync(path.join(tmpdir(), "cadroam-"));
  step = path.join(dir, "part.step");
  writeFileSync(step, "ISO-10303-21;" + "x".repeat(5000));
});
after(() => proc.stdin.end());

const client = (apiKey = "good") => new Client({ apiKey, baseUrl: url });

test("convert writes the mesh and reads the headers", async () => {
  const r = await client().convert(step, { to: "glb" });
  assert.equal(r.output, path.join(dir, "part.glb"));
  assert.equal(readFileSync(r.output).length, r.bytesWritten);
  assert.equal(r.bytesWritten, 20000);
  assert.equal(r.measurements.volume_mm3, 1000);
  assert.equal(r.conversionsRemaining, 298);
  assert.equal(r.conversionMs, 42);
});

test("refuses to overwrite unless asked", async () => {
  await client().convert(step, { to: "stl" });
  await assert.rejects(client().convert(step, { to: "stl" }), CadroamError);
  await client().convert(step, { to: "stl", overwrite: true });
});

test("measure and usage", async () => {
  assert.equal((await client().measure(step)).watertight, true);
  assert.equal((await client().usage()).remaining, 299);
});

test("errors carry status, code, hint and Retry-After", async () => {
  await assert.rejects(client("empty").measure(step), (e) =>
    e.status === 402 && e.code === "quota_exhausted" && e.message.includes("top-up"));
  await assert.rejects(client("slow").usage(), (e) => e.retryAfter === 7);
});

test("local checks reject before upload", async () => {
  const secret = path.join(dir, "id_rsa");
  writeFileSync(secret, "secret");
  await assert.rejects(client().convert(secret), /Unsupported input/);
  await assert.rejects(client().convert(step, { to: "fbx" }), /'to' must be/);
  await assert.rejects(new Client({ apiKey: "", baseUrl: url }).convert(step), /No API key/);
  assert.equal(existsSync(path.join(dir, "part.glb.part")), false);
});

test("cli", () => {
  const env = { ...process.env, CADROAM_API_KEY: "good", CADROAM_API_URL: url };
  const cli = path.join(here, "..", "cli.mjs");
  execFileSync("node", [cli, "convert", step, "--to", "obj"], { env, stdio: "pipe" });
  assert.ok(existsSync(path.join(dir, "part.obj")));
  assert.throws(() => execFileSync("node", [cli, "measure", step], { env: { ...env, CADROAM_API_KEY: "empty" }, stdio: "pipe" }));
});
