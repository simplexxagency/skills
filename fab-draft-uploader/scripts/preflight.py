"""Read-only Fab package and upload-queue preflight. No network/browser writes."""
import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath, PureWindowsPath

BUYER_LIMIT = 6_000_000_000
PHOTO_LIMIT = 3_000_000
GALLERY_LIMIT = 25_000_000
PREVIEW_LIMIT = 500_000_000
PREVIEW_TARGET = 490_000_000
VIDEO_LIMIT = 300_000_000
ORDER = (("Blender", ".blend"), ("FBX", ".fbx"), ("GLB", ".glb"), ("Additional files", ".zip"))
DOCS = ("Fab_Listing.md", "Material_Notes.txt")
MOJIBAKE = ("\u00e2\u20ac", "\u00c3\u2014", "\u00e2\u2020")

def record(path):
    return {"path": str(path.resolve()), "bytes": path.stat().st_size,
            "mtime_ns": path.stat().st_mtime_ns}

def sha_stream(handle):
    digest = hashlib.sha256()
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest()

def validate_glb(p):
    with p.open("rb") as f:
        hdr = f.read(12)
    if len(hdr) != 12:
        raise ValueError("Truncated GLB")
    magic, version, size = struct.unpack("<4sII", hdr)
    if magic != b"glTF" or version != 2 or size != p.stat().st_size:
        raise ValueError("Invalid GLB 2 header/length")

def dimensions(p):
    with p.open("rb") as f:
        hdr = f.read(24)
        if hdr[:8] == b"\x89PNG\r\n\x1a\n" and hdr[12:16] == b"IHDR":
            return struct.unpack(">II", hdr[16:24])
        if hdr[:2] != b"\xff\xd8":
            raise ValueError("Not JPEG or PNG")
        f.seek(2)
        sof = {0xC0,0xC1,0xC2,0xC3,0xC5,0xC6,0xC7,0xC9,0xCA,0xCB,0xCD,0xCE,0xCF}
        while True:
            marker = f.read(1)
            if not marker:
                break
            if marker != b"\xff":
                continue
            code = f.read(1)
            if code in (b"\xff", b"\x00"):
                continue
            if code in (b"\xd9", b"\xda"):
                break
            if not code or code[0] in (0x01, *range(0xD0,0xD8)):
                continue
            raw = f.read(2)
            if len(raw) != 2:
                break
            n = struct.unpack(">H", raw)[0]
            if n < 2:
                break
            if code[0] in sof:
                data = f.read(5)
                if len(data) == 5:
                    height, width = struct.unpack(">HH", data[1:])
                    return width, height
                break
            f.seek(n-2, 1)
    raise ValueError("Missing valid image dimensions")

def video_details(path, ffprobe=None):
    binpath = ffprobe or shutil.which("ffprobe")
    if not binpath:
        return None
    result = subprocess.run([str(binpath), "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,codec_name:format=duration",
        "-of", "json", str(path)], capture_output=True, text=True, timeout=30)
    if result.returncode:
        raise ValueError("ffprobe failed: " + result.stderr.strip()[:200])
    j = json.loads(result.stdout)
    stream = j["streams"][0]
    return {"width": stream["width"], "height": stream["height"],
            "codec": stream.get("codec_name"), "duration": float(j["format"]["duration"])}

def preflight(root, preview=None, deep=False, package_only=False, ffprobe=None):
    root = Path(root).resolve()
    errors, warnings, tasks = [], [], []
    if not root.is_dir():
        return {"ok": False, "errors": ["Package directory missing"], "warnings": [], "queue":[]}
    for label, suffix in ORDER:
        candidates = sorted(p for p in root.iterdir() if p.is_file() and p.suffix.lower() == suffix)
        if len(candidates) != 1:
            errors.append(f"{label}: expected exactly one {suffix}, found {len(candidates)}")
            continue
        p = candidates[0]
        if not 0 < p.stat().st_size <= BUYER_LIMIT:
            errors.append(f"{label}: empty or >6GB")
        try:
            if suffix == ".glb": validate_glb(p)
        except ValueError as e:
            errors.append(f"{p.name}: {e}")
        tasks.append({"format": label, **record(p), "status": "pending"})
    extras = [p.name for p in root.iterdir() if p.is_file()
              and p.suffix.lower() in (".obj", ".stl", ".usd", ".usdz", ".gltf", ".dae")]
    if extras:
        warnings.append("Excluded unrequested native formats: " + ", ".join(sorted(extras)))

    for name in DOCS:
        p = root / name
        if not p.is_file():
            errors.append("Missing " + name)
        else:
            try:
                s = p.read_text(encoding="utf-8-sig")
                if "\ufffd" in s or any(token in s for token in MOJIBAKE):
                    errors.append(f"{name}: corrupt text encoding")
                if not s.strip():
                    errors.append(f"{name}: empty")
            except UnicodeError:
                errors.append(f"{name}: invalid UTF-8")

    zips = [t for t in tasks if t["format"] == "Additional files"]
    if zips:
        try:
            with zipfile.ZipFile(zips[0]["path"]) as z:
                entries = [x for x in z.infolist() if not x.is_dir()]
                names = [x.filename for x in entries]
                if len(set(names)) != len(names):
                    errors.append("ZIP contains duplicate entries")
                safe_entries = []
                for item in entries:
                    posix = PurePosixPath(item.filename.replace(chr(92), "/"))
                    windows = PureWindowsPath(item.filename)
                    if (posix.is_absolute() or windows.drive or windows.root
                            or ".." in posix.parts or "_work" in (part.lower() for part in posix.parts)):
                        errors.append(f"ZIP contains unsafe/internal path: {item.filename}")
                        continue
                    safe_entries.append(item)
                expected = [Path(t["path"]).name for t in tasks if t["format"] != "Additional files"] + list(DOCS)
                for n in expected:
                    found = [x for x in entries if Path(x.filename).name == n]
                    if len(found) != 1:
                        errors.append(f"ZIP expected one {n}")
                    elif (root / n).is_file() and found[0].file_size != (root / n).stat().st_size:
                        errors.append(f"ZIP stale size: {n}")
                if deep:
                    bad = z.testzip()
                    if bad:
                        errors.append(f"ZIP CRC failed: {bad}")
                    for item in safe_entries:
                        local = root / item.filename
                        if not local.is_file() and Path(item.filename).name in expected:
                            local = root / Path(item.filename).name
                        if not local.resolve().is_relative_to(root):
                            errors.append(f"ZIP member resolves outside package: {item.filename}")
                            continue
                        if not local.is_file():
                            errors.append(f"ZIP member has no local counterpart: {item.filename}")
                            continue
                        with z.open(item) as archived, local.open("rb") as actual:
                            if sha_stream(archived) != sha_stream(actual):
                                errors.append(f"ZIP stale SHA: {item.filename}")
                else:
                    warnings.append("ZIP CRC/SHA not repeated; require trusted current QA proof or run --deep")
        except (zipfile.BadZipFile, OSError, RuntimeError) as e:
            errors.append(f"Invalid ZIP: {e}")

    gallery = []
    photos = root / "Photos"
    if photos.is_dir():
        for p in sorted(photos.iterdir()):
            if not p.is_file() or p.suffix.lower() not in (".jpg",".jpeg",".png"):
                continue
            try:
                w,h = dimensions(p)
                if w < 1920 or h < 1080:
                    errors.append(f"{p.name}: image smaller than 1920x1080")
                if not 0 < p.stat().st_size < PHOTO_LIMIT:
                    errors.append(f"{p.name}: image must be below 3MB")
                gallery.append({"type":"image", **record(p), "width":w,"height":h})
            except (ValueError,OSError) as e:
                errors.append(f"{p.name}: {e}")
    if not gallery:
        errors.append("No approved photos in Photos/")
    if sum(x["bytes"] for x in gallery) >= GALLERY_LIMIT:
        errors.append("Combined gallery photo size must be below 25MB")
    videos = sorted(p for p in (root/"Video").glob("*") if p.is_file() and p.suffix.lower() in (".mp4",".mov",".webm"))
    if len(videos) != 1:
        errors.append(f"Expected one approved presentation video; found {len(videos)}")
    else:
        p = videos[0]
        if not 0 < p.stat().st_size <= VIDEO_LIMIT: errors.append("Video size invalid")
        try:
            v = video_details(p,ffprobe)
            if v is None:
                warnings.append("ffprobe unavailable; verify exact resolution/playback in the current QA report")
            elif (v["width"], v["height"]) != (1920,1080) or v["duration"] <= 0:
                errors.append("Video is not valid 1920x1080 presentation")
            gallery.append({"type":"video", **record(p), "details":v})
        except (ValueError, OSError, KeyError, IndexError, subprocess.TimeoutExpired) as e:
            errors.append(f"Video QA: {e}")

    if not preview:
        if package_only: warnings.append("Gallery preview still required before draft handoff")
        else: errors.append("Missing gallery 3D preview: pass --preview <verified GLB>")
    else:
        p = Path(preview).resolve()
        if not p.is_file() or p.suffix.lower() != ".glb":
            errors.append("Gallery preview must be an existing GLB")
        else:
            try: validate_glb(p)
            except (ValueError,OSError) as e: errors.append(f"Preview: {e}")
            size = p.stat().st_size
            if size >= PREVIEW_LIMIT: errors.append("Gallery preview must be below 500MB")
            elif size >= PREVIEW_TARGET: warnings.append("Preview close to 500MB limit; target <490MB")
            gallery.append({"type":"3d preview (gallery only)", **record(p)})
    return {"ok": not errors, "errors":errors, "warnings":warnings,
            "queue": tasks, "gallery": gallery, "thumbnail": next((x["path"] for x in gallery if x["type"]=="image"),None),
            "rule":"Only four buyer formats; start next after network upload modal clears; do not wait for extraction. Never submit for review."}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("package")
    p.add_argument("--preview")
    p.add_argument("--package-only", action="store_true")
    p.add_argument("--deep", action="store_true", help="CRC and compare every archive member to local files")
    p.add_argument("--ffprobe")
    a = p.parse_args()
    result = preflight(a.package,a.preview,a.deep,a.package_only,a.ffprobe)
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0 if result["ok"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
