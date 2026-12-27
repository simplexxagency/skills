# Proven Fab UI workflow (Windows)
Use the signed-in website, not a private API. Observe current UI labels; text may change. Windows UI Automation works in local Chrome as a fallback when a browser connector cannot use that signed-in session.

- Select the exact existing Fab tab (TabItem / SelectionItemPattern), never user tabs unrelated to Fab. Check document title and draft ID in the address bar before any write. Do not read credentials. If the user is using another tab, coordinate and limit focus changes to what is needed. Restore prior tab only if safe.
- From the listing record: Add new format > Choose a format > Blender/FBX/GLB/Additional files > Confirm selected option. This is format selection, not publication. Choose file via native file picker; verify basename and size before clicking its upload Confirm.
- The Upload your files modal blocks other edits while bytes transfer. After it closes, background preparing/extracting does not block the next Add new format. Don't wait for extraction before starting the next network transfer.
- Product title/description and technical spinners expose ValuePattern; radio groups contain Yes/No children (select scoped to exact group). Categories: search exact text, then select matching full path; confirm rendered category. Tags: search and wait for exact matching tag; click only if visible and verify "Remove <tag>". Confirm actual selected prices visually, not merely editable combobox values.
- Gallery Upload > Images / Videos / 3D models. Only choose the already validated media. For 3D models use separate gallery GLB less than 500 MB, never the buyer-format picker or Converted files. Inspect preview/rotation and preserve existing photo/video order.
- Native Open dialog: use its supported file-picker controls and approved path. Do not access chrome profiles/cookies. Confirm exactly the chosen filenames before upload.
- Once uploaded, verify file slot names and sizes. "We couldn't automatically generate technical details" can coexist with an accepted file: enter verified values manually. A processing error is not success. No duplicate upload until confirmed failed.
- Reopen exact draft before handoff. Do not touch Submit for review or Publish. Never click the "Convert files" button under auto-generated GLTF, GLB, USDZ.
- Stop when user says stop; do not force-click, rerun a possibly successful upload, or alter a draft the user has begun reviewing.

## Operational notes
Preserving driven morph animation across GLB/FBX, exporter RAM and server processing may take time. Validate UTF-8 docs and ZIP before sending. Overlap extraction with the next supported transfer to avoid unnecessary blocking. Never hardcode asset-specific values. The 3D gallery preview is a distinct under-500-MB media file, not an extra downloadable format.
