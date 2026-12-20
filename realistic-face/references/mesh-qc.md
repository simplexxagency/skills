# Mesh QA

- Record the editable source, mesh units, object dimensions, and relevant vertex and face counts. Preserve the source mesh and the original Multires or shape-key data.
- Inspect loose vertices, zero-area faces, normals, intersections, and intended manifold boundaries. Keep intentionally separate anatomy, such as eyeballs and teeth, separate; do not weld everything for the sake of a metric.
- Check eyelids against the eyeballs, sclera exposure, nostril and lip continuity, and ear attachment. Preserve intentional openings and reference-supported asymmetries.
- Compare neutral-clay front, left and right profile, and left and right three-quarter captures at matched framing. Record what improved, what still differs, and which views lack a reference.
- Reopen the saved Blender candidate to confirm it is editable. Check for missing dependencies if it uses any. Verify that the requested renders exist and are legible. If the project requires a checkpoint, get geometry sign-off before moving to materials or rigging.
