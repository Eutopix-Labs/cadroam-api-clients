"""Tiny stand-in for api.cadroam.com used by the tests (python and node)."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

MEAS = {"triangles": 12, "volume_mm3": 1000.0, "watertight": True,
        "bbox_mm": {"min": [0, 0, 0], "max": [10, 10, 10], "size": [10, 10, 10]},
        "part_list": [{"name": f"Part {i}", "volume_mm3": 1.0} for i in range(60)]}
MESH = b"glTF-fake-mesh-bytes" * 1000


class Handler(BaseHTTPRequestHandler):
    log_message = lambda *a: None  # noqa: E731
    seen = []

    def _json(self, status, obj, headers=None):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _auth(self):
        key = self.headers.get("Authorization", "")
        if key == "Bearer empty":
            self._json(402, {"error": {"code": "quota_exhausted", "message": "No conversions left."}})
            return False
        if key != "Bearer good":
            self._json(401, {"error": {"code": "unauthorized", "message": "Missing or invalid API key."}},
                       {"Retry-After": "7"} if key == "Bearer slow" else None)
            return False
        return True

    def do_GET(self):
        if self._auth():
            self._json(200, {"plan": "starter", "remaining": 299, "monthly_quota": 300})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        data = self.rfile.read(n)
        q = parse_qs(urlparse(self.path).query)
        Handler.seen.append({"bytes": len(data), "query": q})
        if not self._auth():
            return
        if q["to"][0] == "json":
            return self._json(200, MEAS, {"X-Conversions-Remaining": "299"})
        self.send_response(200)
        self.send_header("Content-Type", "model/gltf-binary")
        self.send_header("Content-Length", str(len(MESH)))
        self.send_header("X-Measurements", json.dumps(MEAS))
        self.send_header("X-Conversions-Remaining", "298")
        self.send_header("X-Conversion-Ms", "42")
        self.end_headers()
        self.wfile.write(MESH)


def start():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


if __name__ == "__main__":
    import sys
    srv, url = start()
    print(url, flush=True)
    sys.stdin.read()  # run until the parent closes stdin
