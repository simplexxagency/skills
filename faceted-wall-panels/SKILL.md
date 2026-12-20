---
name: faceted-wall-panels
description: Model fitted triangular or diamond-shaped wall cladding in Blender, with shallow geometric relief and narrow seams that follow an existing hull or interior. Use for faceted bulkheads, sci-fi wall panels, or architectural triangle cladding, not for flat triangle decals or generic wall texturing.
---

# Faceted wall panels

- Read the current mesh and reference. Identify the finish to match, the clear passage, and any moving door, hatch, window, or equipment. If a request names the bulkhead, do not ornament its moving door by default. Follow the current project's review and approval rules.
- Sample the **actual** cross-section at the attachment face and the intended peak depth. Fit the perimeter to the structural mesh rather than its bounding box. Keep a narrow clean rim around the hull, jambs, openings, and floor.
- Lay out a few broad diamonds and irregular triangles with shared diagonals. Scale the layout to the wall and the reference; avoid evenly tiled triangles unless asked. Form the relief with geometry, not a noisy bump texture. Keep depth variations small enough to fit all verified clearances. For a vehicle-scale bulkhead, 6–20 mm relief and 3–4 mm total seams are useful initial values, not defaults to force on another asset.
- Clip triangles to the wall outline, shrink both sides of each common edge by equal amounts, and omit tiny leftover slivers. Close each shell and softly bevel the visible edge. Let dark substrate or shadow form the seam; don't widen it to disguise fit problems.
- If the user wants the wall to match the ship interior, reuse the interior material instead of recoloring the hull or approximating it with a brighter steel. Keep the moving leaf, glass, trim, and displays separate and intact unless explicitly included.
- Verify from both viewing sides in material preview. Use evaluated mesh checks for casing and overlap, sample the entire motion envelope of nearby moving parts including end stops, and remeasure passage and cargo clearance. Do not add trim where it would reduce the required clearance. For Unreal export, keep sensible part boundaries and distinguish real beveled geometry from a normal-map-only version; use the project's current Epic documentation.
