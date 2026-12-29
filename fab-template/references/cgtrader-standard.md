# CGTrader Quality Standard (separate from listing Score)

Official specification: https://help.cgtrader.com/hc/en-us/sections/12602641776913-PBR-model-standard
Files: https://help.cgtrader.com/hc/en-us/articles/14118757652881-Files-requirements
Textures: https://help.cgtrader.com/hc/en-us/articles/12486535401361-Texture-Material-requirements
Kodama: https://help.cgtrader.com/hc/en-us/articles/16793206077201-The-Kodama-plugin-and-how-to-use-it

N/A means not yet reviewed; CGTrader does not guarantee review. A listing score of 9+ is NOT a CGT verification score. Never claim compliance or 100% verification from local package checks. Record the actual official report and storefront status.

## Separate CGT derivative
Keep canonical BLEND, original source, Fab package and established buyer exports byte-identical. Use the audited baked exchange BLEND (not a procedural studio scene) and previous exact FBX. For a static exported mesh variant, the optional fbx-base mode imports the existing FBX and restores audited source materials; don't use that mode for a rigged character unless the animation samples pass. Real source shader data is authoritative.

- Binary FBX >= 7100 with external, not embedded textures; relative paths. Package FBX and Textures directory together in a dedicated ZIP. Retain original high-quality files; never downgrade visual quality to chase a score.
- For every material, exactly one BaseColor, Normal_OpenGL (or actual DirectX convention), Roughness, Metalness map. Keep original pixels and true shader constants, split packed ORM channels as appropriate; flat normal only for actual unlinked normal input. Never invent detail. Power-of-two square maps, correct color space, RGB color/normal and grayscale scalar maps. Separate opacity/emission if used; transparent effects are a separate material. Report unsupported procedural or view-dependent effects instead of inventing values.
- Clean unique ASCII object/material names. Remove n-gons selectively in a derivative without decimation, preserve vertex/morph/rig data, smoothing and intentional hard edges. Check no missing materials, UV unwrap, intra-island overlaps, degenerate UVs, normals and real-world size. Do not discard a UV layer if a shader uses it. Do not destroy animated pivots, deliberate hard faceting, or source geometry just to satisfy a check. Any discrepancy requires real visual/animation review.

## Tested local workflow
Run Blender background in a new owner-authorized work folder. Example variables are placeholders; resolve exact project source and previous FBX first. Never run these scripts against a source path as output.

blender -b -t 4 --python-exit-code 1 --python scripts/cgtrader_standard_prepare.py -- <baked-source.blend> <old.fbx> <new-work-folder> [fbx-base]
blender -b -t 4 --python-exit-code 1 --python scripts/cgtrader_standard_verify.py -- <old.fbx> <new-work-folder/Asset_CGT_Standard.fbx>
python scripts/cgtrader_standard_gate.py <parent-of-work-folder> <work-folder-name>

Verification compares mesh count, triangle count, per-object bounds at seven distributed frames, names and UV/material presence; for rigged/morph animation also verify all meaningful poses/curves, not just extents. Source and shared FBX SHA-256 are recorded; gate inspects actual FBX headers, external refs, PNG mode and resolution, texture completeness, ZIP CRC and hashes. The gate status is EXPORT_GATE_PASS_NOT_SERVER_CERTIFIED. A failed reimport blocks replacement. For rigged assets where standard re-export changes motion, preserve and verify actual existing FBX object IDs, deformers, skin weights, morphs, key curves and animation connections. For ribbon-based geometry, inspect actual topology before building strip UVs. Preserve FBX rig, animation and geometry buffers and verify reimported poses; do not blindly apply ribbon mapping to arbitrary fur or other geometry. In future, inspect actual topology and author proper UVs before using this approach. No new renders or media needed.

Use official Kodama local validation where compatible. Download only from https://www.cgtrader.com/3d-tools/kodama; don't install globally or change the user's working Blender. Blender 5.2.2/Python 3.13 has compatibility issues with older pinned dependencies and UV selection API. The offline checker adapter exercises the vendor's unmodified check modules in an isolated folder with matching Pillow/Wand, using the shipped CGT specification, and records actual per-check pass/fail/exception (not a server-issued report). If the full supported plug-in isn't working, report that limitation; never fabricate a CGT report. A separate official checker environment may be needed. Do not run packaging/upload automation from the add-on without the owner's authorization.

## Existing records
Retain existing record ID, title, prices, photos, formats, videos and publication state. Add the verified Standard ZIP and external-FBX derivative only to the exact intended CGTrader record when authorized; do not duplicate listings, remove unrelated buyer files, or silently publish. Existing published changes require the owner's explicit final Save approval. Old embedded FBX is still in complete buyer archive. When choosing whether to replace the standalone FBX, verify CGTrader supports external accompanying textures and confirm that the uploaded replacement is usable; no failed or incomplete upload can justify deleting the old file.
