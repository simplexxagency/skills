# Dual-marketplace production: CGTrader extension

The original Fab production standard remains authoritative for its four buyer files, five gallery photos, compatible video and preview-only GLB. This extension creates a second delivery queue without changing the Fab archive.

## Export once from the shared audit

Select the actual baked interchange scene in the canonical approved BLEND if the file has multiple scenes. Exclude presentation-only studio objects, but preserve every buyer mesh, hierarchy, bounds, intended materials and motion. Record the canonical source hash before and after. Use Blender's installed exporters and explicit settings for axes/scale, UVs, normals, materials and animation range. Verify current exporter availability; do not install random third-party scripts.

| File | Buyer intent | Required checks |
| --- | --- | --- |
| BLEND | Native editable source | Reopen, packed maps, rig/actions |
| FBX | Exchange | Independent import, transforms, animation when supported |
| GLB | Portable PBR exchange | Embedded assets, visual appearance, animation |
| Complete ZIP | Shared complete source/exports/media package | Exact members, CRC, SHA-256 |
| OBJ | Standalone static geometry | Exact mesh count/bounds, normals/UV; no animation |
| OBJ ZIP | Portable OBJ, MTL, referenced image maps | Relative references, all linked maps, CRC |
| USDZ | Portable USD exchange | Verify referenced textures, sampled transforms and bounds |
| ABC | Geometry/transform cache for animated assets | Timeline, sampled moving-object matrices/geometry, UV/face sets; no editable rig or PBR graph guarantee |
| STL | Geometry-only static derivative if suitable | Nondegenerate triangles, bounds and roundtrip; no textures/UV/animation or 3D-printability claim |

Use meaningful format variants only. For OBJ/GLB/FBX/USDZ verify transparency, alpha, emission and texture linkage rather than assuming exporter compatibility. Compare source face/vertex statistics and evaluated triangles to the appropriate import expectations; exporters may split vertices or triangulate. For STL remove degenerate triangles only from derivative if needed, record the exact difference, check bounds. For animated formats sample endpoints and representative intermediate frames across original range; report actual sampling, not blanket perfect equivalence. No MAX or ZTL rebranding; create those only with genuine native software and owner authorization. Use separate approved work storage if large; no unnecessary copying or deleting user files.

## Media and metadata

For CGTrader target 20 previews: primary and four shared marketing views, five unique stills from existing approved video, and ten useful additional views. For full rooms: exterior and opposite exterior, cutaway, overhead, corridor or alternate interior, real topology/wireframe, clay. Frame to actual bounds and lighting. Hide roof or backdrop only in a disposable presentation scene; clear unwanted camera timeline markers that override intended angles. Use contact sheet once for framing/duplicates, correct only identified issues. Never market geometry or motion not included without clear disclosure.

Reuse the existing approved showcase, or when the approved preparation scope requires a new one, propose a scenario first for complex scenes. Favor actual scene behavior, full rotation for suitable props, smooth entry/interior camera for room complexes. Check playback from beginning to end, no missing frames, correct duration/FPS and sound; no unrequested sound or music. Create a compatible Fab H.264/yuv420p derivative if necessary, preserve approved high-quality master for YouTube. Target 1920×1080 for Fab; 4K only when specifically requested or already available. Use the YouTube uploader with authorized scope.

Create a project-local manifest recording shared handoff path, source SHA, CGTrader file paths and SHA-256, independent Blender reimport evidence and format limitations, ordered photo names, approved video hash and link if available, English listing metadata with real native version/counts/flags and category/tags/price. Keep public skill/template generic; never commit actual asset data, seller IDs, credentials, browser sessions, user filesystem paths or project journals. Validate source and file fingerprints immediately before upload; no duplicate rebuild on resume.

The uploader verifies the live score and editor or saved state separately. Preserve Fab's existing four-file upload gate and thumbnail/preview behavior: CGTrader extras are never placed in Fab's buyer queue.
