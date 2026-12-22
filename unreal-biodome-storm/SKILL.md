---
name: unreal-biodome-storm
description: Build and verify a localized cloud bank and intracloud lightning for a large enclosed Unreal Engine environment. Use when matching an approved storm reference while preserving existing rain, fog, reflections and gameplay.
---

# Unreal Biodome Storm

## Establish the baseline

- Work on a staging level or an isolated test copy. Capture the accepted weather from the player's eye level and from viewpoints facing several sides of the enclosure, using consistent exposure.
- Record cloud bounds, underside height above the walkable surface, lightning cadence and existing rain, haze, wetness and audio. Treat any accepted effects as protected.
- Use the [UE 5.8 Heterogeneous Volumes guide](https://dev.epicgames.com/documentation/unreal-engine/heterogeneous-volumes-in-unreal-engine?application_version=5.8) for bounded volume actors and Sparse Volume Texture setup. Use the documentation version that matches the installed engine.

## Build the storm

1. Use one irregular central mass and only as many peripheral cloud banks as the scene needs. Keep a ragged moving underside rather than hiding its shape with a flat fog plane. With the camera under the clouds, check that they stay above head height and do not leak through the shell.
2. Give the storm a localized branched flash. Reuse a bolt mesh or Niagara system and one local flash light rather than adding new actors for each strike. For an intracloud effect, keep the branches inside or along the underside of the bank; do not send them to the floor.
3. Let flash intervals vary. Keep any deterministic flash trigger for tests only, and verify at least one naturally scheduled flash. Keep rain, fog, audio and wet surfaces separate so the storm can be enabled or rolled back without changing them.
4. Recheck the bounds after streaming and make the storm activation idempotent: re-entering the zone should not duplicate volumes, lights or timers. Keep a way to restore the previous preset.

## Verify in Play

- Turn beneath the bank and view it from multiple angles. Check gaps, silhouette, underside height and flash placement, then verify that rain and haze still behave as before.
- For an A/B test, match the route, resolution, exposure and warm-up time. Record GPU frame time and peak VRAM; report any stalls and do not infer a budget from a single screenshot.
- Ensure the effect works again after leaving and re-entering the streamed area. A screenshot in the editor viewport or a spawned actor count is not a substitute for Play.
- Ship only licensed cloud grids, textures, geometry and audio. Keep debug drawings, test toggles, and unlicensed reference assets out of the packaged build.
