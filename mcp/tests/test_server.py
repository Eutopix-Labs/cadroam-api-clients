"""End-to-end: start the MCP server over stdio against the fake API and call each tool."""
import asyncio
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "python", "tests"))
import fake_api  # noqa: E402
from mcp import ClientSession, StdioServerParameters  # noqa: E402
from mcp.client.stdio import stdio_client  # noqa: E402


def is_error(res):
    return getattr(res, "is_error", getattr(res, "isError", None))


class McpTests(unittest.TestCase):
    def test_tools(self):
        srv, url = fake_api.start()
        d = tempfile.mkdtemp()
        allowed = os.path.join(d, "allowed")
        os.mkdir(allowed)
        step = os.path.join(allowed, "part.step")
        open(step, "wb").write(b"ISO-10303-21;" + b"x" * 100)
        outside = os.path.join(d, "outside.step")
        open(outside, "wb").write(b"ISO-10303-21;")
        env = {**os.environ, "CADROAM_API_KEY": "good", "CADROAM_API_URL": url, "CADROAM_MCP_ROOTS": allowed,
               "PYTHONPATH": os.pathsep.join([os.path.join(ROOT, "mcp", "src"), os.path.join(ROOT, "python", "src")])}
        params = StdioServerParameters(command=sys.executable, args=["-m", "cadroam_mcp.server"], env=env)

        async def run():
            async with stdio_client(params) as (r, w):
                async with ClientSession(r, w) as s:
                    await s.initialize()
                    names = {t.name for t in (await s.list_tools()).tools}
                    self.assertEqual(names, {"convert_cad_file", "measure_cad_file", "cadroam_usage"})
                    res = await s.call_tool("convert_cad_file", {"input_path": step, "to": "stl"})
                    self.assertFalse(is_error(res), res.content)
                    out = json.loads(res.content[0].text)
                    self.assertEqual(out["output_path"], os.path.realpath(os.path.join(allowed, "part.stl")))
                    self.assertEqual(out["conversions_remaining"], 298)
                    res = await s.call_tool("measure_cad_file", {"input_path": step})
                    measured = json.loads(res.content[0].text)
                    self.assertEqual(measured["volume_mm3"], 1000.0)
                    self.assertEqual((len(measured["part_list"]), measured["part_list_truncated"]), (50, True))
                    res = await s.call_tool("cadroam_usage", {})
                    self.assertEqual(json.loads(res.content[0].text)["remaining"], 299)
                    before = len(fake_api.Handler.seen)
                    for args in ({"input_path": outside},
                                 {"input_path": step, "output_path": os.path.join(d, "x.glb")},
                                 {"input_path": step, "to": "stl"}):  # exists, no overwrite
                        res = await s.call_tool("convert_cad_file", args)
                        self.assertTrue(is_error(res), args)
                    self.assertEqual(len(fake_api.Handler.seen), before)

        try:
            asyncio.run(run())
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()
