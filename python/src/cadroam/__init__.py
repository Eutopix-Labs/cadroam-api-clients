"""CadRoam API client: convert STEP, IGES, DXF, DWG, ACIS and Inventor files to
GLB, STL, OBJ or measurements (bounding box, volume, surface area, watertightness).

    import cadroam
    client = cadroam.Client()            # reads CADROAM_API_KEY
    result = client.convert("part.step", to="glb", output="part.glb")
    print(result.measurements["volume_mm3"], result.conversions_remaining)

Every conversion uses one conversion from your plan or top-up credits.
Free trial key: https://api.cadroam.com/trial. Docs: https://cadroam.com/api/.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Union

__version__ = "0.1.1"
__all__ = ["Client", "CadroamError", "ConversionResult", "INPUT_EXTENSIONS", "OUTPUT_FORMATS"]

DEFAULT_BASE_URL = "https://api.cadroam.com"
INPUT_EXTENSIONS = ("step", "stp", "p21", "iges", "igs", "dxf", "dwg", "sat", "sab", "ipt", "iam")
OUTPUT_FORMATS = ("glb", "stl", "obj", "json")
_CHUNK = 1 << 20

HINTS = {
    401: "Missing or invalid API key. Set CADROAM_API_KEY (free trial key: https://api.cadroam.com/trial).",
    402: "No conversions left this period. Upgrade or add a top-up at https://api.cadroam.com/dashboard.",
    408: "The upload stalled or was too slow (needs about 64 KB/s). Not charged.",
    413: "The file is larger than your plan allows (Starter 50 MB, Pro 100 MB, Scale 130 MB).",
    415: "Not a supported CAD file, or the content does not match the file name.",
    422: "The file could not be converted (no geometry, too complex, or over the time limit). Not charged.",
    429: "Rate limit or too many conversions at once. Wait and retry.",
    503: "The converter is busy. Retry after the Retry-After delay. Not charged.",
}

PathLike = Union[str, "os.PathLike[str]"]


class CadroamError(Exception):
    """An API or input error. `status` is the HTTP status (0 for local errors)."""

    def __init__(self, message: str, status: int = 0, code: str = "", retry_after: Optional[int] = None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.retry_after = retry_after
        self.hint = HINTS.get(status, "")

    def __str__(self) -> str:
        base = super().__str__()
        return f"{base} ({self.hint})" if self.hint and self.hint not in base else base


@dataclass
class ConversionResult:
    """`output` is the written path (None for to="json"); `measurements` is always set."""

    format: str
    measurements: Dict[str, Any]
    output: Optional[str] = None
    bytes_written: int = 0
    conversions_remaining: Optional[int] = None
    conversion_ms: Optional[int] = None
    headers: Dict[str, str] = field(default_factory=dict, repr=False)


def _int(value: Optional[str]) -> Optional[int]:
    try:
        return int(value) if value is not None else None
    except ValueError:
        return None


class Client:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, timeout: float = 330.0):
        self.api_key = api_key or os.environ.get("CADROAM_API_KEY", "")
        self.base_url = (base_url or os.environ.get("CADROAM_API_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout

    # -- public -----------------------------------------------------------
    def convert(self, path: PathLike, to: str = "glb", output: Optional[PathLike] = None,
                overwrite: bool = False) -> ConversionResult:
        """Convert a CAD file. Writes `output` (default: input name with the new
        extension) unless to="json", which returns measurements only."""
        self._require_key()
        to = to.lower()
        if to not in OUTPUT_FORMATS:
            raise CadroamError(f"'to' must be one of {', '.join(OUTPUT_FORMATS)}")
        path = os.fspath(path)
        name = os.path.basename(path)
        ext = os.path.splitext(name)[1].lstrip(".").lower()
        if ext not in INPUT_EXTENSIONS:
            raise CadroamError(f"Unsupported input '{name}'. Supported: {', '.join(INPUT_EXTENSIONS)}")
        out_path = None
        if to != "json":
            out_path = os.fspath(output) if output else os.path.splitext(path)[0] + "." + to
            if not overwrite and os.path.exists(out_path):
                raise CadroamError(f"{out_path} already exists (pass overwrite=True)")
        try:
            size = os.path.getsize(path)
            source = open(path, "rb")
        except OSError as exc:
            raise CadroamError(f"Cannot read {path}: {exc}") from exc
        query = urllib.parse.urlencode({"to": to, "filename": name})
        with source:
            req = self._request("POST", f"/v1/convert?{query}", data=source,
                                headers={"Content-Type": "application/octet-stream", "Content-Length": str(size)})
            with self._open(req) as resp:
                headers = {k: v for k, v in resp.headers.items()}
                remaining = _int(resp.headers.get("X-Conversions-Remaining"))
                ms = _int(resp.headers.get("X-Conversion-Ms"))
                if to == "json":
                    measurements = json.loads(resp.read())
                    return ConversionResult(to, measurements, None, 0, remaining, ms, headers)
                measurements = json.loads(resp.headers.get("X-Measurements") or "{}")
                written = 0
                tmp = out_path + ".part"
                try:
                    with open(tmp, "wb") as f:
                        while True:
                            chunk = resp.read(_CHUNK)
                            if not chunk:
                                break
                            f.write(chunk)
                            written += len(chunk)
                    os.replace(tmp, out_path)
                except BaseException:
                    if os.path.exists(tmp):
                        os.remove(tmp)
                    raise
        return ConversionResult(to, measurements, out_path, written, remaining, ms, headers)

    def measure(self, path: PathLike) -> Dict[str, Any]:
        """Bounding box (mm), volume, surface area, triangle count and watertightness.
        Uses one conversion."""
        return self.convert(path, to="json").measurements

    def usage(self) -> Dict[str, Any]:
        """Plan, remaining conversions, top-up credits and limits. Free."""
        with self._open(self._request("GET", "/v1/usage")) as resp:
            return json.loads(resp.read())

    # -- internals --------------------------------------------------------
    def _require_key(self) -> None:
        if not self.api_key:
            raise CadroamError("No API key. Set CADROAM_API_KEY or pass api_key=.", 401, "unauthorized")

    def _request(self, method: str, path: str, data: Any = None, headers: Optional[Dict[str, str]] = None):
        self._require_key()
        h = {"Authorization": f"Bearer {self.api_key}", "User-Agent": f"cadroam-python/{__version__}"}
        h.update(headers or {})
        return urllib.request.Request(self.base_url + path, data=data, method=method, headers=h)

    def _open(self, req):
        try:
            return urllib.request.urlopen(req, timeout=self.timeout)
        except urllib.error.HTTPError as exc:
            code, message = "", exc.reason
            try:
                err = json.loads(exc.read())["error"]
                code, message = err.get("code", ""), err.get("message", message)
            except (ValueError, KeyError, TypeError):
                pass
            raise CadroamError(f"HTTP {exc.code} {code}: {message}".replace(" : ", ": "), exc.code, code,
                               _int(exc.headers.get("Retry-After"))) from None
        except urllib.error.URLError as exc:
            raise CadroamError(f"Network error: {exc.reason}") from None
