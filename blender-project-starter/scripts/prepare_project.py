"""Create a new Blender project without launching any AI model."""
import argparse, base64, hashlib, json, os, re, shutil, subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
DESKTOP=Path.home()/'Desktop'
DEFAULT_SKILL_ROOTS=[Path.home()/'.agents'/'skills',Path.home()/'.codex'/'skills']
BASE_SKILLS=['Codex-global/create-3d-model','Codex-global/blender-modeling','Codex-global/blender-materials','Codex-global/blender-rendering','Agents-global/blender-python-api']
CHARACTER=['Agents-global/character-artist','Agents-global/scenario-blender-sculpting','Agents-global/scenario-blender-retopology']
GENERIC=['Codex-global/blender-pro-workflow']
QA_NAMES=['ASSET_PALETTE.md','asset_palette_guard.ps1','blender_joint_probe.py','structural_seam_guard.ps1','STRUCTURAL_SEAM_QA.md']
SUFFIXES={'.png','.jpg','.jpeg','.webp','.bmp','.tif','.tiff','.exr','.hdr'}

def locate_blender(explicit):
    if explicit:
        p=Path(explicit)
        if not p.is_file(): raise SystemExit('Blender executable not found')
        return str(p)
    x=shutil.which('blender')
    if x: return x
    candidates=list((Path(os.environ.get('ProgramFiles','C:/Program Files'))/'Blender Foundation').glob('Blender */blender.exe'))
    if not candidates: raise SystemExit('Pass --blender with the installed Blender executable')
    def version(p): return tuple(map(int,re.findall(r'\d+',p.parent.name)))
    return str(max(candidates,key=version))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--name',required=True); ap.add_argument('--kind',choices=['character','prop','environment'],required=True)
    group=ap.add_mutually_exclusive_group(required=True)
    group.add_argument('--reference',type=Path); group.add_argument('--reference-b64',type=Path)
    ap.add_argument('--original-name'); ap.add_argument('--sha256',required=True); ap.add_argument('--bytes',type=int,required=True)
    ap.add_argument('--brief',type=Path,required=True); ap.add_argument('--base',type=Path,default=DESKTOP); ap.add_argument('--blender')
    ap.add_argument('--skills-root',type=Path,action='append',help='Optional approved source of existing skills; repeat for multiple roots')
    ap.add_argument('--hooks-root',type=Path,help='Optional approved source of existing QA scripts')
    a=ap.parse_args()
    if not a.name.strip() or a.name!=a.name.strip() or re.search(r'[<>:"/\\|?*\x00-\x1f]',a.name) or a.name.endswith('.') or a.name in ('.','..'): raise SystemExit('Invalid project name')
    root=(a.base/a.name).resolve()
    if root.exists(): raise SystemExit('Project already exists; refusing overwrite')
    if not a.base.is_dir(): raise SystemExit('Base directory does not exist')
    if a.reference_b64 and not a.original_name: raise SystemExit('--original-name required with --reference-b64')
    source_name=a.original_name or a.reference.name
    # Only a single simple filename is accepted, never a path or traversal.
    if Path(source_name).name!=source_name or re.search(r'[<>:"/\\|?*\x00-\x1f]',source_name) or Path(source_name).suffix.lower() not in SUFFIXES:
        raise SystemExit('Invalid or unsupported original reference filename')
    if source_name.casefold()=='reference_manifest.json': raise SystemExit('Reserved filename')
    data=(base64.b64decode(b''.join(a.reference_b64.read_bytes().split()),validate=True) if a.reference_b64 else a.reference.read_bytes())
    actual=hashlib.sha256(data).hexdigest()
    if not re.fullmatch('[a-fA-F0-9]{64}',a.sha256) or len(data)!=a.bytes or actual!=a.sha256.lower(): raise SystemExit('Original SHA-256 or byte length mismatch; no files created')
    brief=a.brief.read_text(encoding='utf-8-sig').strip()
    if not brief: raise SystemExit('Brief is empty')
    blender=locate_blender(a.blender)
    root.mkdir()
    for d in ('Reference','Scripts','QA','.agents/skills','.codex/hooks'):
        (root/d).mkdir(parents=True)
    (root/'Reference'/source_name).write_bytes(data)
    blend_name=re.sub(r'[^\w.-]+','_',a.name,flags=re.UNICODE)+'.blend'
    if blend_name.startswith('.'): blend_name='Asset'+blend_name
    m={'project':a.name,'kind':a.kind,'filename':source_name,'bytes':len(data),'sha256':actual,'blend':blend_name,'status':'pending Blender packing'}
    mp=root/'Reference/REFERENCE_MANIFEST.json'; mp.write_text(json.dumps(m,indent=2),encoding='utf-8')
    copied=[]; missing=[]
    for rel in BASE_SKILLS+(CHARACTER if a.kind=='character' else GENERIC):
        roots=a.skills_root if a.skills_root is not None else DEFAULT_SKILL_ROOTS
        candidates=[candidate for r in roots for candidate in (r/rel,r/Path(rel).name)]
        src=next((candidate for candidate in candidates if (candidate/'SKILL.md').is_file()),None)
        if src is not None:
            shutil.copytree(src,root/'.agents/skills'/src.name); copied.append(src.name)
        else: missing.append(rel)
    hooks=[]
    for name in QA_NAMES:
        if a.hooks_root and (a.hooks_root/name).is_file(): shutil.copy2(a.hooks_root/name,root/'.codex/hooks'/name); hooks.append(name)
        else: missing.append(name)
    for name in ('scene.py','project_quality_guard.ps1','render_budget_guard.ps1','RENDER_BUDGET.md'):
        dest=root/('Scripts' if name.endswith('.py') else '.codex/hooks')/name
        shutil.copy2(HERE/name,dest)
    cmd='powershell.exe -NoProfile -NonInteractive -File "'+(root/'.codex/hooks/project_quality_guard.ps1').as_posix()+'"'
    media_cmd='powershell.exe -NoProfile -NonInteractive -File "'+(root/'.codex/hooks/render_budget_guard.ps1').as_posix()+'"'
    conf={'hooks':{event:[{'hooks':[{'type':'command','command':cmd,'timeout':10},{'type':'command','command':media_cmd,'timeout':10}]}] for event in ('SessionStart','UserPromptSubmit')}}
    (root/'.codex/hooks.json').write_text(json.dumps(conf,indent=2),encoding='utf-8')
    agents="""# Project rules
Read ASTRA_PROMPT.md and Reference/REFERENCE_MANIFEST.json before modeling. Use the original packed reference, not an approximation.
Use editable, named model collections. No unapproved simplification, unrelated scenes, or global changes. Maintain material and palette consistency. Check seams/contact and avoid visibly intersecting, floating or clipped parts. Use Blender viewport and geometry checks; only render a diagnostic still when a specific visual QA check cannot be resolved otherwise. Read .codex/hooks/RENDER_BUDGET.md and run its preflight before any media rendering. No unsolicited photos, video or frame sequences. Keep the canonical BLEND; do not export/publish unless asked.
The project quality guard supplies context and verifies the external file at session start and prompt submission. Native Codex may require hook trust. Palette/seam scripts are local QA resources; inspect their dependencies before using, and run relevant checks during modeling. Do not assume these hooks substitute for actual geometry/render QA.
"""
    prompt=f"""# Astra modeling prompt: {a.name}
Work only inside this project. Open {blend_name} and examine Reference/{source_name} and the original packed ASSET_REFERENCE. Read AGENTS.md and the relevant copied skills. Maintain original reference SHA and the studio/reference collections.
## Approved brief
{brief}

## Deliverable
Build the requested {a.kind} as a believable, detailed, editable Blender model matching the approved reference. Analyze silhouette, scale, proportions, unique features, palette, material response, and construction before modeling. Do not replace distinctive forms with generic boxes or simplify unless explicitly authorized. Unknown sides may be reconstructed consistently, but label assumptions. Use the appropriate topology/material/UV workflow for this type of asset, avoid accidental intersections, gaps, flipped normals and stray geometry. Keep organized meaningful object names. Do not duplicate final projects.
## Review
Inspect model in Blender viewport and compare with the original. Use only a necessary diagnostic still (one per unresolved visual issue) if viewport/geometry checks are insufficient. No unsolicited photos, videos, turntables, contact sheets or frame sequences. Read .codex/hooks/RENDER_BUDGET.md and run the preflight. Verify joins, geometry, materials, packed image/texture dependencies and clean opening of the final BLEND. State unresolved issues honestly. Do not export, publish, deploy or touch other projects. Save the final model to the single canonical BLEND.
"""
    readme=f"""# {a.name}
Starter only. No model geometry has been created and no AI model has been launched.
- {blend_name}: canonical scene with packed exact reference, camera and studio lighting.
- Reference: original file and SHA-256 manifest.
- ASTRA_PROMPT.md: tailored modeling handoff; show it before launching Astra.
- AGENTS.md: quality requirements.
- .agents/skills: {', '.join(copied) or 'none found'}.
- .codex/hooks: local integrity/context guard; reusable QA resources: {', '.join(hooks) or 'none found'}.
- Missing optional resources: {', '.join(missing) or 'none'}.
- Scripts and QA: reproducible scene creation and future QA outputs.
Native Codex may require approval of project-local hooks. Global settings are unchanged.
"""
    for name,content in [('AGENTS.md',agents),('ASTRA_PROMPT.md',prompt),('README.md',readme)]:
        (root/name).write_text(content,encoding='utf-8')
    flags=['--factory-startup','--threads','2','--python-exit-code','3']
    script=str(root/'Scripts/scene.py')
    # Create then reopen in a fresh Blender process; stop on any failure.
    subprocess.run([blender,'-b',*flags,'--python',script,'--',str(root),'create'],check=True)
    subprocess.run([blender,'-b',str(root/blend_name),*flags,'--python',script,'--',str(root),'verify'],check=True)
    print(json.dumps({'project':str(root),'blend':blend_name,'skills':copied,'qa_resources':hooks,'missing':missing,'verified':True},ensure_ascii=True))
if __name__=='__main__': main()
