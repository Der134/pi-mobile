"""Offline Windows replay of the fixed baseline. Requires existing Flutter package cache.
Usage: python replay_checks.py F:\path\to\new-empty-result-directory
Creates a fresh system Temp tree; does not overwrite original evidence.
"""
import hashlib,json,pathlib,subprocess,sys,tempfile,zipfile,os,time
here=pathlib.Path(__file__).resolve().parent
if len(sys.argv)!=2:raise SystemExit(__doc__)
out=pathlib.Path(sys.argv[1]).resolve()
if out.exists():raise SystemExit('Result directory already exists: '+str(out))
out.mkdir(parents=True)
root=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-replay-')).resolve()
repo=root/'repo';repo.mkdir()
tmp=root/'test-tmp';tmp.mkdir()
archive=here/'candidate-source.zip'
meta=json.loads((here/'candidate-archive.json').read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if sha(archive)!=meta['sha256']:raise SystemExit('source archive hash mismatch')
with zipfile.ZipFile(archive) as z:
 for item in z.infolist():
  q=pathlib.PurePosixPath(item.filename)
  if q.is_absolute() or '..' in q.parts or q.name.lower()=='auth.json':raise SystemExit('unsafe archive entry '+str(q))
 z.extractall(repo)
expected=json.loads((here/'candidate-before.json').read_text(encoding='utf8'))
for row in expected:
 p=repo.joinpath(*pathlib.PurePosixPath(row['path']).parts)
 if sha(p)!=row['sha256']:raise SystemExit('source mismatch '+str(p))
env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp),TMPDIR=str(tmp),DART_SUPPRESS_ANALYTICS='true')
flutter=r'F:\flutter-sdk\bin\flutter.bat'
dart=r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe'
pwsh=r'F:\Program Files\PowerShell\7\pwsh.exe'
app=repo/'app'
def run(name,cmd):
 start=time.time()
 with (out/(name+'.stdout')).open('wb') as stdout,(out/(name+'.stderr')).open('wb') as stderr:
  p=subprocess.run(cmd,cwd=app,env=env,stdout=stdout,stderr=stderr)
 result={'name':name,'argv':cmd,'cwd':str(app),'exit':p.returncode,'seconds':round(time.time()-start,3)}
 with (out/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(result)+'\n')
 print(json.dumps(result),flush=True)
 return p.returncode
lock=app/'pubspec.lock';before=lock.read_bytes()
if run('pub-get',[flutter,'pub','get','--offline','--enforce-lockfile']):raise SystemExit('pub get failed')
after=lock.read_bytes()
if before.replace(b'\r\n',b'\n')!=after.replace(b'\r\n',b'\n'):raise SystemExit('dependency lock changed')
lock.write_bytes(before)
codes=[run('analyze',[dart,'analyze']),run('logic',[pwsh,'-NoProfile','-File',str(repo/'tools/run-logic-tests.ps1')]),run('runtime',[flutter,'test','--no-pub','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','--reporter','expanded'])]
(out/'temp-path.txt').write_text(str(root),encoding='utf8')
(out/'result.json').write_text(json.dumps({'exit_codes':codes,'source_archive_sha256':meta['sha256'],'temp_root':str(root)},indent=2),encoding='utf8')
raise SystemExit(0 if all(x==0 for x in codes) else 1)
