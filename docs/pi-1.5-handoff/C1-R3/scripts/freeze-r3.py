from run import *
import datetime,re
def hashed(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
versions=json.loads((OUT/'VERSIONS.json').read_text());versions['nodeTypes']=json.loads((ROOT/'types/node_modules/@types/node/package.json').read_text())['version'];save('VERSIONS.json',versions)
p=ROOT/'docs-r3.py';p.write_text(p.read_text(encoding='utf8').replace('node22.19.0','node22.19.19'),encoding='utf8')
# Archive fresh reproduction's complete emitted evidence without depending on that temporary directory.
shutil.copytree(ROOT/'repro-validation/delivery',OUT/'repro-validation',dirs_exist_ok=False)
for name,args in [('node-version',[shutil.which('node'),'--version']),('dart-version',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','--version']),('python-version',[sys.executable,'--version'])]:
 r=run(name,args,ROOT);assert r['exitCode']==0
records=[]
for directory in ['engine150','engine130','runtime/agent/npm','types/node_modules']:
 items=[]
 for p in sorted((ROOT/directory).rglob('*')):
  if p.is_file():
   assert p.name.lower()!='auth.json';items.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashed(p)})
 name='FINAL-'+directory.replace('/','-')+'.json';save(name,items);records.append({'directory':directory,'files':len(items),'manifest':name,'manifestSha256':digest(OUT/name)})
for rel in ['app/.dart_tool/package_config.json','app/.dart_tool/package_graph.json','app/pubspec.lock','app/assets/engine/engine_manifest.json','app/assets/engine/pi.tgz']:
 p=ROOT/'baseline'/rel;records.append({'path':'baseline/'+rel,'bytes':p.stat().st_size,'sha256':hashed(p)})
save('FINAL-DEPENDENCIES.json',records)
source=json.loads((OUT/'FINAL-SOURCE-r3.json').read_text());assert all(hashed(ROOT/'baseline'/x['path'])==x['sha256'] for x in source)
for p in ROOT.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs','.ts'] and ('r3' in p.name or p.name in ['run.py','launch.py','bootstrap-r2.py']):shutil.copyfile(p,OUT/'scripts'/p.name)
# Record only observable differences. No process attribution for shared writes.
snapshot('end')
tracked=json.loads((SHARED/'docs/pi-1.5-handoff/C1/tracked-source.json').read_text(encoding='utf8'));changed=[]
for x in tracked:
 p=SHARED/'pipocket'/x['path'];actual=hashed(p) if p.is_file() else None
 if actual!=x['sha256']:changed.append({'path':x['path'],'before':x['sha256'],'after':actual})
inputDiff=[]
for x in json.loads((OUT/'ALL-INPUTS.json').read_text(encoding='utf8')):
 p=SHARED/x['path'];assert p.name.lower()!='auth.json';actual=hashed(p) if p.is_file() else None
 if actual!=x['sha256']:inputDiff.append({'path':x['path'],'before':x['sha256'],'after':actual})
save('END-STATE.json',{'timeUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sharedTrackedChanges':changed,'inputDrift':inputDiff,'finalMainSourceUnchanged':True,'notes':'No attribution of writers; no devices used; old denied directories untouched'})
assert not changed,changed
print('frozen',[(x.get('directory'),x.get('files')) for x in records if 'directory' in x],'inputDrift',len(inputDiff))
