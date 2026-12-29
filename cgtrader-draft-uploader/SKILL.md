---
name: cgtrader-draft-uploader
description: Upload a verified dual-marketplace 3D asset package to CGTrader, complete all accurate listing fields, and target a 9+ model score with informative previews and supported formats. Leave new listings unpublished and existing listing changes for seller review.
---

# CGTrader Draft Uploader

## Entry gate

- Use the verified `fab-template` shared package and CGTrader-specific handoff. Do not create or modify the actual model or regenerate media in the uploader. Read the QA evidence and `CGTrader_Listing.md`. Check the separate CGTrader Quality Standard derivative per ../fab-template/references/cgtrader-standard.md. Treat Verification and publishing Score independently. Do not upload a Standard replacement if geometry, UV, materials or animation gate failed; preserve existing formats and exact listing ID. If files are missing or stale, return to the preparation skill.
- Verify the signed-in authorized seller and exact asset/listing ID in the normal browser. Search existing models and drafts before creating anything. Do not open unrelated tabs, extract cookies/credentials, bypass authentication, or make duplicate listings.
- Use a verified approved YouTube link for a complete multi-asset environment; invoke the sibling YouTube skill if upload is authorized and still needed. Apply the seller-approved minimum for multi-asset environments; individual assets use the owner's stated price, or a clearly identified recommendation. Fab price is independent.
- New listing: private draft only. Existing published listing: edit the identified record; confirm Save would update the live listing and leave the final Save to the owner unless specifically authorized. Never Publish, Submit, make unrelated edits, or change existing prices without the owner's permission.

## Mandatory fresh-draft identity gate (before any file upload)

- The generic upload URL /profile/upload/model is a persistent resume route, even when reached again using Upload from My Models. Never infer that a fresh listing was created from the button, generic URL, or a new tab. An earlier auto-saved draft can silently reopen there.
- For a new model, inspect the form and existing draft inventory before selecting any files: the new uploader must be genuinely empty of existing title/name, file rows, gallery/photos, tags and embeds. Remember the IDs and file prefix sets of all drafts in the current batch. Account-level remembered settings such as default license are not evidence of an existing draft; distinguish them explicitly from actual asset state.
- If the generic route resumes an existing draft, do not type, upload, clear fields, or overwrite it. Use a separate verified Batch Upload folder route or another authorized browser context only if the exact target is independently verified as a new blank form. Do not bypass authentication or duplicate an existing item. If a clean route cannot be established, stop and report the blocker.
- To resume a known asset, use its explicit verified /profile/models/{id}/edit route or equivalent current exact editor link; match title, prior file prefix set and listing ID. The generic route alone is insufficient.
- Immediately after an upload allocates/saves a draft, record the assigned ID, verify it is distinct from every other model in the batch, then check that every buyer file belongs to this asset (exact expected name/prefix and format; allowed shared generic names must match the manifest). Verify the same facts after adding media and again after any final save/reopen. An ambiguous or mismatched ID, title, existing file, or file set is a hard stop before further changes.
- If a wrong draft was accidentally modified, record what happened and stop writes to other listings. Undo only the workflow's own independently confirmed accidental additions or changes, without deleting unrelated/prior files, drafts, media, or touching a live product. If prior content cannot be confidently restored, do not guess; report exact evidence and ask for owner review. Do not count a draft until its distinct ID and exact file set are verified.

## Upload and complete

1. Navigate to seller My Models and Upload, or open the verified edit page of the existing listing. Pass the mandatory fresh-draft identity gate above before selecting any file. Select only the validated buyer files. Queue the shared BLEND, FBX, GLB, complete ZIP and CGTrader extras: standalone OBJ, OBJ+MTL+textures ZIP, USDZ, animated ABC where useful, and static STL where suitable. Nine files/seven formats is the tested complete-scene configuration. Do not duplicate uploads or falsely label formats; avoid exotic/proprietary native formats if their actual authoring applications are unavailable.
2. Open the image upload while independent file processing runs. Upload the approved gallery in order, preserving the primary thumbnail. Aim for 20 informative distinct images for complex assets; 5 original + 5 approved-video frames + 10 distinct rendered material/interior/topology/clay views. For a new gallery order cards 01–20. For an existing gallery, the UI may prepend new images: reorder rather than deleting originals. Check actual gallery after upload.
3. Fill the English title (concise, descriptive), comprehensive description and true usage/limitations. Select the most specific applicable category, royalty-free or actual authorized license, price and 15–20 relevant unique tags (aim for 20). Never insert unrelated trending tags or copy the previous model's metadata. Describe any media-only action as such, and static geometry-only exports explicitly.
4. Complete all applicable technical fields from source audit: native BLEND and actual version, mesh geometry type, source polygon and vertex counts (not summed across duplicate format exports), evaluated triangle count in description, actual UV type (Mixed if verified mixed/overlapping), textures, materials, PBR, animation, rig/IK, low-poly, required plugins, simulation, full scene, and AI disclosures. Do not claim unsupported features. ZIP uses correct archive format/category. Verify scanner did not overwrite fields after processing; restore only verified data.
5. Add approved YouTube watch URL under Embeds; confirm it plays and refers to this asset. A raw MP4 is not a YouTube embed; keep supplied local video per package standard. Do not publish or change video visibility from CGTrader.
6. Await all file rows and image processing. Work on other fields instead of idling. If a transfer is stalled, inspect its progress/state; do not refresh or repeat concurrently. Once the server explicitly shows a failed row, retry just that file, preserving all successful rows. Do not remove unrelated or ambiguous files.
7. Review the actual model-score tooltip. The tested 9.2–9.3 result used 20 ordered images, 20 tags, seven unique model formats / nine files, detailed description, real technical metadata and video embed. Check every criterion (format variety, previews, tags, description, embed; current UI is authoritative). Direct FBX + OBJ + STL triggered format criterion in a verified prior run; a ZIP containing OBJ alone did not. Use real additional formats only if technically appropriate; do not fake files or add repetitive images to reach a score. The score is not a guarantee of search rank or sales. If 9 is not achievable with honest existing deliverables, report exact unmet criteria and stop instead of cycling.
8. For a new draft, verify persistence after upload completion by reopening the same listing. For an existing published listing, do not reload and lose unsaved changes; confirm the current editor fields, leave Save for owner review, and distinguish editor score from persisted state. If Save explicitly approved, verify the actual saved record and storefront where applicable. Verify actual gallery order, chosen thumbnail, file names/statuses, price, title, description, tags, fields, embed and score.
9. Record the exact listing URL/ID, status, score and criterion evidence, file counts, gallery ordering, verified price and any limitations in a project-local journal. Return the exact link and next owner action. Never claim publication or a generated interactive viewer if not verified.

## Browser implementation notes

Use the connected authorized desktop/browser or supported connector if available. Prefer semantic accessible controls. On Windows the native file picker supports multiple quoted full paths; verify the files exist and selected target before confirming. For contenteditable title/description/URL, focused paste may work when accessibility value setting does not; read back values and restore clipboard. Select category, geometry, UV and license from actual list options. For prepended images, select the original contiguous group (click first, Shift-click last) and drag together before new items; inspect the displayed cards, verify primary and final image; temporarily zoom out only if useful and restore original zoom. Never click delete selected to reorder. UI can change; use live controls rather than fixed coordinates.

## Reference (check current official UI/rules)

- https://help.cgtrader.com/hc/en-us/articles/360015139237-How-to-publish-3D-models
- https://help.cgtrader.com/hc/en-us/articles/360015144717-How-to-increase-my-search-ranking
- https://www.cgtrader.com/pages/how-trending-models-work


## Shared preparation boundary

The shared template also prepares separate Fab and RenderHub handoffs. Do not use RenderHub packaging, tags, licenses, or media limits to change the CGTrader queue or score targets.
