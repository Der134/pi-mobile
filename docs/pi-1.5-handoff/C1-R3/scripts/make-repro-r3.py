from run import *
R2=SHARED/'docs/pi-1.5-handoff/C1-R2'
s=(ROOT/'patch-validation-bootstrap-v2/scripts/bootstrap-r2.py').read_text(encoding='utf8')
s+='''
# R3 continuation. The packet and original roots are evidence; never reuse their output directories.
r3=Path(sys.argv[4]).resolve()
records=json.loads((r3/'SHA256.json').read_text(encoding='utf-8-sig'))
for record in records:
 p=r3/record['path'];assert p.name.lower()!='auth.json';assert sha(p)==record['sha256'],str(p)
for package in ['pi-mcp','pi-codemode','pi-tui']:
 archive=r3/'upstream-types-r3'/(package+'.tgz');metadata=json.loads((r3/'upstream-types-r3'/(package+'.metadata.json')).read_text())
 assert 'sha512-'+base64.b64encode(hashlib.sha512(archive.read_bytes()).digest()).decode()==metadata['dist']['integrity']
 dest=modules/'@earendil-works'/package
 # These SDK packages may already have a runtime copy. Their published declaration archive is authoritative for this type test.
 dest.mkdir(parents=True,exist_ok=True)
 with tarfile.open(archive) as t:
  for member in t.getmembers():
   if '/' not in member.name:continue
   member.name='/'.join(member.name.split('/')[1:]);assert Path(member.name).name.lower()!='auth.json';t.extract(member,dest,filter='data')
original=json.loads((r3/'VERSIONS.json').read_text())['isolatedRoot']
for folder,dest in [('scripts',root),('types',root/'types')]:
 for p in (r3/folder).iterdir():
  if p.is_file() and p.suffix in ['.py','.mjs','.ts','.mts','.json']:
   data=p.read_text(encoding='utf8').replace(original,root.as_posix())
   (dest/p.name).write_text(data,encoding='utf8')
print(json.dumps({'status':'C1-R3 initialized','nodeTypesIndexExists':(modules/'@types/node/index.d.ts').exists(),'packetVerified':len(records)}))
assert (modules/'@types/node/index.d.ts').is_file()
'''
(ROOT/'bootstrap-r3.py').write_text(s,encoding='utf8')
save('VERSIONS.json',{'isolatedRoot':ROOT.as_posix(),'sourceCommit':'f9a26365568127461c47a07a37dcb42c140a3ac5','appHead':'7182ed947b97aba909dd39858d0ac0455b53262f','assetVersion':13,'piVersion':'1.5.0','piSha256':digest(ROOT/'baseline/app/assets/engine/pi.tgz'),'typescript':'7.0.2','typebox':'1.3.27','nodeTypes':'22.19.19','sdkVersion':'1.5.0','appProductDeltaThisRound':False})
for p in [ROOT/'bootstrap-r3.py',ROOT/'rerun-types-r3.py',ROOT/'rerun-probes-r3.py',ROOT/'make-repro-r3.py']:
 shutil.copyfile(p,OUT/'scripts'/p.name)
for p in (ROOT/'types').iterdir():
 if p.is_file() and ('r3' in p.name or p.name in ['sdk-negative.ts','tsconfig-sdk-negative.json']):shutil.copyfile(p,OUT/'types'/p.name)
save('SHA256.json',[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='SHA256.json'])
