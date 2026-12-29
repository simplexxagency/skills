import pathlib,struct,mmap,zlib,array,collections,json,hashlib,re,zipfile,sys
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as stream:
  for data in iter(lambda:stream.read(1<<20),b''):h.update(data)
 return h.hexdigest()
def audit_fbx(p):
 c=collections.Counter();refs=set();names=[];ngons=0
 with p.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as b:
  assert b[:18]==b'Kaydara FBX Binary'
  v=struct.unpack_from('<I',b,23)[0];fmt='<QQQB' if v>=7500 else '<IIIB';h=struct.calcsize(fmt)
  def values(pos,n,with_array=False):
   a=[]
   for _ in range(n):
    t=chr(b[pos]);pos+=1
    if t in 'SR':
     ln=struct.unpack_from('<I',b,pos)[0];pos+=4;a.append(b[pos:pos+ln].decode('utf8','replace') if t=='S' and ln<8192 else ln);pos+=ln
    elif t in 'fdlibc':
     size,enc,ln=struct.unpack_from('<III',b,pos);pos+=12
     if with_array and t=='i':
      ar=array.array('i');ar.frombytes(zlib.decompress(b[pos:pos+ln]) if enc else b[pos:pos+ln]);a.append(ar)
     else:a.append(size)
     pos+=ln
    else:
     f2={'Y':'h','C':'?','I':'i','F':'f','D':'d','L':'q'}[t];a.append(struct.unpack_from('<'+f2,b,pos)[0]);pos+=struct.calcsize('<'+f2)
   return a
  def walk(pos,lim,par=()):
   nonlocal ngons
   while pos+h<=lim:
    end,n,pl,nl=struct.unpack_from(fmt,b,pos)
    if end==0 or end>len(b) or end<=pos:break
    name=b[pos+h:pos+h+nl].decode();q=pos+h+nl;c[name]+=1
    if name=='Content' and par[-1:]==('Video',) and n and b[q:q+1]==b'R' and struct.unpack_from('<I',b,q+1)[0]>0:c['Embedded']+=1
    if name=='RelativeFilename' and par[-1:] in [('Video',),('Texture',)] and n: refs.add(str(values(q,n)[0]).replace('\\','/'))
    if name in ('Model','Material') and par==('Objects',):
     a=values(q,n);names.append(str(a[1]).split(chr(0))[0])
    if name=='PolygonVertexIndex':
     ar=values(q,n,True)[0];k=0
     for j in ar:
      k+=1
      if j<0:
       if k>4:ngons+=1
       k=0
    if q+pl<end-h:walk(q+pl,end,par+(name,))
    pos=end
  walk(27,len(b))
 return {'version':v,'embedded':c['Embedded'],'ngons':ngons,'texture_refs':sorted(refs),'smoothing_layers':c['LayerElementSmoothing'],'bad_names':[s for s in names if not re.fullmatch('[A-Za-z0-9_.-]+',s)]}
root=pathlib.Path(sys.argv[1])
for id in sys.argv[2:]:
 d=root/id
 try:
  prep=json.loads((d/'Preparation.json').read_text()); qa=json.loads((d/'Reimport_QA.json').read_text())
  assert qa['geometry_pass'] and prep['source_unchanged']
  assert not any(x['new_no_uv'] or x['new_no_material'] for x in qa['frames'].values())
  p=pathlib.Path(prep['output_fbx']); audit=audit_fbx(p)
  assert audit['version']>=7100 and audit['embedded']==0 and audit['ngons']==0 and not audit['bad_names']
  td=d/'Textures';maps={x for v in prep['materials'].values() for x in v.values()}
  assert all({'BaseColor','Roughness','Metalness','Normal_OpenGL'}<=set(x) for x in prep['materials'].values())
  for name in maps:
   t=td/name;h=t.open('rb').read(29);assert h[:8]==b'\x89PNG\r\n\x1a\n';w,hh=struct.unpack('>II',h[16:24]);assert w==hh and w>0 and w&(w-1)==0
   assert h[25]==(0 if any(s in name for s in ('_Roughness.png','_Metalness.png','_Opacity.png')) else 2),name
  missing=[x for x in audit['texture_refs'] if not (d/x).is_file()]
  assert not missing,missing[:8]
  # Package only the corrected FBX and external maps. No private paths or original source included.
  readme='CGTrader-compatible FBX export with external PBR texture files. Extract the complete archive to one folder; keep Textures beside the FBX. Original buyer files are preserved separately. Normal maps use OpenGL tangent-space convention. Constant surface properties are represented by uniform maps; no invented detail. Artistic faceting and animated control pivots may remain.\n'
  zp=d/(prep['asset']+'_CGT_Standard_FBX_Textures.zip')
  print('PACK',id,len(maps),flush=True)
  with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
   z.write(p,p.name)
   for name in sorted(maps):z.write(td/name,'Textures/'+name)
   z.writestr('README.txt',readme)
  with zipfile.ZipFile(zp) as z:assert z.testzip() is None
  audit.update({'maps':len(maps),'geometry_pass':True,'source_unchanged':True,'zip':str(zp),'zip_sha':sha(zp),'fbx_sha':sha(p),'zip_bytes':zp.stat().st_size,'status':'EXPORT_GATE_PASS_NOT_SERVER_CERTIFIED'})
  (d/'CGT_Export_Gate.json').write_text(json.dumps(audit,indent=2))
  print('PASS',id,str(zp),zp.stat().st_size,flush=True)
 except Exception as e:print('BLOCKED',id,repr(e),flush=True)
