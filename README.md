# CadRoam API clients

Official clients for the [CadRoam CAD conversion API](https://cadroam.com/api/): STEP, IGES, DXF, DWG, ACIS SAT/SAB and Inventor IPT/IAM to GLB, STL, OBJ or measurements.

| Folder | Package | Install |
|---|---|---|
| [python/](python/) | `cadroam` on PyPI | `pip install cadroam` |
| [node/](node/) | `cadroam` on npm | `npm i cadroam` |
| [mcp/](mcp/) | `cadroam-mcp` on PyPI (MCP server for AI agents) | `uvx cadroam-mcp` |

Tests run against a local fake API (no key needed):

```sh
python3 -m unittest discover -s python/tests
(cd node && npm test)
uv run --no-project --with "mcp>=1.2" python -m unittest discover -s mcp/tests
```

MIT licensed.
