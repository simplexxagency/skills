"""Fab package handoff: one deep offline preflight, then cheap revalidation. Never uploads."""
import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path
import package_preflight as preflight
MANIFEST = Path("_Work/QA/Fab_Handoff.json")
SCHEMA = 1

def digest(path):
    with path.open("rb") as f:
        return preflight.sha_stream(f)

def inside(root, path):
    p = Path(path).resolve()
    if not p.is_relative_to(root):
        raise ValueError("File is outside the project: " + str(p))
    return p

def fingerprint(root, path, hash_text=False):
    p = inside(root, path)
    st = p.stat()
    if not p.is_file() or not st.st_size:
        raise ValueError("Missing or empty file: " + str(p))
    out = {"path": p.relative_to(root).as_posix(), "bytes": st.st_size, "mtime_ns": st.st_mtime_ns}
    if hash_text:
        out["sha256"] = digest(p)
    return out

def package_inventory(root):
    package = root / "Fab_Package"
    return [fingerprint(root, p, p.name in preflight.DOCS)
            for p in sorted(package.rglob("*")) if p.is_file()]

def exact_archive(root, result):
    package = root / "Fab_Package"
    archive = Path(next(t["path"] for t in result["queue"] if t["format"] == "Additional files"))
    expected = {p.relative_to(package).as_posix() for p in package.rglob("*")
                if p.is_file() and p != archive}
    with zipfile.ZipFile(archive) as z:
        actual = [x.filename for x in z.infolist() if not x.is_dir()]
    if len(set(actual)) != len(actual) or set(actual) != expected:
        raise ValueError("ZIP inventory differs from final package: missing=" +
                         repr(sorted(expected - set(actual))) + " extra=" + repr(sorted(set(actual) - expected)))

def record(project, source, source_sha, preview, qa_report, ffprobe=None):
    root = Path(project).resolve()
    package = root / "Fab_Package"
    source, preview, qa = (inside(root, p) for p in (source, preview, qa_report))
    if source.parent != root or source.suffix.lower() != ".blend":
        raise ValueError("Source must be the original BLEND in PROJECT_ROOT")
    if not qa.is_relative_to(root / "_Work" / "QA") or qa == root / MANIFEST:
        raise ValueError("Use independent QA evidence in _Work/QA")
    if len(source_sha) != 64:
        raise ValueError("Initial source SHA-256 is required")
    before = fingerprint(root, source)
    if digest(source).lower() != source_sha.lower():
        raise ValueError("Original source SHA changed")
    if len(list((package / "Photos").glob("*.jpg"))) != 5:
        raise ValueError("Full Fab template requires exactly five JPG photos")
    if len(list((package / "Video").glob("*.mp4"))) != 1:
        raise ValueError("Full Fab template requires one MP4")
    if not list((package / "Textures").rglob("*.png")):
        raise ValueError("Missing baked PNG textures")
    files_before = package_inventory(root)
    preview_before, qa_before = fingerprint(root, preview), fingerprint(root, qa, True)
    result = preflight.preflight(package, preview, deep=True, ffprobe=ffprobe)
    if not result["ok"]:
        raise ValueError("Uploader preflight failed: " + "; ".join(result["errors"]))
    buyer_glb = Path(next(t["path"] for t in result["queue"] if t["format"] == "GLB")).resolve()
    if preview.is_relative_to(package) and preview != buyer_glb:
        raise ValueError("Distinct gallery preview must be outside buyer package/ZIP")
    if len([g for g in result["gallery"] if g["type"] == "image"]) != 5:
        raise ValueError("Gallery contains unexpected extra photos")
    exact_archive(root, result)
    if (package_inventory(root) != files_before or fingerprint(root, source) != before
            or fingerprint(root, preview) != preview_before or fingerprint(root, qa, True) != qa_before):
        raise ValueError("Files changed during the check, rerun after they stabilize")
    data = {"schema": SCHEMA, "status": "PACKAGE_GATE_PASS",
            "source": {**before, "verified_initial_sha256": source_sha.lower()},
            "package_files": files_before, "preview": preview_before, "qa_report": qa_before,
            "preflight": result, "note": "Offline package gate only; independently review actual Blender QA."}
    dest = root / MANIFEST
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(dest)
    return data

def verify(project):
    root = Path(project).resolve()
    data = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    if data["schema"] != SCHEMA or data["status"] != "PACKAGE_GATE_PASS" or not data["preflight"]["ok"]:
        raise ValueError("Invalid handoff schema or status")
    source = data["source"]
    if fingerprint(root, root / source["path"]) != {k: v for k, v in source.items() if k != "verified_initial_sha256"}:
        raise ValueError("Source changed since verified audit")
    if package_inventory(root) != data["package_files"]:
        raise ValueError("Package inventory or fingerprints changed; refresh after QA")
    for name, hash_text in (("preview", False), ("qa_report", True)):
        old = data[name]
        if fingerprint(root, root / old["path"], hash_text) != old:
            raise ValueError(name + " changed; revalidate affected stage")
    return data

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    write = commands.add_parser("record")
    for arg in ("project", "source", "source-sha", "preview", "qa-report"):
        write.add_argument("--" + arg, required=True)
    write.add_argument("--ffprobe")
    read = commands.add_parser("verify")
    read.add_argument("--project", required=True)
    args = parser.parse_args()
    try:
        data = (record(args.project, args.source, args.source_sha, args.preview,
                       args.qa_report, args.ffprobe) if args.command == "record" else verify(args.project))
        print(json.dumps({"ok": True, "status": data["status"], "manifest": str(Path(args.project).resolve()/MANIFEST),
                          "queue": data["preflight"]["queue"], "gallery": data["preflight"]["gallery"],
                          "warnings": data["preflight"]["warnings"]}, ensure_ascii=True, indent=2))
        return 0
    except (OSError, ValueError, KeyError, StopIteration, zipfile.BadZipFile) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=True))
        return 2

if __name__ == "__main__":
    sys.exit(main())
