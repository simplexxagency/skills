---
name: monstera-modeling
description: Build and check a realistic Monstera 3D asset with vein-aligned fenestration, a connected stem and petiole structure, and subtle variation between leaves. Use for houseplants, interior vegetation, greenhouses and real-time foliage.
---

# Monstera Modeling

## Shape the plant

1. Use reference views of the intended Monstera species and maturity. Trace the stalk, nodes, petioles, midribs and leaf outlines before adding slits.
2. Build a continuous stalk with staggered nodes and smooth shoulders. Taper each petiole into its midrib; give the terminal growth a natural finish rather than a blunt stump.
3. Place fenestration between the lateral veins. Preserve bridges between interior holes and edge splits, vary the cut pattern by leaf, and inspect every lobe from both sides so no thin tip is detached.
4. Attach a few uneven aerial roots near lower nodes when the reference calls for them. Verify contact at the root origins and show which roots enter the soil and which hang free.

## Materials and variants

- Give blades, stems and roots separate material controls. Keep the blade field predominantly green and add age variation selectively, such as young pale leaves or a few amber/dry edges.
- If exporting for a real-time renderer, store a stable age value per blade in a spare UV channel or a vertex attribute. Preserve the binding on static and posed variants; do not reroll the palette at load time.
- Keep root and stem color variation independent. Preserve the reference silhouette and topology before considering runtime optimization; do not silently replace the approved geometry.

## Verify

- Inspect top, underside and profile views for floating joins, flipped normals, intersecting leaves, disconnected lobes, and exposed root ends where roots should be buried.
- Reimport the deliverable and compare its silhouette, texture assignments and per-leaf colors with the working asset. For animated variants, test petiole motion, anchored roots and return to rest.
- If using nearby interaction and distant instancing, compare both at their transition distance. Record visual defects separately from frame-time and memory measurements.
