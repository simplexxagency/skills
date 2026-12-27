---
name: blender-project-starter
description: Prepare a complete local Blender asset project from an approved chat reference image, including byte-exact reference transfer, a packed starter BLEND, reusable local skills and QA hooks, and a tailored Astra prompt. Use before starting a new character, prop, environment or hard-surface model; do not start the modeling agent automatically.
---

# Blender Project Starter

## 1. Establish the inputs
Resolve the approved concept image from the current conversation, not a thumbnail or regenerated approximation. Match the actual attachment/Library item by filename, context and visual inspection. Get the original binary via an authorized Library download or the user's original local file. Record its byte length and SHA-256 **before transfer**. Use only the user-approved image and destination; never send unrelated files.

If the original is on another computer, prefer an authorized native single-file transfer. If the authorized remote connector only accepts text, encode the entire binary as base64 (one logical transfer; whitespace-separated lines acceptable) and write it once to a staging file on the destination computer. Do not break it into multiple approval requests, retry a pending write, or work around a denied/cancelled transfer. If a single transfer is unavailable, ask once for a manual download of the original to the local computer. Do not substitute an image preview. The setup script accepts the original file or the single base64 staging file and checks both SHA-256 and length before saving.

## 2. Prepare (not model)
Select a project name, a model category and a project-specific brief. Include the reference-specific proportions, colors, materials, details, functional constraints, requested art direction and the acceptance checks. Do not invent invisible details without labeling them as assumptions. Preview or ask for approval if required by the user's workflow. Do not close other applications, modify an existing project, launch Codex/Astra, change global settings or use paid tokens while preparing.

This runnable starter targets Windows with Python 3 and Blender. Use the local script, pass the original filename and SHA, and set paths to the actual computer. Optional --skills-root (repeatable) and --hooks-root accept approved local source folders; the default skill roots are ~/.agents/skills and ~/.codex/skills. Example (PowerShell):
```powershell
python scripts/prepare_project.py --name "New Asset" --kind character --reference "C:\path\original.png" --sha256 "<64 hex digits>" --bytes 123456 --brief "C:\path\brief.md"
```
For base64 transfer use `--reference-b64 <staged file>` instead of `--reference`, and also `--original-name <original.png>`. Supported image suffixes: .png, .jpg, .jpeg, .webp, .bmp, .tif, .tiff, .exr, .hdr. Confirm the original decodes in Blender. `--kind` can be character, prop, environment. If Blender isn't found automatically, pass `--blender` with the actual executable.

The script creates exactly one new folder on Desktop (or an explicit `--base`), refusing an existing project. It copies relevant local skills, copies palette/seam QA resources when available, creates project-local hook configuration, scene and text blocks, and reopens the BLEND to verify the exact packed image. No model geometry is made. See README for the actual project structure. Existing globally installed hooks are not altered; project-local hooks may require native trust approval. Missing skills/hook resources are reported, not invented. The project-local guard checks reference integrity and supplies quality instructions; perform actual geometry/visual QA later.

## 3. Verify the handoff
Require the Blender subprocesses to exit successfully, the external image and internal packed bytes to equal original SHA and length, the image empty to reference the packed image, and the manifest to report actual pixel dimensions and verified status. Keep the single canonical BLEND and its external original; the image inside the BLEND allows it to open offline. Record the actual copied skills/hook resources and prompt path. The external base64 staging file may be deleted only after verification and only if it was created for this transfer.

For Astra handoffs, follow the Workflow__astra-visible pre-launch hook when installed. Open the project in VS Code, inspect the visible Codex extension chat and exact selected model, check that no duplicate session is active, and pass inspected evidence to the hook when available. If it is not installed, apply the same checks manually. Never silently substitute background CLI. If UI control is unavailable, provide the ready prompt for the owner to send. This setup stage still must not launch Astra.

Report the folder and verification. Show the tailored ASTRA_PROMPT.md when requested; start the explicitly selected model only after separate user approval. Never describe project preparation as finished modeling. Do not export, publish, push or modify Unreal unless separately authorized.
## 4. Blender media budget
Read and apply the 3D__render-budget hook for every Blender task. The starter copies the policy and preflight into all new projects. Default: editable BLEND with requested modeling/animation, viewport and geometry QA, no unsolicited photos or video. Use one diagnostic QA still only for a concrete visual question not answerable in the viewport; run the preflight before rendering. Explicit owner requests for presentation media are separate scope.
