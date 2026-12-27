import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("cgtrader_handoff", Path(__file__).resolve().parents[1] / "scripts" / "cgtrader_handoff.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class TestCGTraderHandoff(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        def f(name):
            p = self.root / name
            p.write_bytes(name.encode())
            return str(p)
        source = f("original.blend")
        self.spec = {"source": source, "source_sha256": gate.fingerprint(source)["sha256"],
                     "base": [f("asset." + ext) for ext in ("blend", "fbx", "glb", "zip")],
                     "extra": [f("extra." + ext) for ext in ("obj", "zip", "usdz", "abc", "stl")],
                     "photos": [f(f"{i:02}.jpg") for i in range(20)],
                     "fab_handoff": f("fab.json"), "qa_report": f("qa.md"),
                     "listing": f("listing.md"), "video": f("video.mp4")}

    def tearDown(self):
        self.tmp.cleanup()

    def test_full_queue(self):
        m = gate.record(self.spec)
        self.assertEqual(m["buyer_file_count"], 9)
        self.assertEqual(len(m["format_types"]), 7)
        self.assertEqual(gate.verify(m), m)

    def test_modified_asset(self):
        m = gate.record(self.spec)
        Path(self.spec["extra"][0]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Stale extra"):
            gate.verify(m)

    def test_duplicate_photo_content(self):
        Path(self.spec["photos"][1]).write_bytes(Path(self.spec["photos"][0]).read_bytes())
        with self.assertRaisesRegex(ValueError, "Duplicate gallery"):
            gate.record(self.spec)

    def test_source_change(self):
        Path(self.spec["source"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Original source changed"):
            gate.record(self.spec)

    def test_fab_scope(self):
        self.spec["base"].append(self.spec["extra"][0])
        with self.assertRaisesRegex(ValueError, "exactly"):
            gate.record(self.spec)

    def test_suitable_formats_only(self):
        self.spec["extra"] = []
        self.assertEqual(gate.record(self.spec)["buyer_file_count"], 4)

    def test_stale_fab_handoff(self):
        m = gate.record(self.spec)
        Path(self.spec["fab_handoff"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Stale fab_handoff"):
            gate.verify(m)


if __name__ == "__main__":
    unittest.main()
