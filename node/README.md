# cadroam (Node.js)

Convert **STEP, IGES, DXF, DWG, ACIS SAT/SAB and Inventor IPT/IAM** files to **GLB, STL or OBJ**, or get measurements (bounding box in mm, volume, surface area, watertightness) with the [CadRoam API](https://cadroam.com/api/). Zero dependencies, Node 20+, TypeScript types included.

**Try it free:** 10 conversions, 30 days, files up to 25 MB, no card: <https://api.cadroam.com/trial>

```sh
npm i cadroam
export CADROAM_API_KEY=crk_live_...
npx cadroam convert part.step --to glb
npx cadroam measure part.step
```

```js
import { Client } from "cadroam";

const client = new Client();                                 // reads CADROAM_API_KEY
const r = await client.convert("bracket.step", { to: "glb" }); // writes bracket.glb
console.log(r.measurements.volume_mm3, r.conversionsRemaining);

const m = await client.measure("housing.igs");               // bbox, volume, area
```

Errors throw `CadroamError` with `status`, `code`, `retryAfter` and a plain-language `hint`. Outputs are never overwritten unless you pass `overwrite: true`; uploads and downloads stream.

`measure` also returns `part_list`: name, size, surface area and volume of each part in an assembly. GLB files keep part names and source colours.

Paid API: **Starter €29/month = 300 conversions**, Pro €99 = 1,500, Scale €299 = 6,000, top-ups €25 = 250 (VAT excluded). Buy at <https://api.cadroam.com/buy>. Failed conversions are not charged.

MIT licensed. Source: <https://github.com/Eutopix-Labs/cadroam-api-clients>
