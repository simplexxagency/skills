---
name: realistic-face
description: Sculpt, reconstruct, and validate realistic human faces in editable Blender scenes. Use for head likeness, anatomical facial sculpting, multiview reference fitting, and rig-ready facial mesh validation.
---

# Realistic face

Use Blender for the editable source. Work from the supplied references and the actual scene. Do not invent missing views or use generated illustrations as evidence of likeness.

## Before editing

1. Inspect the supplied references, source permissions, current mesh, modifiers, Multires levels, and existing shape keys. Confirm the intended likeness and what can reasonably be established from the available views.
2. Check for unsaved Blender edits. Keep the original unchanged and create a clearly named working candidate. Verify which object is the anatomical base before modifying it.

## Work in stages

1. **Register references.** Compare front and profile landmarks after aligning camera angle, scale, and perspective. Mark occluded or unsupported features as uncertain.
2. **Build the anatomical base.** Establish coherent skull, jaw, sockets, cheeks, nose, lips, and ears before refining surface details. Keep adjacent facial forms connected where anatomy calls for it.
3. **Fit the likeness.** Correct silhouettes and depth first. Change a small set of observable features per iteration. Prefer editable shape keys or sculpt layers over destructive edits when compatible with the mesh.
4. **Review in neutral clay.** Render front, both profiles, and both three-quarter views with consistent framing and neutral lighting. Compare only against available references, record the three to five largest mismatches, and iterate. Don't use hair, color, or dramatic lighting to conceal form.
5. **Refine and deliver.** After geometry review, refine eyelids, nostrils, lip contours, and ear structure, then handle materials and rigging as requested. Preserve the high-poly master and keep any animation retopology separate; maintain clean loops around eyes and mouth.

Use [reference fitting](references/fitting.md) for measurements and [mesh QA](references/mesh-qc.md) before accepting a candidate. When the workflow requires approval, stop at the requested stage. Don't report a numerical likeness score without a validated method.
