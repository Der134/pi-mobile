import os,subprocess,pathlib,time,json,hashlib
OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\local-continuation')
ROOT=pathlib.Path((OUT/'temp-path.txt').read_text().strip()); REPO=ROOT/'repo'; APP=REPO/'app'
DART=pathlib.Path(r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe')
FLUTTER=pathlib.Path(r'F:\flutter-sdk\bin\flutter.bat')
POWERSHELL=pathlib.Path(r'F:\Program Files\PowerShell\7\pwsh.exe')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def record(name,argv,cwd,env):
 start=time.time();print('START',name,flush=True)
 with (OUT/(name+'.stdout')).open('wb') as o,(OUT/(name+'.stderr')).open('wb') as e:
  try:p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=o,stderr=e); code=p.returncode
  except Exception as x: code=None; e.write(str(x).encode())
 data={'name':name,'argv':list(map(str,argv)),'cwd':str(cwd),'exit':code,'seconds':round(time.time()-start,3)}
 with (OUT/'checks.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(data,ensure_ascii=False)+'\n')
 print('END',name,'exit',code,'seconds',data['seconds'],flush=True)
 return code
def inventory(name):
 skip={'.git','.dart_tool','build','.gradle'}
 rows=[]
 for p in REPO.rglob('*'):
  if not p.is_file() or any(x in skip for x in p.relative_to(REPO).parts):continue
  if p.name.lower()=='auth.json':raise RuntimeError('unexpected auth')
  if p.name.startswith('.flutter-plugins'):continue
  rows.append({'path':p.relative_to(REPO).as_posix(),'sha256':digest(p),'bytes':p.stat().st_size})
 rows.sort(key=lambda x:x['path'])
 (OUT/(name+'.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
 return {x['path']:x['sha256'] for x in rows}
def main():
 temp=ROOT/'test-tmp';temp.mkdir()
 env=dict(os.environ,TEMP=str(temp),TMP=str(temp),TMPDIR=str(temp),DART_SUPPRESS_ANALYTICS='true')
 lock=APP/'pubspec.lock'; initial=lock.read_bytes()
 e=record('pub-get',[FLUTTER,'pub','get','--offline','--enforce-lockfile'],APP,env)
 if e!=0:raise RuntimeError('offline dependency resolution failed')
 if lock.read_bytes().replace(b'\r\n',b'\n')!=initial.replace(b'\r\n',b'\n'):raise RuntimeError('lock semantics drift')
 lock.write_bytes(initial)
 for name in ['package_config.json','package_graph.json']:
  f=APP/'.dart_tool'/name
  if not f.exists():raise RuntimeError('missing '+name)
  (OUT/(name+'.sha256')).write_text(digest(f)+'\n',encoding='ascii')
 before=inventory('candidate-before')
 checks=[
  ('analyze',[DART,'analyze'],APP),
  ('logic',[POWERSHELL,'-NoProfile','-File',REPO/'tools/run-logic-tests.ps1'],APP),
  ('runtime',[FLUTTER,'test','--no-pub','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','--reporter','expanded'],APP),
 ]
 results={}
 for name,argv,cwd in checks:results[name]=record(name,argv,cwd,env)
 after=inventory('candidate-after')
 diff=[{'path':k,'before':before.get(k),'after':after.get(k)} for k in sorted(before.keys()|after.keys()) if before.get(k)!=after.get(k)]
 (OUT/'source-drift.json').write_text(json.dumps(diff,indent=2),encoding='utf8')
 print('SOURCE_DRIFT',len(diff),'RESULTS',json.dumps(results),flush=True)
 if diff or any(x!=0 for x in results.values()):raise SystemExit(1)
if __name__=='__main__':main()
