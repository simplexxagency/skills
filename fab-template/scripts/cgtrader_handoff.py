"""Record/verify the separate CGTrader handoff without modifying Fab artifacts."""
import argparse
import hashlib
import json
from pathlib import Path

REQUIRED_BASE = {".blend", ".fbx", ".glb", ".zip"}
OPTIONS = {".obj", ".zip", ".usdz", ".abc", ".stl"}


def fingerprint(path):
    p = Path(path).expanduser().resolve(strict=True)
    if not p.is_file() or p.stat().st_size == 0:
        raise ValueError(f"Missing or empty file: {p}")
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return {"path": str(p), "bytes": p.stat().st_size, "sha256": h.hexdigest()}


def record(spec):
    base = [fingerprint(x) for x in spec["base"]]
    extra = [fingerprint(x) for x in spec["extra"]]
    photos = [fingerprint(x) for x in spec["photos"]]
    if len(base) != 4 or {Path(x["path"]).suffix.lower() for x in base} != REQUIRED_BASE:
        raise ValueError("Shared base must be exactly BLEND, FBX, GLB and ZIP")
    if any(Path(x["path"]).suffix.lower() not in OPTIONS for x in extra):
        raise ValueError("Unsupported extra format")
    paths = [x["path"] for x in base + extra + photos]
    if len(paths) != len(set(paths)):
        raise ValueError("Duplicate file paths")
    if not 5 <= len(photos) <= 20 or any(Path(x["path"]).suffix.lower() not in {".jpg", ".jpeg"} for x in photos):
        raise ValueError("Expected 5–20 ordered JPEG previews")
    if len({x["sha256"] for x in photos}) != len(photos):
        raise ValueError("Duplicate gallery images")
    source = fingerprint(spec["source"])
    if source["sha256"].lower() != spec["source_sha256"].lower():
        raise ValueError("Original source changed")
    qa = fingerprint(spec["qa_report"])
    listing = fingerprint(spec["listing"])
    fab_handoff = fingerprint(spec["fab_handoff"])
    video = fingerprint(spec["video"])
    formats = sorted({Path(x["path"]).suffix.lower() for x in base + extra} - {".zip"})
    return {"schema": 1, "status": "CGTRADER_FILE_GATE_PASS",
            "source": source, "fab_handoff": fab_handoff, "base": base,
            "extra": extra, "photos": photos, "qa_report": qa,
            "listing": listing, "video": video, "video_url": spec.get("video_url"),
            "format_types": formats, "buyer_file_count": len(base + extra)}


def verify(manifest):
    if manifest.get("schema") != 1 or manifest.get("status") != "CGTRADER_FILE_GATE_PASS":
        raise ValueError("Invalid manifest")
    for key in ("source", "fab_handoff", "qa_report", "listing", "video"):
        if fingerprint(manifest[key]["path"]) != manifest[key]:
            raise ValueError(f"Stale {key}")
    for key in ("base", "extra", "photos"):
        for item in manifest[key]:
            if fingerprint(item["path"]) != item:
                raise ValueError(f"Stale {key}: {item['path']}")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    r = sub.add_parser("record")
    r.add_argument("--spec", type=Path, required=True)
    r.add_argument("--manifest", type=Path, required=True)
    v = sub.add_parser("verify")
    v.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "record":
        result = record(json.loads(args.spec.read_text(encoding="utf-8-sig")))
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        result = verify(json.loads(args.manifest.read_text(encoding="utf-8-sig")))
    print(json.dumps({"status": result["status"], "buyer_files": result["buyer_file_count"],
                      "photos": len(result["photos"]), "formats": result["format_types"]}))


if __name__ == "__main__":
    main()
