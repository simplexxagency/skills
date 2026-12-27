# fab-draft-uploader
Portable skill for preparing verified Fab publisher drafts with explicit owner authorization.

- SKILL.md: task rules and fast upload pipeline; exactly four buyer formats; gallery preview required.
- `../fab-template/SKILL.md`: first-stage full Fab package production; `../fab-template/scripts/handoff.py verify --project <Asset>` reuses the verified local handoff without repeating heavy QA. Prepare-only requests stop before uploader/browser actions.
- references/windows-ui-automation.md: tested website interaction pattern.
- scripts/preflight.py: local read-only package inspection and upload manifest, no network or browser side effects.
- tests/test_preflight.py: offline tests.

Usage:
```powershell
python scripts/preflight.py "C:\path\Fab_Package" --preview "C:\path\Gallery_Preview.glb"
python -m unittest discover -s tests -v
```
Use --deep for CRC and content comparison against local package files, especially after edits. This does not replace Blender reimport/material/animation QA. Never auto-submit. Final publishing is owner-only. Use only after explicit asset-specific authorization and preserve user control of review and submission.
