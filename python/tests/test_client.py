import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))
import cadroam  # noqa: E402
from cadroam import cli  # noqa: E402
import fake_api  # noqa: E402


class ClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv, cls.url = fake_api.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.step = os.path.join(self.dir, "part.step")
        with open(self.step, "wb") as f:
            f.write(b"ISO-10303-21;" + b"x" * 5000)

    def client(self, key="good"):
        return cadroam.Client(api_key=key, base_url=self.url)

    def test_convert_writes_mesh_and_reads_headers(self):
        r = self.client().convert(self.step, to="glb")
        self.assertEqual(r.output, os.path.join(self.dir, "part.glb"))
        self.assertEqual(open(r.output, "rb").read(), fake_api.MESH)
        self.assertEqual(r.bytes_written, len(fake_api.MESH))
        self.assertEqual(r.measurements["volume_mm3"], 1000.0)
        self.assertEqual((r.conversions_remaining, r.conversion_ms), (298, 42))
        last = fake_api.Handler.seen[-1]
        self.assertEqual(last["bytes"], 5013)  # streamed whole file
        self.assertEqual(last["query"]["filename"], ["part.step"])

    def test_refuses_overwrite(self):
        self.client().convert(self.step, to="stl")
        with self.assertRaises(cadroam.CadroamError):
            self.client().convert(self.step, to="stl")
        self.client().convert(self.step, to="stl", overwrite=True)

    def test_measure_and_usage(self):
        self.assertTrue(self.client().measure(self.step)["watertight"])
        self.assertEqual(self.client().usage()["remaining"], 299)

    def test_errors_carry_status_code_and_hint(self):
        with self.assertRaises(cadroam.CadroamError) as ctx:
            self.client("empty").measure(self.step)
        e = ctx.exception
        self.assertEqual((e.status, e.code), (402, "quota_exhausted"))
        self.assertIn("top-up", str(e))
        with self.assertRaises(cadroam.CadroamError) as ctx:
            self.client("slow").usage()
        self.assertEqual(ctx.exception.retry_after, 7)

    def test_local_validation_never_uploads(self):
        before = len(fake_api.Handler.seen)
        secret = os.path.join(self.dir, "id_rsa")
        open(secret, "w").write("secret")
        for bad in (lambda: self.client().convert(secret),
                    lambda: self.client().convert(self.step, to="fbx"),
                    lambda: cadroam.Client(api_key="", base_url=self.url).convert(self.step)):
            with self.assertRaises(cadroam.CadroamError):
                bad()
        self.assertEqual(len(fake_api.Handler.seen), before)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "part.glb.part")))

    def test_cli(self):
        os.environ.update(CADROAM_API_KEY="good", CADROAM_API_URL=self.url)
        try:
            self.assertEqual(cli.main(["convert", self.step, "--to", "obj"]), 0)
            self.assertTrue(os.path.exists(os.path.join(self.dir, "part.obj")))
            self.assertEqual(cli.main(["convert", self.step, "--to", "obj"]), 1)
            os.environ["CADROAM_API_KEY"] = "empty"
            self.assertEqual(cli.main(["measure", self.step]), 1)
        finally:
            os.environ.pop("CADROAM_API_KEY"); os.environ.pop("CADROAM_API_URL")


if __name__ == "__main__":
    unittest.main()
