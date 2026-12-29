"""CadRoam MCP server: lets AI agents convert and measure CAD files on this machine.

Tools work on local file paths. Each conversion or measurement uses one conversion
from the CadRoam plan of CADROAM_API_KEY; checking usage is free.

Safety: only CAD extensions are ever uploaded (STEP, IGES, DXF, DWG, SAT/SAB,
IPT/IAM), outputs never overwrite existing files unless asked, and
CADROAM_MCP_ROOTS (directories separated by the OS path separator) limits which
folders the tools may read and write.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

try:  # MCP Python SDK 2.x
    from mcp.server.mcpserver import MCPServer as _Server
    from mcp.server.mcpserver.exceptions import ToolError
except ImportError:  # 1.x
    from mcp.server.fastmcp import FastMCP as _Server
    from mcp.server.fastmcp.exceptions import ToolError

import cadroam

mcp = _Server("cadroam")


def _roots() -> List[str]:
    raw = os.environ.get("CADROAM_MCP_ROOTS", "")
    return [os.path.realpath(os.path.expanduser(p)) for p in raw.split(os.pathsep) if p.strip()]


def _checked(path: str, label: str) -> str:
    real = os.path.realpath(os.path.expanduser(path))
    roots = _roots()
    if roots and not any(real == r or real.startswith(r + os.sep) for r in roots):
        raise ToolError(f"{label} {path} is outside the allowed folders (CADROAM_MCP_ROOTS).")
    return real


def _client() -> cadroam.Client:
    client = cadroam.Client()
    if not client.api_key:
        raise ToolError("CADROAM_API_KEY is not set. Get a free trial key at https://api.cadroam.com/trial "
                         "and add it to this MCP server's environment.")
    return client


def _call(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except cadroam.CadroamError as exc:
        # Surface the API's message and hint to the agent as a tool error.
        raise ToolError(str(exc)) from None


@mcp.tool()
def convert_cad_file(input_path: str, to: str = "glb", output_path: Optional[str] = None,
                     overwrite: bool = False) -> Dict[str, Any]:
    """Convert a local CAD file (STEP/STP, IGES/IGS, DXF, DWG, ACIS SAT/SAB, Inventor IPT/IAM)
    to a mesh: glb (glTF binary, for web viewers), stl (3D printing) or obj.
    Writes the output next to the input unless output_path is given, and returns the output
    path plus measurements (bounding box in mm, volume, surface area, watertightness).
    Uses one conversion from the CadRoam plan."""
    to = to.lower()
    if to not in ("glb", "stl", "obj"):
        raise ToolError("'to' must be glb, stl or obj (use measure_cad_file for measurements only).")
    src = _checked(input_path, "Input")
    out = _checked(output_path, "Output") if output_path else None
    if out is None and _roots():
        _checked(os.path.splitext(src)[0] + "." + to, "Output")
    r = _call(_client().convert, src, to=to, output=out, overwrite=overwrite)
    return {"output_path": r.output, "bytes": r.bytes_written, "measurements": r.measurements,
            "conversions_remaining": r.conversions_remaining}


@mcp.tool()
def measure_cad_file(input_path: str, max_parts: int = 50) -> Dict[str, Any]:
    """Measure a local CAD file (STEP, IGES, DXF, DWG, SAT/SAB, IPT/IAM) without writing a mesh:
    bounding box and size in mm, volume (mm3), surface area (mm2), triangle and part counts,
    and whether the solid is watertight. Useful for quoting 3D printing or machining.
    For assemblies, part_list has the name, size, area and volume of the first max_parts parts.
    Uses one conversion from the CadRoam plan."""
    result = _call(_client().measure, _checked(input_path, "Input"))
    # A large assembly has up to 1,000 entries: keep the agent's context small.
    listed = result.get("part_list")
    if isinstance(listed, list) and len(listed) > max(max_parts, 0):
        result = {**result, "part_list": listed[:max(max_parts, 0)], "part_list_truncated": True}
    return result


@mcp.tool()
def cadroam_usage() -> Dict[str, Any]:
    """Show the CadRoam plan, conversions remaining this period, top-up credits and the
    file size and time limits. Free."""
    return _call(_client().usage)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
