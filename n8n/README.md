# n8n-nodes-cadroam

[n8n](https://n8n.io) community node for the [CadRoam CAD conversion API](https://cadroam.com/api/). Convert STEP, IGES, DXF, DWG, ACIS SAT/SAB and Inventor IPT files to GLB, STL or OBJ, or get bounding box, volume, surface area and watertightness as JSON.

## Install

In n8n: Settings > Community Nodes > Install > `n8n-nodes-cadroam`.

## Credentials

Create a **CadRoam API** credential with your API key (`crk_live_...`). No key yet? Get a free trial key (10 conversions, 30 days, no card) at https://api.cadroam.com/trial.

## Operations

- **Convert**: reads a CAD file from a binary property of the incoming item and writes the converted file to a binary property. Choose GLB, STL or OBJ, or JSON for measurements only. Output includes `conversionsRemaining`.
- **Get Usage**: returns plan, monthly quota, conversions used and remaining.

Typical workflow: Google Drive / Dropbox / Webhook (CAD file) > CadRoam (Convert to STL) > upload or email the result.

## Support

support@cadroam.com. MIT licensed.
