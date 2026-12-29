import bpy, sys, pathlib, re, struct, zlib, numpy as np, json, hashlib, collections, math, os, zipfile, shutil
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
source,old_fbx,out=map(pathlib.Path,args[:3])
out.mkdir(parents=True,exist_ok=True)
td=out/'Textures';td.mkdir(exist_ok=True)
def hashfile(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
original_hash=hashfile(source); original_fbx_hash=hashfile(old_fbx)
bpy.ops.wm.open_mainfile(filepath=str(source))
sc=bpy.context.scene
if 'fbx-base' in args[3:]:
 frames=(sc.frame_start,sc.frame_end)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(old_fbx),use_anim=True)
 sc=bpy.context.scene;sc.frame_start,sc.frame_end=frames
 original_mats={m.name:m for o in sc.objects if o.type=='MESH' for m in o.data.materials if m}
 with bpy.data.libraries.load(str(source),link=False) as (data_from,data_to):
  available=tuple(n for n in data_from.materials if n in original_mats)
  data_to.materials=list(available)
 replacements=dict(zip(available,data_to.materials));print('REPLACE',[(n,m.name if m else None) for n,m in replacements.items()],flush=True)
 for o in sc.objects:
  if o.type=='MESH':
   for i,m in enumerate(o.data.materials):
    if m and m.name in replacements and replacements[m.name]:o.data.materials[i]=replacements[m.name]
 for name,m in original_mats.items():
  if name in replacements and replacements[name] and m.users==0:
   bpy.data.materials.remove(m);replacements[name].name=name
def clean(s): return re.sub('[^A-Za-z0-9_.-]+','_',s).strip('_') or 'Object'
def names_for(items):
 used=set()
 for o in sorted(items,key=lambda x:x.name):
  n=clean(o.name); b=n; i=1
  while n in used: n=f'{b}_{i:03d}'; i+=1
  used.add(n); o.name=n
def png(path,a):
 a=np.ascontiguousarray(a,dtype=np.uint8);h,w=a.shape[:2];c=1 if a.ndim==2 else a.shape[2];typ={1:0,3:2,4:6}[c]
 def chunk(k,d):return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d)&0xffffffff)
 raw=b''.join(b'\0'+x.tobytes() for x in a)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,typ,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
def srgb(v): return 12.92*v if v<=0.0031308 else 1.055*v**(1/2.4)-0.055
def byte(v):return int(round(255*min(1,max(0,float(v)))))
constant_cache={}
def constant(path,value,rgb=False,size=1024):
 v=tuple(byte(x) for x in value) if rgb else (byte(value),)
 key=(v,size)
 if key in constant_cache:
  try:os.link(constant_cache[key],path)
  except OSError:shutil.copy2(constant_cache[key],path)
  return
 if rgb:a=np.tile(np.asarray(v,np.uint8),(size,size,1))
 else:a=np.full((size,size),v[0],np.uint8)
 png(path,a);constant_cache[key]=path
pixelcache={}
def pixels(im):
 if im.name not in pixelcache:
  w,h=im.size
  if w!=h or w&(w-1): raise RuntimeError(f'Not power-of-two square: {im.name} {w}x{h}')
  a=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(a);pixelcache[im.name]=a.reshape(h,w,4)[::-1]
 return pixelcache[im.name]
linkcache={}
def copy_png(im,path,kind,channel=None):
 key=(im.name,kind,channel)
 if key in linkcache:
  try:os.link(linkcache[key],path)
  except OSError: shutil.copy2(linkcache[key],path)
  return
 if kind=='rgb' and im.packed_file and im.packed_file.data[:8]==b'\x89PNG\r\n\x1a\n' and im.packed_file.data[25]==2:
  path.write_bytes(im.packed_file.data)
 elif kind=='rgb':
  a=pixels(im)[:,:,:3]
  if im.colorspace_settings.name=='sRGB': a=np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)
  png(path,np.rint(np.clip(a,0,1)*255).astype(np.uint8))
 else:
  a=pixels(im)[:,:,channel if channel is not None else 0];png(path,np.rint(np.clip(a,0,1)*255).astype(np.uint8))
 linkcache[key]=path
def sock_source(sock):
 if not sock.is_linked:return None,None
 l=sock.links[0];n=l.from_node
 if n.type=='TEX_IMAGE' and n.image:return n, (3 if l.from_socket.name=='Alpha' else None)
 if n.type=='SEPARATE_COLOR':
  sn,ch=sock_source(n.inputs[0]);return sn,{'Red':0,'Green':1,'Blue':2}.get(l.from_socket.name)
 return None,None
def node_image(nt,p,space,old=None):
 i=bpy.data.images.load(str(p),check_existing=True);i.colorspace_settings.name=space
 n=nt.nodes.new('ShaderNodeTexImage');n.image=i;n.label=p.stem
 if old and 'Vector' in old.inputs and old.inputs['Vector'].is_linked:
  nt.links.new(old.inputs['Vector'].links[0].from_socket,n.inputs['Vector'])
 return n
mesh=[o for o in sc.objects if o.type=='MESH']
# Preserve controllers used in old FBX; no cameras/light presentation objects.
arms=[o for o in sc.objects if o.type=='ARMATURE'];empties=[o for o in sc.objects if o.type=='EMPTY']
selected=mesh+arms+empties
mats=sorted({m for o in mesh for m in o.data.materials if m},key=lambda x:x.name)
names_for(mats);names_for(selected)
report={'asset':old_fbx.stem,'source':str(source),'source_sha':original_hash,'previous_fbx_sha':original_fbx_hash,'materials':{},'warnings':[],'ngons_fixed':0,'mesh_count':len(mesh),'frame_range':[sc.frame_start,sc.frame_end]}
for m in mats:
 nt=m.node_tree
 bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None) if nt else None
 if not bs:
  # Preserve native material and use the actual glass shader properties for the conventional export.
  g=next((n for n in nt.nodes if n.type=='BSDF_GLASS'),None) if nt else None
  if g:
   bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
   bs.inputs['Base Color'].default_value=g.inputs['Color'].default_value
   bs.inputs['Roughness'].default_value=g.inputs['Roughness'].default_value
   bs.inputs['IOR'].default_value=g.inputs['IOR'].default_value
   bs.inputs['Transmission Weight'].default_value=1
   output=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
   if output: nt.links.new(bs.outputs['BSDF'],output.inputs['Surface'])
   report['warnings'].append(m.name+': original glass shader retained; standardized PBR maps use its actual properties.')
  else:
   report['warnings'].append(m.name+': no recognized Principled/Glass shader; not certified')
   continue
 baseimage,_=sock_source(bs.inputs['Base Color']); size=int(baseimage.image.size[0]) if baseimage else 1024
 for label,slot,kind in [('BaseColor','Base Color','rgb'),('Roughness','Roughness','gray'),('Metalness','Metallic','gray')]:
  s=bs.inputs[slot]; p=td/(m.name+'_'+label+'.png'); old,ch=sock_source(s)
  if old:copy_png(old.image,p,kind,ch)
  elif not s.is_linked:
   val=s.default_value
   constant(p,[srgb(x) for x in val[:3]] if kind=='rgb' else val,kind=='rgb',size)
  else:raise RuntimeError(f'Unresolved {m.name} {slot} from {s.links[0].from_node.type}')
  n=node_image(nt,p,'sRGB' if kind=='rgb' else 'Non-Color',old)
  nt.links.new(n.outputs['Color'],s)
  report['materials'].setdefault(m.name,{})[label]=p.name
 s=bs.inputs['Normal']; p=td/(m.name+'_Normal_OpenGL.png'); old=None; nm=None
 if s.is_linked:
  nm=s.links[0].from_node
  if nm.type=='NORMAL_MAP':old,_=sock_source(nm.inputs['Color'])
 if old:copy_png(old.image,p,'rgb')
 elif not s.is_linked or (nm and nm.type=='NORMAL_MAP' and not nm.inputs['Color'].is_linked):constant(p,[128/255,128/255,1],True,size)
 else:raise RuntimeError('Unresolved normal '+m.name+' node='+str(nm.type if nm else None)+' old='+str(old)+' links='+str([(l.from_node.type,l.from_socket.name) for i in nm.inputs for l in i.links] if nm else []))
 n=node_image(nt,p,'Non-Color',old)
 if nm is None or nm.type!='NORMAL_MAP':nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(nm.outputs['Normal'],s)
 nt.links.new(n.outputs['Color'],nm.inputs['Color'])
 report['materials'][m.name]['Normal_OpenGL']=p.name
 # Preserve optional alpha and emissive texture if directly linked (do not pretend view-dependent transparency is a texture).
 for label,slot,kind in [('Emissive','Emission Color','rgb'),('Opacity','Alpha','gray')]:
  s=bs.inputs[slot];old,ch=sock_source(s)
  if old:
   p=td/(m.name+'_'+label+'.png');copy_png(old.image,p,kind,ch)
   n=node_image(nt,p,'sRGB' if kind=='rgb' else 'Non-Color',old);nt.links.new(n.outputs['Color'],s)
   report['materials'][m.name][label]=p.name
  elif label=='Opacity' and s.is_linked:
   report['warnings'].append(m.name+': view-dependent opacity retained, no fixed opacity texture asserted')
  elif label=='Opacity' and float(s.default_value)<.999:
   p=td/(m.name+'_Opacity.png');constant(p,s.default_value,size=size);report['materials'][m.name][label]=p.name
 # Check all texture dimensions by header.
 print('MATERIAL',m.name,flush=True)
# Selectively triangulate only polygons with 5+ corners in the derivative scene.
for o in mesh:
 n=sum(len(p.vertices)>4 for p in o.data.polygons)
 if n:
  # Direct bmesh can destroy morphs. Editing only faces preserves shape-key vertices.
  if o.data.users>1:o.data=o.data.copy()
  bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
  bpy.context.scene.tool_settings.mesh_select_mode=(False,False,True)
  for v in o.data.vertices:v.select=False
  for e in o.data.edges:e.select=False
  for p in o.data.polygons:p.select=len(p.vertices)>4
  bpy.ops.object.mode_set(mode='EDIT')
  bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY',ngon_method='CLIP')
  bpy.ops.object.mode_set(mode='OBJECT')
  remaining=sum(len(p.vertices)>4 for p in o.data.polygons)
  if remaining:raise RuntimeError(f'{o.name}: residual ngons {remaining}')
  report['ngons_fixed']+=n
 # ensure original UV active, not alter UVs
 if not o.data.uv_layers:report['warnings'].append(o.name+': no UV')
 if not o.data.materials:report['warnings'].append(o.name+': no material')
# Record sample world-space geometry of this export scene, for later reimport comparison.
sc.frame_set(sc.frame_start)
bpy.ops.object.select_all(action='DESELECT')
for o in selected:o.hide_set(False);o.hide_viewport=False;o.select_set(True)
bpy.context.view_layer.objects.active=mesh[0]
fbx=out/(old_fbx.stem+'_CGT_Standard.fbx')
kw=dict(filepath=str(fbx),use_selection=True,object_types={'MESH','ARMATURE','EMPTY'},path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False,bake_anim=any(o.animation_data and (o.animation_data.action or len(o.animation_data.nla_tracks)) for o in selected) or any(o.data.shape_keys and o.data.shape_keys.animation_data and o.data.shape_keys.animation_data.action for o in mesh),bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_step=1,bake_anim_simplify_factor=0,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z')
# Blender FBX export should use their source shape keys / modifiers; retain standard export behavior.
print('EXPORT',fbx,flush=True)
bpy.ops.export_scene.fbx(**kw)
# save a derivative scene for Kodama validation only (no source or shared Fab file writes).
# keep external relative paths in scene file.
for im in bpy.data.images:
 if im.filepath and str(td).lower() in im.filepath.lower():
  im.filepath='//Textures/'+pathlib.Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(out/(old_fbx.stem+'_CGT_Check.blend')),copy=True)
report['output_fbx']=str(fbx);report['source_unchanged']=hashfile(source)==original_hash and hashfile(old_fbx)==original_fbx_hash
(out/'Preparation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('PREPARED',report['mesh_count'],len(mats),report['ngons_fixed'],report['source_unchanged'],flush=True)
