import sys,bpy,pathlib,json,os
root=pathlib.Path(sys.argv[sys.argv.index('--')+1])
out=pathlib.Path(sys.argv[sys.argv.index('--')+2])
sys.path.insert(0,str(root/'checker_deps'));os.environ['MAGICK_HOME']=str(root/'Kodama_Official'/'kodama'/'kodama-requirements'/'imagemagick');os.environ['MAGICK_CODER_MODULE_PATH']=str(pathlib.Path(os.environ['MAGICK_HOME'])/'modules'/'coders');os.environ['MAGICK_CONFIGURE_PATH']=os.environ['MAGICK_HOME'];dll=os.add_dll_directory(os.environ['MAGICK_HOME']);sys.path.insert(0,str(root/'Kodama_Official'/'kodama'/'kodama-requirements'))
sys.modules['bpy_types']=bpy.types
from cgtcheck.runners import CheckRunner
from cgtcheck import metadata
from cgttex.patterns import PATTERN_TEMPLATES
CheckRunner.import_dcc_checks('Blender')
info=json.loads((out/'Preparation.json').read_text()); fbx=pathlib.Path(info['output_fbx'])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(fbx),use_anim=True)
mapping={'BaseColor':'color','Roughness':'roughness','Metalness':'metallic','Normal_OpenGL':'normal','Emissive':'emission','Opacity':'opacity'}
mat_tex={m:{mapping[k]:[str(out/'Textures'/v)] for k,v in files.items()} for m,files in info['materials'].items()}
keys=['noNgons','facetedGeometry','zeroAngleFaceCorners','zeroLengthEdge','zeroFaceArea','nonManifoldVertices','nonManifoldFaces','noBadContiguousEdges','uvUnwrappedObjects','zeroUvFaceArea','overlappedUvPerUVIsland','textureAspectRatio','textureResolutionNotPowerOf2','inconsistentTexResInMaterial','requiredImageMode','recommendedTexturesNaming','noMaterialsWithoutBasicTextures','missingRequiredTextures','allowedCharacters','uniqueMeshNames','uniqueMaterialNames','fbxFormat','embeddedTexturesFbx','noMoreThanOneTexturePerType','topLevelZeroPosition','centeredGeometryBoundingBox','centeredChildPivots','dccResetTransforms','dccObjectTypes']
spec={k:{'enabled':k in keys,'type':'warning'} for k in metadata.checks}
spec['requiredImageMode']['parameters']=metadata.checks['requiredImageMode'].params['parameters']
runner=CheckRunner(spec,{'tex_paths':mat_tex,'input_file':str(fbx),'tex_spec':PATTERN_TEMPLATES['cgtstandard'],'input_dir':str(out)},dcc='Blender')
print('RUN_CHECKS',len(keys),flush=True)
results=[]
try:
 for r in runner.run_all_report_per_check():
  key=r.get('identifier') or r.get('key');print('CHECK',key,r.get('passed'), ('EXCEPTION '+str(r.get('exception'))) if r.get('exception') else '',flush=True)
  results.append(r)
except Exception as exc:print('COMPATIBILITY_EXCEPTION',repr(exc),flush=True)
(out/'Kodama_Offline_Checks.json').write_text(json.dumps(results,default=str,indent=2),encoding='utf8')
print('DONE',len(results),sum(bool(r.get('passed')) for r in results),flush=True)
