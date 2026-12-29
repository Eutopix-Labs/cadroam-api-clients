# cadroam (Python)

Convert **STEP, IGES, DXF, DWG, ACIS SAT/SAB and Inventor IPT/IAM** files to **GLB, STL or OBJ**, or get measurements (bounding box in mm, volume, surface area, watertightness) with the [CadRoam API](https://cadroam.com/api/). No dependencies, Python 3.9+.

**Try it free:** 10 conversions, 30 days, files up to 25 MB, no card: <https://api.cadroam.com/trial>

```sh
pip install cadroam
export CADROAM_API_KEY=crk_live_...
cadroam convert part.step --to glb      # writes part.glb, prints measurements
cadroam measure part.step               # volume, bbox, area (one conversion)
cadroam usage                           # plan and remaining conversions (free)
```

```python
import cadroam

client = cadroam.Client()                       # reads CADROAM_API_KEY
r = client.convert("bracket.step", to="stl")    # writes bracket.stl
print(r.measurements["volume_mm3"], r.measurements["bbox_mm"]["size"])
print(r.conversions_remaining)

m = client.measure("housing.igs")               # e.g. for an instant 3D-print quote
```

Errors raise `cadroam.CadroamError` with `status`, `code`, `retry_after` and a plain-language `hint`. Outputs are never overwritten unless you pass `overwrite=True`; files are streamed, so large models don't load into memory.

`measure` also returns `part_list`: name, size, surface area and volume of each part in an assembly. GLB files keep part names and source colours.

Paid API: **Starter €29/month = 300 conversions**, Pro €99 = 1,500, Scale €299 = 6,000, top-ups €25 = 250 (VAT excluded). Buy at <https://api.cadroam.com/buy>. Failed conversions are not charged.

MIT licensed. Source: <https://github.com/Eutopix-Labs/cadroam-api-clients>
