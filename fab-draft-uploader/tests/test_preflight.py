import struct
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import preflight

def glb(path, size=12):
    with path.open("wb") as f:
        f.write(struct.pack("<4sII",b"glTF",2,size))
        if size>12: f.truncate(size)

def fixture(root):
    (root/"Photos").mkdir()
    (root/"Video").mkdir()
    (root/"asset.blend").write_bytes(b"BLENDER")
    (root/"asset.fbx").write_bytes(b"FBX")
    glb(root/"asset.glb")
    (root/"Fab_Listing.md").write_text("Good listing",encoding="utf-8")
    (root/"Material_Notes.txt").write_text("Good notes",encoding="utf-8")
    (root/"Photos"/"01.png").write_bytes(b"\x89PNG\r\n\x1a\n"+struct.pack(">I",13)+b"IHDR"+struct.pack(">II",1920,1080))
    (root/"Video"/"preview.mp4").write_bytes(b"not decoded; mock ffprobe")
    with zipfile.ZipFile(root/"asset.zip","w") as z:
        for p in sorted(root.rglob("*")):
            if p.is_file() and p.suffix!=".zip":
                z.write(p,p.relative_to(root).as_posix())

class Preflight(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)/"Fab_Package"
        self.root.mkdir()
        fixture(self.root)
        self.preview=Path(self.tmp.name)/"Gallery_Preview.glb"
        glb(self.preview)
        self.probe=patch.object(preflight,"video_details",return_value={"width":1920,"height":1080,"duration":14,"codec":"h264"})
        self.probe.start()
    def tearDown(self):
        self.probe.stop()
        self.tmp.cleanup()
    def check(self,**kwargs):
        return preflight.preflight(self.root,self.preview,**kwargs)
    def test_valid_queue_and_gallery(self):
        r=self.check(deep=True)
        self.assertTrue(r["ok"],r)
        self.assertEqual([x["format"] for x in r["queue"]],["Blender","FBX","GLB","Additional files"])
        self.assertEqual([x["type"] for x in r["gallery"]],["image","video","3d preview (gallery only)"])
    def test_extra_obj_not_queued(self):
        (self.root/"asset.obj").write_text("ignored")
        r=self.check()
        self.assertTrue(r["ok"],r)
        self.assertEqual(len(r["queue"]),4)
        self.assertTrue(any("Excluded" in x for x in r["warnings"]))
    def test_ambiguous_buyer_glb_refused(self):
        glb(self.root/"second.glb")
        self.assertFalse(self.check()["ok"])
    def test_500mb_preview_refused(self):
        glb(self.preview,500_000_000)
        self.assertTrue(any("below 500MB" in x for x in self.check()["errors"]))
    def test_stale_zip_and_encoding(self):
        (self.root/"Fab_Listing.md").write_text("Bad \u00e2\u20ac\u201c",encoding="utf-8")
        r=self.check(deep=True)
        self.assertFalse(r["ok"])
        self.assertTrue(any("encoding" in x for x in r["errors"]))
        self.assertTrue(any("stale" in x for x in r["errors"]))
    def test_unsafe_zip_paths_rejected_without_reading_outside_package(self):
        with zipfile.ZipFile(self.root/"asset.zip","a") as z:
            for name in ("../outside.txt", "C:/outside.txt", "folder/../outside.txt", "_Work/private.txt", "folder\\..\\outside.txt"):
                z.writestr(name, b"not public")
        r=self.check(deep=True)
        self.assertFalse(r["ok"])
        self.assertEqual(sum("unsafe/internal path:" in x for x in r["errors"]),5)
        self.assertFalse(any("no local counterpart" in x for x in r["errors"]))

    def test_missing_preview(self):
        self.assertFalse(preflight.preflight(self.root)["ok"])
        self.assertTrue(preflight.preflight(self.root,package_only=True)["ok"])
    def test_wrong_glb_length(self):
        self.preview.write_bytes(b"glTF"+b"\0"*8)
        self.assertFalse(self.check()["ok"])
    def test_small_photo(self):
        (self.root/"Photos"/"01.png").write_bytes(b"\x89PNG\r\n\x1a\n"+struct.pack(">I",13)+b"IHDR"+struct.pack(">II",1000,1000))
        self.assertFalse(self.check()["ok"])

if __name__=="__main__":
    unittest.main()
