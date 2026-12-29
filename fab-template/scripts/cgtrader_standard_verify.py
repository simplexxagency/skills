import bpy, sys, pathlib,json,re,collections,numpy as np,hashlib,struct,mmap,zipfile,math,zlib
from mathutils import Vector
old,new=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:][:2])
out=new.parent
info=json.loads((out/'Preparation.json').read_text())
frames=sorted(set(round(info['frame_range'][0]+i*(info['frame_range'][1]-info['frame_range'][0])/6) for i in range(7)))
def clean(s):return re.sub('[^A-Za-z0-9_.-]+','_',s).strip('_') or 'Object'
def read(p):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(p),use_anim=True)
 scene=bpy.context.scene; stuff={}
 for f in frames:
  scene.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); d={}
  for o in scene.objects:
   if o.type!='MESH':continue
   eo=o.evaluated_get(dg);m=eo.to_mesh();m.calc_loop_triangles()
   a=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',a); a=a.reshape(-1,3)
   w=np.array(eo.matrix_world);pos=a@w[:3,:3].T+w[:3,3]
   d[clean(o.name)]={'t':len(m.loop_triangles),'bounds':np.r_[pos.min(axis=0),pos.max(axis=0)].tolist(),'uv':len(m.uv_layers),'vertices':len(m.vertices),'ngons':sum(len(p.vertices)>4 for p in m.polygons),'mat':len(m.materials)}
   eo.to_mesh_clear()
  stuff[str(f)]=d
 return stuff,[(i.name,i.filepath,bool(i.packed_file)) for i in bpy.data.images if i.source=='FILE'],len(bpy.data.actions)
a,ai,aa=read(old);b,bi,ba=read(new)
result={'old':str(old),'new':str(new),'frames':{},'old_actions':aa,'new_actions':ba,'source_unchanged':info['source_unchanged']}
for f in a:
 x,y=a[f],b[f];same=set(x)&set(y); maxerr=max((np.max(np.abs(np.asarray(x[n]['bounds'])-np.asarray(y[n]['bounds']))) for n in same),default=999)
 result['frames'][f]={'old_meshes':len(x),'new_meshes':len(y),'old_triangles':sum(v['t'] for v in x.values()),'new_triangles':sum(v['t'] for v in y.values()),'unmatched_old':sorted(set(x)-set(y))[:10],'unmatched_new':sorted(set(y)-set(x))[:10],'max_matched_bounds_delta_m':float(maxerr),'new_ngons':sum(v['ngons'] for v in y.values()),'new_no_uv':sum(not v['uv'] for v in y.values()),'new_no_material':sum(not v['mat'] for v in y.values())}
result['geometry_pass']=all(d['old_meshes']==d['new_meshes'] and d['old_triangles']==d['new_triangles'] and d['max_matched_bounds_delta_m']<.0001 and not d['unmatched_old'] and not d['unmatched_new'] for d in result['frames'].values())
result['external_image_refs']=bi
(out/'Reimport_QA.json').write_text(json.dumps(result,indent=2))
print('REIMPORT',json.dumps(result['frames']), 'PASS',result['geometry_pass'], 'Actions',aa,ba,'IMAGES',len(bi),flush=True)
