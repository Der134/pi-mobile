import pathlib,subprocess,json,hashlib,zipfile,tempfile,time,os,sys
root=pathlib.Path(r'F:\workspace\pi-mobile')
hand=root/'docs/pi-1.5-handoff';out=hand/'C3-R3';c1=hand/'C1-R2';prior=hand/'C3-R2/local-continuation'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def log(name,cmd,cwd,allow=False,env=None):
 t=time.time()
 try:
  p=subprocess.run([str(v) for v in cmd],cwd=cwd,env=env,capture_output=True,timeout=120)
  (out/(name+'.stdout')).write_bytes(p.stdout);(out/(name+'.stderr')).write_bytes(p.stderr)
  row={'name':name,'argv':list(map(str,cmd)),'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.time()-t,3)}
 except Exception as e:row={'name':name,'error':repr(e),'exit':None}
 with (out/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 print(name,row['exit'],flush=True)
 if row['exit']!=0 and not allow:raise RuntimeError(name+' failed')
 return row
if (out/'temp-path.txt').exists():raise SystemExit('existing run; preserve evidence')
log('environment',[r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe',hand/'lead/C3-R2-review/environment_probe.dart'],root)
log('adb-version',[r'D:\Android\sdk\platform-tools\adb.exe','version'],root,True)
log('adb-devices',[r'D:\Android\sdk\platform-tools\adb.exe','devices','-l'],root,True)
for name,repo in [('root',root),('app',root/'pipocket')]:
 log(name+'-head',['git','rev-parse','HEAD'],repo)
 log(name+'-status',['git','status','--porcelain=v1','-uall'],repo)
if (out/'app-head.stdout').read_text().strip()!='7182ed947b97aba909dd39858d0ac0455b53262f':raise RuntimeError('App HEAD drift, inspect before proceeding')
expected={'patches/C1-R2-chat-reducer.patch':'60da8e418618a90ae08aa9e1fecef46acaf1d6e512b695519c8d199cdd01c6aa','patches/C1-R2-tests.patch':'b9742a5c877875e51ad5f2c192e54e25654556ff2238f920323d83c0a096e7f7','patches/C1-v1-stable-partial-tool-results.patch':'e8bacb4737f27c4c831cf5f5a8361dda6a90ccf95fc0f38cb0f29c2c49c8cfe1','patches/replay-input-guard.patch':'3585dae7b3088362d5e45c133d7bf1779dfe1b752e629538deb02f175163d0ec'}
rows=[]
for entry in json.loads((c1/'SHA256.json').read_text(encoding='utf8')):
 path=pathlib.PurePosixPath(entry['path'].replace('\\','/'))
 if path.is_absolute() or '..' in path.parts:raise RuntimeError('unsafe manifest path '+str(path))
 if path.name.lower()=='auth.json' and not path.parts[0].startswith('settings-manager-'):
  rows.append({'path':str(path),'expected':entry['sha256'],'actual':None,'match':False,'reason':'auth origin not independently established; not read'})
  continue
 p=c1.joinpath(*path.parts)
 actual=sha(p) if p.is_file() else None
 rows.append({'path':str(path),'expected':entry['sha256'],'actual':actual,'match':actual==entry['sha256']})
(out/'c1r2-manifest-check.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf8')
bad=[x for x in rows if not x['match']]
print('C1-R2 manifest entries',len(rows),'mismatches',len(bad),flush=True)
for name,want in expected.items():
 got=sha(c1/name)
 if got!=want:raise RuntimeError('required patch hash mismatch '+name+' '+got)
archive=prior/'candidate-source.zip'
meta=json.loads((prior/'candidate-archive.json').read_text(encoding='utf8'))
if sha(archive)!=meta['sha256']:raise RuntimeError('candidate archive mismatch')
oldrows=json.loads((prior/'candidate-before.json').read_text(encoding='utf8'))
temp=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-R3-',dir=r'C:\Users\12648\AppData\Local\Temp')).resolve()
(out/'temp-path.txt').write_text(str(temp),encoding='utf8')
repo=temp/'repo';repo.mkdir();(temp/'test-tmp').mkdir()
with zipfile.ZipFile(archive) as z:
 for n in z.namelist():
  p=pathlib.PurePosixPath(n)
  if p.is_absolute() or '..' in p.parts or p.name.lower()=='auth.json':raise RuntimeError('unsafe zip')
 if z.testzip():raise RuntimeError('zip corruption')
 z.extractall(repo)
for e in oldrows:
 p=repo.joinpath(*pathlib.PurePosixPath(e['path']).parts)
 if not p.is_file() or sha(p)!=e['sha256']:raise RuntimeError('candidate archive mismatch '+e['path'])
required=['C3-INTERFACE.md','PATCHES.json','REPRO.md','CHANGED-FILES.json','c3/extension.ts','c3/faux-server.mjs','c3/image.png','c3/models.fixture.json']
required += list(expected)
for p in required:
 matches=[x for x in rows if x['path'].replace('\\','/')==p]
 if len(matches)!=1 or not matches[0]['match']:raise RuntimeError('required input mismatch '+p)
for name,patch in [('status',hand/'C3/status-tests.patch'),('c1v1',c1/'patches/C1-v1-stable-partial-tool-results.patch'),('guard',c1/'patches/replay-input-guard.patch')]:
 log('already-'+name,['git','apply','--reverse','--check',patch],repo)
base=repo/'app/lib/chat_reducer.dart'
if sha(base)!='426bf156e8ccffff887f5683caa9752fdf7148a6bc3a28bb09d184de3183d1c9':raise RuntimeError('C1 base not as expected')
for name in ('C1-R2-chat-reducer.patch','C1-R2-tests.patch'):
 patch=c1/'patches'/name
 log(name+'-check',['git','apply','--check',patch],repo)
 log(name+'-apply',['git','apply',patch],repo)
comparison=[]
for e in json.loads((c1/'CHANGED-FILES.json').read_text(encoding='utf8')):
 p=repo.joinpath(*pathlib.PurePosixPath(e['path']).parts); reference=c1/'files'/e['path']
 a=p.read_bytes();b=reference.read_bytes()
 comparison.append({'path':e['path'],'expected':e['afterSha256'],'actual':hashlib.sha256(a).hexdigest(),'byte_equal':a==b,'normalized_equal':a.replace(b'\r\n',b'\n')==b.replace(b'\r\n',b'\n')})
(out/'seven-files.json').write_text(json.dumps(comparison,indent=2),encoding='utf8')
if not all(x['normalized_equal'] for x in comparison):raise RuntimeError('seven files differ')
log('startup-independent-check',['git','apply','--check',hand/'lead/W4-followup/startup-candidate.patch'],repo,True)
print('candidate prepared:',str(repo),flush=True)
