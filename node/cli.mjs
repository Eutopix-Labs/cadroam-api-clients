#!/usr/bin/env node
// cadroam convert part.step --to stl | cadroam measure part.step | cadroam usage
import { parseArgs } from "node:util";
import { Client, CadroamError, OUTPUT_FORMATS, VERSION } from "./index.mjs";

const USAGE = `Usage:
  cadroam convert <file> [--to glb|stl|obj|json] [-o output] [--force]
  cadroam measure <file>     (uses one conversion)
  cadroam usage
Needs CADROAM_API_KEY (https://cadroam.com/api/).`;

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    to: { type: "string", default: "glb" },
    output: { type: "string", short: "o" },
    force: { type: "boolean", short: "f", default: false },
    version: { type: "boolean" },
    help: { type: "boolean", short: "h" },
  },
});

if (values.version) {
  console.log(`cadroam ${VERSION}`);
  process.exit(0);
}
const [cmd, file] = positionals;
if (values.help || !cmd || (cmd !== "usage" && !file) || !OUTPUT_FORMATS.includes(values.to)) {
  console.error(USAGE);
  process.exit(values.help ? 0 : 2);
}

const client = new Client();
try {
  if (cmd === "usage") console.log(JSON.stringify(await client.usage(), null, 2));
  else if (cmd === "measure") console.log(JSON.stringify(await client.measure(file), null, 2));
  else if (cmd === "convert") {
    const r = await client.convert(file, { to: values.to, output: values.output, overwrite: values.force });
    if (r.output) console.error(`Wrote ${r.output} (${r.bytesWritten.toLocaleString()} bytes)`);
    console.log(JSON.stringify(r.measurements, null, 2));
    if (r.conversionsRemaining != null) console.error(`Conversions remaining: ${r.conversionsRemaining}`);
  } else {
    console.error(USAGE);
    process.exit(2);
  }
} catch (err) {
  if (!(err instanceof CadroamError)) throw err;
  console.error(`cadroam: ${err.message}`);
  if (err.retryAfter) console.error(`Retry after ${err.retryAfter} s`);
  process.exit(1);
}
