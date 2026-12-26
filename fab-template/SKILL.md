---
name: fab-template
description: Prepare a complete, verified Fab-ready Blender asset package using the owner's Desktop template. Covers source audit, presentation media, UV and PBR bake, BLEND/FBX/GLB exports and reimport QA, English listing copy, ZIP and a verified gallery preview. Use for requests to prepare an asset for Fab; call the local fab-draft-uploader afterward only when the owner also requests a draft upload.
---

# Шаблон для FAB / Fab Template

The original standard is in [references/production-pipeline.md](references/production-pipeline.md), a byte-for-byte snapshot of the owner's Desktop/template/AGENTS.md. Read that reference by the relevant section as each phase starts; do not reread the entire standard after every operation. Project-specific requirements and the latest owner approval override example names, settings or historical defaults. The template's elevator is an example, never a source of geometry, tags, metrics or prices for another asset.

## 1. Choose the requested mode and project

- **Prepare only:** "підготуй до Fab", "повний цикл підготовки", or an asset project with AGENTS.md but no upload request. Produce the completed local package; no website writes.
- **Prepare + draft:** explicit request to prepare and upload/create the Fab draft. Complete the package, then use `../fab-draft-uploader/SKILL.md` if that separate uploader skill is available. Otherwise stop with the verified local handoff. Do not upload until the verified package is complete. Never submit for review or publish.
- **Draft only:** if a matching, current package and handoff already exist, verify them; skip all modeling, baking, rendering and archive generation already proved.
- Identify the exact user-named PROJECT_ROOT and original source BLEND, not a generated copy. If an AGENTS.md is missing, this skill supplies the standard; optionally copy the canonical reference into that project only if useful. Never overwrite an existing AGENTS.md. If the source is absent/partly copied or ambiguous, wait for the owner before modifying.
- Use the connected local computer and actual Blender/bpy (live scene only when authorized, headless on copies when useful), FFmpeg, Python and the relevant local hooks. Do not install unknown tools or run external scripts. No changes to Unreal, D: or unrelated user files. Work only inside PROJECT_ROOT, preserve original BLEND and hash before and after.
- Full standard Fab preparation is authorization for the specified five marketing photos and one video; ordinary modeling or draft upload alone is not. Follow 3D__render-budget, no speculative extra stills, turntables, or videos. Use minimal necessary QA images.

## 2. Run the production stages

Use _Work/STATUS.md as the resumable ledger. Record source SHA-256, actual Blender version, paths, stages, file fingerprints, evidence and any blocked stage. Reuse unchanged files and matching QA; do not repeat expensive bake/render or glob through unrelated folders. If the project has an approved existing deliverable, preserve it.

1. **Audit / presentation** (reference §§ 2–6). Inventory geometry, bounds and source materials, rig/morphs/animation, actual UVs and dependencies. Preserve design, transforms, approved colors, hierarchy and mechanism. Make a separate presentation copy. For enclosed interiors such as Medical Bay, frame interior views and equipment visibility rather than blindly applying the elevator's exterior podium and orbit; presentation-only cuts or visibility choices must never change buyer geometry. Produce five verified 3200×2400 JPGs and one exact 1920×1080 H.264/yuv420p 24fps video when full media is requested. Adapt camera to actual room/layout; no invented animations or added functional systems. Keep PNG masters/frames outside Fab_Package.
2. **Buyer geometry / bake** (reference § 7). UV_Bake first, preserve original UV; real non-overlap and padding checks, material groups based on actual asset. Bake PBR from source without studio light. Verify procedural normal/height, transparency, emission, packed/external maps, no missing files. Keep accurate rig, IK, shape keys, named clips and animated relative transforms; never simplify geometry without author approval.
3. **Export and QA** (reference §§ 8–9). Canonical baked BLEND, embedded GLB and binary FBX only; validate headers and independent empty Blender reimport, per-object bounds, material slots, normals/UV, animation/clips and real geometry. Distinguish source vertex count from export split vertices; do not claim unsupported engine features. No unrelated extra formats or source cleanup.
4. **Copy / pack** (reference §§ 10–12). Fab_Package contains exactly one buyer BLEND, FBX, GLB, Complete_Pack.zip, the five JPGs, video, full PBR Textures, Material_Notes.txt and Fab_Listing.md. ZIP includes final buyer formats, maps, presentation media and text but not itself, source, _Work, backups or QA logs. Accurate English title, description, tags/category, separate format notes, technical fields, FAQ, prices as recommendation, and truthful AI/rig/IK/LOD/collision disclosure. Check current Fab categories and limits. Run ZIP CRC and matching member hashes once after final files; record QA in _Work/QA. Do not repeat a verified unchanged archive.
5. **3D gallery preview**. Choose a reimport-verified, standalone GLB strictly below 500,000,000 bytes (target <490,000,000). Reuse eligible buyer GLB when it represents the buyer asset; otherwise create preview-only copy in _Work/Gallery_Preview by removing optional animation tracks or optimizing only preview textures if necessary. Do not change buyer files, source or geometry. Geometry reduction requires explicit approval. Do not create a fifth buyer format.

## 3. Deterministic handoff with no repeated token-heavy work

Before handoff verify full visual/geometry/rig/export QA yourself, record real evidence in a QA report, and preserve source hash. Run the provided script from the skill folder:
```powershell
python scripts/handoff.py record --project "C:\path\Asset" --source "C:\path\Asset\Original.blend" --source-sha "<initial SHA-256>" --preview "C:\path\Asset\_Work\Gallery_Preview\Asset.glb" --qa-report "C:\path\Asset\_Work\QA\Final_QA.md"
python scripts/handoff.py verify --project "C:\path\Asset"
```
Record invokes the bundled read-only package preflight with --deep, verifies the source hash and the exact ZIP member set, and writes _Work/QA/Fab_Handoff.json only after the package gate succeeds. Verify checks current file inventory/fingerprints and text evidence; this is a fast handoff, not a replacement for Blender visual/reimport QA. If any fingerprint changes, rebuild or revalidate only the affected package and refresh the manifest. Do not fake a QA report: format pass alone is not Blender QA. A previous audited package without a handoff can still be checked with the bundled offline package preflight rather than regenerating all deliverables.

In Prepare + draft mode pass the verified handoff to sibling fab-draft-uploader, reuse its artifact paths, upload exactly four buyer formats, overlap server processing with next uploads, and leave draft for the owner. No second render/bake, no archive rewrite merely to add 3D preview. Report local package path, proof and unresolved items, plus exact draft link only if created and verified. Do not install globally, push to a repository, or publish any listing without the owner's applicable explicit authorization. The separate uploader's local trial gate remains unchanged.
