"""Windows offline replay. Usage: python replay_combined.py <new-result-directory>.
Creates a new system Temp tree and does not overwrite previous evidence.
Requires the original C1 archives and the cached Flutter dependencies.
"""
import pathlib,sys,tempfile,zipfile,json,hashlib,subprocess,os,time
here=pathlib.Path(__file__).resolve().parent
if len(sys.argv)!=2:raise SystemExit(__doc__)
out=pathlib.Path(sys.argv[1]).resolve()
if out.exists():raise SystemExit('result directory must not exist')
out.mkdir(parents=True)
temp=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-R3-replay-')).resolve()
repo=temp/'repo';repo.mkdir();tmp=temp/'test-tmp';tmp.mkdir()
support=temp/'settings-support';support.mkdir();evidence=out/'settings-host-evidence';evidence.mkdir()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
archive=here/'candidate-source.zip';meta=json.loads((here/'candidate-archive.json').read_text())
if sha(archive)!=meta['sha256']:raise SystemExit('archive hash mismatch')
with zipfile.ZipFile(archive) as z:
 if z.testzip():raise SystemExit('archive corrupt')
 for n in z.namelist():
  q=pathlib.PurePosixPath(n)
  if q.is_absolute() or '..' in q.parts or q.name.lower()=='auth.json':raise SystemExit('unsafe archive')
 z.extractall(repo)
rows=json.loads((here/'source-before.json').read_text())
for row in rows:
 p=repo.joinpath(*pathlib.PurePosixPath(row['path']).parts)
 if not p.is_file() or sha(p)!=row['sha256']:raise SystemExit('source mismatch '+row['path'])
c1=here.parent.parent/'C1';inputs=json.loads((here/'old-replay-inputs.json').read_text())
for row in inputs:
 p=c1.joinpath(*pathlib.PurePosixPath(row['path']).parts)
 if sha(p)!=row['expected']:raise SystemExit('replay fixture mismatch '+row['path'])
app=repo/'app';dart=r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe';flutter=r'F:\flutter-sdk\bin\flutter.bat';pwsh=r'F:\Program Files\PowerShell\7\pwsh.exe'
env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp),TMPDIR=str(tmp),DART_SUPPRESS_ANALYTICS='true',C1_R2_SUPPORT=str(support),C1_R2_EVIDENCE=str(evidence))
def run(name,cmd):
 t=time.time()
 with (out/(name+'.stdout')).open('wb') as a,(out/(name+'.stderr')).open('wb') as b:
  p=subprocess.run(list(map(str,cmd)),cwd=app,env=env,stdout=a,stderr=b)
 row={'name':name,'argv':list(map(str,cmd)),'cwd':str(app),'exit':p.returncode,'seconds':round(time.time()-t,3)}
 with (out/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True);return p.returncode
lock=app/'pubspec.lock';original=lock.read_bytes()
if run('pub-get',[flutter,'pub','get','--offline','--enforce-lockfile']):raise SystemExit('pub get failed')
if lock.read_bytes().replace(b'\r\n',b'\n')!=original.replace(b'\r\n',b'\n'):raise SystemExit('lock drift')
lock.write_bytes(original)
codes={}
codes['multi-six']=run('multi-six',[dart,'run','test/logic/multi_tool_frames_test.dart'])
for x in ('a','a-v2','a-fresh','a-image'):codes['replay-'+x]=run('replay-'+x,[dart,'run','test/logic/c1_stream_replay.dart',c1/x])
empty=temp/'empty';empty.mkdir();codes['empty']=run('empty',[dart,'run','test/logic/c1_stream_replay.dart',empty])
codes['analyze']=run('analyze',[dart,'analyze'])
codes['logic']=run('logic',[pwsh,'-NoProfile','-File',repo/'tools/run-logic-tests.ps1'])
codes['runtime']=run('runtime',[flutter,'test','--no-pub','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','test/host/settings_manager_host.dart','test/runtime/composer_overflow_test.dart','--reporter','expanded'])
drift=[row['path'] for row in rows if not (repo/row['path']).is_file() or sha(repo/row['path'])!=row['sha256']]
good=all(v==0 for k,v in codes.items() if k!='empty') and codes['empty']!=0 and not drift
(out/'result.json').write_text(json.dumps({'codes':codes,'source_drift':drift,'temp':str(temp),'success':good},indent=2),encoding='utf8')
raise SystemExit(0 if good else 1)
