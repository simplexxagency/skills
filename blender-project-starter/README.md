# Blender Project Starter

A repeatable, local-only starter pipeline for the Blender models. The skill describes retrieval of original chat attachments; the executable handles local files or a single authorized base64 transfer. It never calls an AI model.

1. Retrieve the original image, not a preview. Record its SHA-256 and size.
2. Write a short project-specific brief.
3. Run the command in SKILL.md. The project directory must not already exist.
4. Check the final verified output, then review the generated ASTRA_PROMPT.md before starting the selected modeling agent.

Requires Windows, Python 3, and Blender 5.2 (tested). Pass `--skills-root` and `--hooks-root` to use existing approved local skills and QA resources. Those external files are optional and are not part of this distribution.

The starter includes an offline-capable BLEND with embedded reference, scene collections, metric units, studio lights, camera, original reference/manifest, project-specific brief, selected local Blender skills and the local reference QA guard, render-budget policy and preflight, plus available reusable palette/seam resources. It does not create geometry or automatically run global hooks.

Run the smoke test with:
```powershell
python scripts/smoke_test.py
```
The test creates a deterministic tiny PNG in a temporary directory; it exercises both reference input modes, exact SHA, fresh Blender opens, guard pass/fail, and refusal to overwrite. It cleans its own test directory. Use `--blender` if automatic detection fails. No paid model, browser, or Unreal is invoked.

The handoff requires a visible VS Code Codex chat with the selected model verified before submission; never silently substitute a background CLI. The starter does not launch the model. Default QA is viewport and geometry inspection. Generated projects include a mandatory media-budget context hook and an explicit preflight for necessary diagnostic stills or owner-requested media (not an OS-level render interceptor). Optional resources can be supplied with --skills-root and --hooks-root; no machine-specific path is required.
