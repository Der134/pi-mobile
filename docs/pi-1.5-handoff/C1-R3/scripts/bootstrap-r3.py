import os,sys,json,hashlib,shutil,tarfile,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent; packet=Path(sys.argv[1]).resolve(); shared=Path(sys.argv[2]).resolve()
assert str(root).lower().startswith(str(Path(os.environ['TEMP']).resolve()).lower()+os.sep.lower()),'Reproduction must be in a fresh system temp directory'
assert not (root/'baseline').exists(),'Refuse to overwrite an existing reproduction'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
inputs={r['path']:r['sha256'] for r in json.loads((packet/'INPUTS.json').read_text(encoding='utf-8-sig'))}
tracked=json.loads((packet/'tracked-source.json').read_text(encoding='utf-8-sig'))
logs=root/'delivery/logs';logs.mkdir(parents=True,exist_ok=True)
def command(name,args,cwd):
 r=subprocess.run(args,cwd=cwd,capture_output=True);(logs/(name+'.stdout')).write_bytes(r.stdout);(logs/(name+'.stderr')).write_bytes(r.stderr);(logs/(name+'.json')).write_text(json.dumps({'command':list(map(str,args)),'cwd':str(cwd),'exitCode':r.returncode},indent=2),encoding='utf-8');assert r.returncode==0,name
command('shared-head',['git','rev-parse','HEAD'],shared/'pipocket');assert (logs/'shared-head.stdout').read_text().strip()=='7182ed947b97aba909dd39858d0ac0455b53262f'
for r in tracked:
 p=shared/'pipocket'/r['path'];assert p.name.lower()!='auth.json';assert sha(p)==r['sha256'],r['path'];q=root/'baseline'/r['path'];q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
steps=[('W3/W3-text.patch',False),('W4/patches/app-proto/app-proto.patch',True),('lead/W4-followup/stable-fixes.patch',True)]
for i,(rel,crlf) in enumerate(steps):
 p=shared/'docs/pi-1.5-handoff'/rel;assert sha(p)==inputs[p.relative_to(shared).as_posix()]
 for mode in ['check','apply']:command('baseline-'+str(i)+'-'+mode,['git','-c','core.autocrlf='+str(crlf).lower(),'apply']+(['--check'] if mode=='check' else [])+[str(p)],root/'baseline')
 if i==0:
  candidate=shared/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz';assert sha(candidate)=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c';shutil.copyfile(candidate,root/'baseline/app/assets/engine/pi.tgz')
 manifest=json.loads((root/'baseline/app/assets/engine/engine_manifest.json').read_text(encoding='utf-8-sig'));assert manifest=={'assetVersion':13,'piVersion':'1.5.0'};assert sha(root/'baseline/app/assets/engine/pi.tgz')=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
p=packet/'patches/C1-v1-stable-partial-tool-results.patch';versions=json.loads((packet/'VERSIONS.json').read_text());assert sha(p)==versions['patchSha256']
for mode in ['check','apply']:command('C1-'+mode,['git','-c','core.autocrlf=false','apply']+(['--check'] if mode=='check' else [])+[str(p)],root/'baseline')
for r in json.loads((packet/'CHANGED-FILES.json').read_text()):assert sha(root/'baseline'/r['path'])==r['afterSha256']
for v,archive in [('150',root/'baseline/app/assets/engine/pi.tgz'),('130',shared/'pipocket/app/assets/engine/pi.tgz')]:
 assert sha(archive)==versions['pi'+v+'Sha256'];dest=root/('engine'+v);dest.mkdir()
 with tarfile.open(archive) as t:t.extractall(dest,filter='data')
for sub in ['agent/extensions','home','cwd','tmp']:(root/'runtime'/sub).mkdir(parents=True,exist_ok=True)
archive=packet/'fixtures/w1-fixed-npm.tar.gz';info=json.loads((packet/'fixtures/w1-fixed-npm.verification.json').read_text());assert sha(archive)==info['sha256']
with tarfile.open(archive) as t:
 assert all(Path(m.name).name.lower()!='auth.json' for m in t.getmembers());t.extractall(root/'runtime/agent/npm',filter='data')
for r in json.loads((packet/'w1-dependencies.json').read_text()):assert sha(root/'runtime/agent/npm'/r['path'])==r['sha256']
shutil.copyfile(packet/'fixtures/probe-faux.ts',root/'runtime/agent/extensions/probe-faux.ts')
shutil.copytree(packet/'images',root/'delivery/images')
config=shared/'pipocket/app/.dart_tool/package_config.json';record=json.loads((packet/'dart-package-config-input.json').read_text());assert sha(config)==record['sha256'];(root/'baseline/app/.dart_tool').mkdir();shutil.copyfile(config,root/'baseline/app/.dart_tool/package_config.json')
print(json.dumps({'root':str(root),'status':'initialized','baselineManifest':manifest,'node':shutil.which('node'),'noUserAuthAccess':True},indent=2))

ORIGINAL_ROOT='C:/Users/12648/AppData/Local/Temp/pipocket-C1-R2-4a249bca66324348b2401c7337643747'

r2=Path(sys.argv[3]).resolve()
for label,patch,autocrlf in [('guard',r2/'patches/replay-input-guard.patch',True),('product-r2',r2/'patches/C1-R2-chat-reducer.patch',True),('tests-r2',r2/'patches/C1-R2-tests.patch',True)]:
 records={x['path']:x['sha256'] for x in json.loads((r2/'PATCHES.json').read_text())};assert sha(patch)==records[patch.relative_to(r2).as_posix()]
 for mode in ['check','apply']:command(label+'-'+mode,['git','-c','core.autocrlf='+str(autocrlf).lower(),'apply']+(['--check'] if mode=='check' else [])+[str(patch)],root/'baseline')
for entry in json.loads((r2/'CHANGED-FILES.json').read_text()):assert sha(root/'baseline'/entry['path'])==entry['afterSha256']
graph=shared/'pipocket/app/.dart_tool/package_graph.json';record=json.loads((r2/'flutter-package-graph-input.json').read_text());assert sha(graph)==record['sha256'];shutil.copyfile(graph,root/'baseline/app/.dart_tool/package_graph.json')
# Never fetch dependencies implicitly. Rebuild the isolated type check tree from archived, integrity-verified packages.
modules=root/'types/node_modules';modules.mkdir(parents=True)
for archiveName,packageName in [('typescript','typescript'),('typescript-win32-x64','@typescript/typescript-win32-x64'),('earendil-works__pi-coding-agent','@earendil-works/pi-coding-agent'),('earendil-works__pi-ai','@earendil-works/pi-ai'),('earendil-works__pi-agent-core','@earendil-works/pi-agent-core'),('earendil-works__pi-schema','@earendil-works/pi-schema'),('typebox','typebox'),('types__node','@types/node')]:
 import base64
 archive=r2/'upstream'/(archiveName+'.tgz');metadata=json.loads((r2/'upstream'/(archiveName+'.metadata.json')).read_text());assert 'sha512-'+base64.b64encode(hashlib.sha512(archive.read_bytes()).digest()).decode()==metadata['dist']['integrity']
 dest=modules/packageName;dest.mkdir(parents=True)
 with tarfile.open(archive) as t:
  for member in t.getmembers():
   if '/' not in member.name:continue
   member.name='/'.join(member.name.split('/')[1:]);assert Path(member.name).name.lower()!='auth.json';t.extract(member,dest,filter='data')
engine=root/'engine150/pi-apk/node_modules'
for p in engine.iterdir():
 if not p.is_dir():continue
 if p.name.startswith('@'):
  for q in p.iterdir():
   target=modules/p.name/q.name
   if not target.exists():target.parent.mkdir(exist_ok=True);shutil.copytree(q,target)
 elif not (modules/p.name).exists():shutil.copytree(p,modules/p.name)
for item in (r2/'types').iterdir():
 if item.is_file() and item.suffix in ['.ts','.mjs','.json']:
  text=item.read_text(encoding='utf8').replace(ORIGINAL_ROOT,root.as_posix()).replace(ORIGINAL_ROOT.replace('/','\\'),str(root).replace('\\','\\\\'))
  # Source imports use file:/// paths with this original root; map them to the new isolated tree.
  (root/'types'/item.name).write_text(text,encoding='utf8')
shutil.copytree(r2/'photo-pipeline',root/'delivery/photo-pipeline')
shutil.copytree(r2/'public-images',root/'delivery/public-images')
shutil.copytree(r2/'c3',root/'delivery/c3')
for p in (r2/'scripts').iterdir():
 if p.suffix in ['.py','.mjs','.ts']:shutil.copyfile(p,root/p.name)
print(json.dumps({'status':'C1-R2 product/test bytes reproduced','sourceManifestCount':len(json.loads((r2/'CHANGED-FILES.json').read_text())),'noNetwork':True}))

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
