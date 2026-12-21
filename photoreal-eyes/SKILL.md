---
name: photoreal-eyes
description: Model and validate realistic human eyes and upper eyelashes in Blender. Use for close-up character work involving the cornea, iris, tear line, or lash attachment, especially when the surrounding character mesh and lower lashes must stay unchanged.
---

# Photoreal Eyes

## Freeze the baseline

1. Save an editable working copy. Keep the approved source read-only for the duration of the task.
2. Record the protected objects, material assignments, vertices and UVs, shape keys and modifier settings. If only the upper lashes are in scope, also record the coordinates, order, curve types, radii and material indices of every lower-lash strand.
3. Render baseline views with consistent lighting, focal length and crop. Include front, three-quarter and profile views of both eyes.

## Build the eye

- Separate the slightly ivory sclera, clear convex cornea, textured iris and dark pupil opening. Keep the pupil visually recessed. Start near a corneal IOR of 1.376 and verify the result under the intended lighting.
- Give the iris irregular radial fibers and contraction furrows, a varied collarette and a broken limbal ring. Avoid perfect concentric rings, cloned patterns between eyes and oversaturated white sclera.
- Shape the tear lake and wetline to follow the eyelids. Check that the wetline catches light without becoming a continuous bright stripe or leaving a dark gap at the inner corner.
- Place upper-lash roots on the lid. Follow the local lid tangent, taper each strand and vary its curl and length. Inspect lash direction and end silhouettes from the profile and three-quarter cameras.

## Verify before handoff

- Compare the new and baseline renders using the same camera and lighting. Inspect edge-on sections for cornea/lid intersections, floating lash roots and unintended pupil distortion.
- Compare the saved working copy against the protected baseline. If the original uses a mixed lash object, preserve untouched strands when replacing the editable subset.
- Check external asset references and save only the working copy. Report visual checks separately from geometry checks; do not mark missing checks as passed.
