# cadroam-mcp

<!-- mcp-name: io.github.Eutopix-Labs/cadroam-mcp -->

An [MCP](https://modelcontextprotocol.io) server that lets AI agents (Claude, ChatGPT, Cursor, VS Code and others) **convert and measure CAD files on your computer**: STEP, IGES, DXF, DWG, ACIS SAT/SAB and Inventor IPT/IAM to GLB, STL or OBJ, plus bounding box, volume, surface area and watertightness. Powered by the [CadRoam API](https://cadroam.com/api/).

## Tools

| Tool | What it does | Cost |
|---|---|---|
| `convert_cad_file` | Converts a local file to glb/stl/obj next to it (or to `output_path`) and returns measurements | 1 conversion |
| `measure_cad_file` | Bounding box (mm), volume, area, triangles, watertight | 1 conversion |
| `cadroam_usage` | Plan, remaining conversions, limits | free |

## Setup

Get an API key at <https://api.cadroam.com/buy>, then add the server to your client. Claude Desktop / Cursor style config:

```json
{
  "mcpServers": {
    "cadroam": {
      "command": "uvx",
      "args": ["cadroam-mcp"],
      "env": {
        "CADROAM_API_KEY": "crk_live_...",
        "CADROAM_MCP_ROOTS": "/Users/me/CAD"
      }
    }
  }
}
```

Claude Code: `claude mcp add cadroam -e CADROAM_API_KEY=crk_live_... -- uvx cadroam-mcp`

## Safety

- Only CAD files (by extension) are ever uploaded; anything else is refused locally before any network call.
- Existing files are never overwritten unless the agent passes `overwrite: true`.
- `CADROAM_MCP_ROOTS` (optional, folders separated by `:` on macOS/Linux, `;` on Windows) limits which folders the tools may read and write.
- Files go only to api.cadroam.com over HTTPS and are deleted after conversion.

Paid API: **Starter €29/month = 300 conversions**, Pro €99 = 1,500, Scale €299 = 6,000, top-ups €25 = 250 (VAT excluded). Get a key at <https://api.cadroam.com/buy>. Failed conversions are not charged. Want to check quality first? Try the free web converter at <https://cadroam.com/convert/step-to-stl/>.

MIT licensed. Source: <https://github.com/Eutopix-Labs/cadroam-api-clients>
