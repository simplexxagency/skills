import bpy, sys, math, hashlib, json
from pathlib import Path
from mathutils import Vector
root=Path(sys.argv[sys.argv.index('--')+1]); mode=sys.argv[sys.argv.index('--')+2]
manifest_path=root/'Reference'/'REFERENCE_MANIFEST.json'
m=json.loads(manifest_path.read_text(encoding='utf-8'))
photo=root/'Reference'/m['filename']
blend=root/m['blend']
def check_bytes(data):
    assert len(data)==m['bytes'] and hashlib.sha256(data).hexdigest()==m['sha256'], 'Original reference mismatch'
def verify():
    check_bytes(photo.read_bytes())
    ref=bpy.data.objects['ASSET_REFERENCE']
    im=ref.data
    assert im and im.packed_file, 'Packed image missing'
    check_bytes(im.packed_file.data)
    assert list(im.size)==m['dimensions'] and min(im.size)>0
    assert ref.hide_render and bpy.context.scene.camera
    assert not any(o.type=='MESH' for o in bpy.context.scene.objects), 'Not a blank starter'
    for key in ('AGENTS.md','ASTRA_PROMPT.md','README.md','REFERENCE_MANIFEST.json'):
        assert bpy.data.texts.get(key), key
    assert m['status']=='packed and sha256 verified'
    print('STARTER_VERIFIED', m['sha256'], list(im.size), flush=True)
if mode=='verify':
    verify()
else:
    assert mode=='create'
    check_bytes(photo.read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1
    for name in ('MODEL','DETAIL','STUDIO','REFERENCE'):
        c=bpy.data.collections.new(name); scene.collection.children.link(c)
    studio=bpy.data.collections['STUDIO']; refs=bpy.data.collections['REFERENCE']
    im=bpy.data.images.load(str(photo),check_existing=False)
    assert min(im.size)>0, 'Could not decode reference'
    im.name='ASSET_REFERENCE'; im.pack()
    check_bytes(im.packed_file.data)
    im.filepath='//Reference/'+m['filename']
    ref=bpy.data.objects.new('ASSET_REFERENCE',None); refs.objects.link(ref)
    ref.empty_display_type='IMAGE'; ref.data=im; ref.empty_display_size=3
    ref.rotation_euler=(math.pi/2,0,0); ref.location=(0,1.2,1.5)
    ref.color=(1,1,1,.65); ref.empty_image_depth='FRONT'; ref.hide_render=True
    ref['status']='Original packed, verified against source SHA-256'
    def point(o,target=(0,0,1.4)):
        o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    for name,coords,power,color,size in [('Key',(-3,-4,5),680,(1,.88,.76),3.2),('Fill',(3,-2,3),280,(.75,.85,1),3.3),('Rim',(-1,3,4.2),850,(.85,.93,1),2.9)]:
        data=bpy.data.lights.new(name,'AREA'); data.energy=power; data.shape='DISK'; data.size=size; data.color=color
        o=bpy.data.objects.new(name,data); studio.objects.link(o); o.location=coords; point(o)
    cam=bpy.data.cameras.new('Hero Camera'); o=bpy.data.objects.new('Hero Camera',cam); studio.objects.link(o); o.location=(.75,-7.4,2.6); point(o); cam.lens=52; scene.camera=o
    scene.world=bpy.data.worlds.new('Studio World'); scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.13,.16,.18,1); bg.inputs[1].default_value=.30
    scene.render.engine='CYCLES'; scene.cycles.samples=64; scene.cycles.use_denoising=True
    w,h=im.size; factor=1536/max(w,h); scene.render.resolution_x=max(4,round(w*factor)); scene.render.resolution_y=max(4,round(h*factor))
    scene.render.resolution_percentage=100; scene.render.image_settings.file_format='PNG'; scene.render.filepath='//QA/Hero.png'; scene.view_settings.view_transform='AgX'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_rotation=o.rotation_euler.to_quaternion()
                area.spaces.active.region_3d.view_location=(0,0,1.5); area.spaces.active.region_3d.view_distance=6.5
    m['dimensions']=list(im.size); m['status']='packed and sha256 verified'
    manifest_path.write_text(json.dumps(m,indent=2),encoding='utf-8')
    for filename in ('AGENTS.md','ASTRA_PROMPT.md','README.md','Reference/REFERENCE_MANIFEST.json'):
        t=bpy.data.texts.new(Path(filename).name); t.write((root/filename).read_text(encoding='utf-8'))
    bpy.context.preferences.filepaths.save_version=0
    verify(); bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
