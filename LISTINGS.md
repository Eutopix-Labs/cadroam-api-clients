# Directory listings: status and ready-to-paste copy

Contact for every listing: support@cadroam.com. Logo (512 px PNG, real asset): https://cadroam.com/cadroam-icon-v2.png (192 px: https://cadroam.com/cadroam-icon-v2-192.png).
OpenAPI spec: `openapi/openapi.yaml` in this repo (https://raw.githubusercontent.com/Eutopix-Labs/cadroam-api-clients/main/openapi/openapi.yaml). The API serves the same document at https://api.cadroam.com/openapi.json from the next deploy (redirects to the docs until then).

## Status (16 Dec 2026)

| Directory | State |
|---|---|
| Official MCP registry | Live: `io.github.Eutopix-Labs/cadroam-mcp` v0.1.0 (verified through the registry search API) |
| Glama | Live: https://glama.ai/mcp/servers/Eutopix-Labs/cadroam-api-clients |
| mcp.so | Submitted as GitHub issue https://github.com/chatmcp/mcpso/issues/9969 (their submission route; not listed before) |
| PulseMCP | Not checkable from here (Cloudflare blocks scripted access to pulsemcp.com). It ingests the official MCP registry on its own; if the server is missing from https://www.pulsemcp.com/servers?q=cadroam in a few days, use the form at https://www.pulsemcp.com/submit |
| awesome-mcp-servers | Draft below; Glama listing exists, README needs the Glama badge (added in this PR) before the PR |
| n8n community node | Built and linted in `n8n/`; publish steps in `n8n/PUBLISH.md` (owner passkey) |
| APIs.guru | Owner action: web form only (their CONTRIBUTING says add via https://apis.guru/add-api/, not PRs) |
| public-apis | Not submitted: see below |
| RapidAPI, Apify, Postman | Need an account: copy below |

## Shared copy

- Name: CadRoam CAD Conversion API
- Tagline (<=80): Convert STEP, DWG, DXF and IGES to GLB, STL or OBJ with one HTTP call.
- Short description (<=200): REST API that converts STEP, IGES, DXF, DWG, ACIS SAT/SAB and Inventor IPT files to GLB, STL or OBJ, or returns bounding box, volume and surface area as JSON.
- Description: POST the raw CAD file to `/v1/convert?to=glb|stl|obj|json` with a Bearer key and get the converted mesh back, or a JSON report with bounding box (mm), volume, surface area, triangle count and watertightness, for the whole file and for each named part. GLB files keep part names and source colours. Built for 3D print quoting, web viewers, manufacturing quote tools and automation (n8n, Make, Zapier via HTTP). Inputs: STEP, IGES, DXF, DWG, SAT, SAB, IPT/IAM. Failed conversions are not charged. Free trial key: 10 conversions, 30 days, 25 MB, no card, at https://api.cadroam.com/trial.
- Tags: cad, step, dwg, dxf, iges, stl, glb, obj, 3d, file conversion, manufacturing, 3d printing, mcp
- Category: Data / Tools / Developer Tools (RapidAPI: "Tools"; Postman: "Developer Productivity"; Apify: "Developer tools")
- Links: docs https://cadroam.com/api/ · site https://cadroam.com · repo https://github.com/Eutopix-Labs/cadroam-api-clients · PyPI `cadroam`, `cadroam-mcp` · npm `cadroam`
- Example:

```sh
curl -X POST "https://api.cadroam.com/v1/convert?to=stl&filename=part.step" \
  -H "Authorization: Bearer crk_live_..." --data-binary @part.step -o part.stl
```

## RapidAPI (needs account + provider terms)

Import `openapi/openapi.yaml` (Add API > Import OpenAPI). Base URL https://api.cadroam.com. RapidAPI will want its own gateway key header; tell the owner that proxying means the Bearer key has to be issued per subscriber, so start with a free "Basic" plan that links to https://api.cadroam.com/trial instead of proxying.

## Apify Store (needs account)

Idea: an Actor "CAD File Converter (STEP, DWG, DXF to GLB/STL/OBJ)". Input: file URL(s) or key-value-store file, output format, API key (secret input). Output: converted file in the key-value store plus a dataset row with measurements. Reuse the Node client (`cadroam` on npm). Title: "CAD File Converter: STEP, DWG, DXF to STL, GLB, OBJ". Description: use "Description" above.

## Postman public workspace (needs account)

Workspace "CadRoam CAD Conversion API" (public). Import `openapi/openapi.yaml`, set collection variable `apiKey`, authorisation type Bearer `{{apiKey}}`. Add a body sample using a binary file for /v1/convert. Publish with the Run in Postman button; add the button link to https://cadroam.com/api/.

## APIs.guru (owner, web form)

Form: https://apis.guru/add-api/. Spec URL: the raw GitHub URL of `openapi/openapi.yaml` after this PR is merged. Criteria (public, persistent, useful) are met. Do not open PRs against their repo.

## public-apis (not submitted)

Their rules: free access or at least a free tier, and PRs that look like marketing for paid products are rejected. CadRoam is paid with a 10-conversion trial key, which is a thin free tier, so it likely reads as marketing. Entry if the owner wants to try anyway (Development or Documents & Productivity section, alphabetical):

```
| [CadRoam](https://cadroam.com/api/) | Convert STEP, IGES, DXF and DWG CAD files to GLB, STL and OBJ | `apiKey` | Yes | Yes | [Postman collection](ADD_AFTER_POSTMAN_PUBLISH) |
```

(CORS: the server allows browser calls to /v1/convert and /v1/usage.) Their format needs a Postman collection link, so do the Postman step first.

## awesome-mcp-servers (draft; PR after this repo PR is merged)

Fork punkpeye/awesome-mcp-servers, add under "Art & Culture" (where the other CAD/3D servers such as mesh2cad sit), alphabetical:

```
- [Eutopix-Labs/cadroam-api-clients](https://github.com/Eutopix-Labs/cadroam-api-clients) [![Eutopix-Labs/cadroam-api-clients MCP server](https://glama.ai/mcp/servers/Eutopix-Labs/cadroam-api-clients/badges/score.svg)](https://glama.ai/mcp/servers/Eutopix-Labs/cadroam-api-clients) 🐍 ☁️ 🍎 🪟 🐧 - Convert and measure STEP, IGES, DXF, DWG, SAT and Inventor files (GLB, STL, OBJ, bounding box, volume, area) through the CadRoam API.
```

Title: `Add CadRoam CAD converter`. Body: link to the Glama listing and note that the README carries the Glama badge/backlink (required by their CONTRIBUTING).
