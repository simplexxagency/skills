import hashlib
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import handoff

def jpeg(p):
    p.write_bytes(b"\xff\xd8\xff\xc0\x00\x11\x08" + struct.pack(">HH", 2400, 3200) + b"\x03" + b"\x00"*9)

def glb(p):
    p.write_bytes(struct.pack("<4sII", b"glTF", 2, 12))

class Handoff(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.package = self.root/"Fab_Package"
        for p in ("Photos", "Video", "Textures"):
            (self.package/p).mkdir(parents=True)
        self.source = self.root/"Original.blend"
        self.source.write_bytes(b"test original")
        self.sha = hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.qa = self.root/"_Work"/"QA"/"Final_QA.md"
        self.qa.parent.mkdir(parents=True)
        self.qa.write_text("Mock fixture evidence; not production geometry QA", encoding="utf-8")
        self.preview = self.root/"_Work"/"Preview.glb"
        glb(self.preview)
        (self.package/"asset.blend").write_bytes(b"BLENDER")
        (self.package/"asset.fbx").write_bytes(b"FBX")
        glb(self.package/"asset.glb")
        for i in range(5):
            jpeg(self.package/"Photos"/f"{i}.jpg")
        (self.package/"Textures"/"Base.png").write_bytes(b"mock texture")
        (self.package/"Video"/"preview.mp4").write_bytes(b"mock footage")
        (self.package/"Fab_Listing.md").write_text("Listing", encoding="utf-8")
        (self.package/"Material_Notes.txt").write_text("Notes",encoding="utf-8")
        self.archive = self.package/"asset.zip"
        self.zip()
        self.mock = patch.object(handoff.preflight, "video_details",return_value={"width":1920,"height":1080,"duration":5.5,"codec":"h264"})
        self.mock.start()

    def tearDown(self):
        self.mock.stop()
        self.tmp.cleanup()

    def zip(self, skip=None):
        with zipfile.ZipFile(self.archive,"w") as z:
            for p in sorted(self.package.rglob("*")):
                if p.is_file() and p not in (self.archive,skip):
                    z.write(p,p.relative_to(self.package).as_posix())

    def record(self, sha=None):
        return handoff.record(self.root,self.source,sha or self.sha,self.preview,self.qa)

    def test_valid_record_reuses_four_uploads(self):
        r=self.record()
        self.assertEqual(r["status"],"PACKAGE_GATE_PASS")
        self.assertEqual(len(r["preflight"]["queue"]),4)
        with patch.object(handoff.preflight,"preflight",side_effect=AssertionError("must not repeat deep preflight")):
            self.assertEqual(handoff.verify(self.root),r)

    def test_original_source_not_changed(self):
        self.record()
        self.source.write_bytes(b"modified original")
        with self.assertRaisesRegex(ValueError,"Source changed"):
            handoff.verify(self.root)

    def test_source_hash_rejected(self):
        with self.assertRaisesRegex(ValueError,"Original source SHA changed"):
            self.record("0"*64)
        self.assertFalse((self.root/handoff.MANIFEST).exists())

    def test_fails_stale_package(self):
        self.record()
        (self.package/"Fab_Listing.md").write_text("Changed listing",encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"Package inventory"):
            handoff.verify(self.root)

    def test_added_photo_invalidates(self):
        self.record()
        jpeg(self.package/"Photos"/"extra.jpg")
        with self.assertRaisesRegex(ValueError,"Package inventory"):
            handoff.verify(self.root)

    def test_omitted_texture_in_zip_refused(self):
        self.zip(skip=self.package/"Textures"/"Base.png")
        with self.assertRaisesRegex(ValueError,"ZIP inventory differs"):
            self.record()

    def test_preview_changed(self):
        self.record()
        self.preview.write_bytes(b"changed preview")
        with self.assertRaisesRegex(ValueError,"preview changed"):
            handoff.verify(self.root)

    def test_four_photos_refused(self):
        (self.package/"Photos"/"0.jpg").unlink()
        self.zip()
        with self.assertRaisesRegex(ValueError,"five JPG"):
            self.record()

    def test_qa_report_change_invalidates_handoff(self):
        self.record()
        self.qa.write_text("Modified QA report",encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"qa_report changed"):
            handoff.verify(self.root)

if __name__ == "__main__":
    unittest.main()
