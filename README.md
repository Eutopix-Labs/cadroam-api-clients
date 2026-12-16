# CadRoam API clients

Official clients for the [CadRoam CAD conversion API](https://cadroam.com/api/): STEP, IGES, DXF, DWG, ACIS SAT/SAB and Inventor IPT/IAM to GLB, STL, OBJ or measurements.

| Folder | Package | Install |
|---|---|---|
| [python/](python/) | `cadroam` on PyPI | `pip install cadroam` |
| [node/](node/) | `cadroam` on npm | `npm i cadroam` |
| [mcp/](mcp/) | `cadroam-mcp` on PyPI (MCP server for AI agents) | `uvx cadroam-mcp` |
| [n8n/](n8n/) | `n8n-nodes-cadroam` (n8n community node, not yet published) | n8n > Community Nodes |

OpenAPI 3.1 spec: [openapi/openapi.yaml](openapi/openapi.yaml). Directory listings: [LISTINGS.md](LISTINGS.md).

## Try it free

Get a free trial key (10 conversions, 30 days, files up to 25 MB, no card) at **https://api.cadroam.com/trial**, then:

```sh
curl -X POST "https://api.cadroam.com/v1/convert?to=stl&filename=part.step" \
  -H "Authorization: Bearer crk_live_..." --data-binary @part.step -o part.stl
```

Docs: https://cadroam.com/api/

## MCP server listing

[![Eutopix-Labs/cadroam-api-clients MCP server](https://glama.ai/mcp/servers/Eutopix-Labs/cadroam-api-clients/badges/score.svg)](https://glama.ai/mcp/servers/Eutopix-Labs/cadroam-api-clients)

Browse the tools and quality score on [Glama](https://glama.ai/mcp/servers/Eutopix-Labs/cadroam-api-clients), or try the server in the [MCP Inspector](https://glama.ai/mcp/inspector). Also in the official MCP registry as `io.github.Eutopix-Labs/cadroam-mcp`.

## Tests

Tests run against a local fake API (no key needed):

```sh
python3 -m unittest discover -s python/tests
(cd node && npm test)
uv run --no-project --with "mcp>=1.2" python -m unittest discover -s mcp/tests
```

MIT licensed.
