import os,sys,pathlib,json,hashlib,subprocess,time
out=pathlib.Path(__file__).parent;hand=out.parent.parent
temp=pathlib.Path((out.parent/'temp-path.txt').read_text().strip());repo=temp/'repo-final';app=repo/'app'
dart=r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe';flutter=r'F:\flutter-sdk\bin\flutter.bat';pwsh=r'F:\Program Files\PowerShell\7\pwsh.exe'
env=dict(os.environ,TEMP=str(temp/'test-tmp-final'),TMP=str(temp/'test-tmp-final'),TMPDIR=str(temp/'test-tmp-final'),DART_SUPPRESS_ANALYTICS='true',C1_R2_SUPPORT=str(temp/'settings-host-support-final'),C1_R2_EVIDENCE=str(out/'settings-host-evidence'),C3_ABORT_TRACE=str(hand/'C3-R3/phone-c1-trace-abort/engine-rpc-trace.jsonl'))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def run(name,cmd):
 start=time.time()
 print('START',name,flush=True)
 with (out/(name+'.stdout')).open('wb') as a,(out/(name+'.stderr')).open('wb') as b:
  try:p=subprocess.run(list(map(str,cmd)),cwd=app,env=env,stdout=a,stderr=b);code=p.returncode
  except Exception as e:code=None;b.write(repr(e).encode())
 row={'name':name,'argv':list(map(str,cmd)),'cwd':str(app),'exit':code,'seconds':round(time.time()-start,3)}
 with (out/'final-checks.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 print('END',name,code,row['seconds'],flush=True)
 return code
def inventory(name):
 rows=[]
 for p in sorted(repo.rglob('*')):
  if not p.is_file() or any(x in p.parts for x in ('.git','.dart_tool','build','.gradle')):continue
  if p.name.lower()=='auth.json':raise RuntimeError('unexpected auth in source')
  rows.append({'path':p.relative_to(repo).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})
 (out/name).write_text(json.dumps(rows,indent=2),encoding='utf8')
 return rows
c1=hand/'C1'
manifest=json.loads((c1/'SHA256.json').read_text(encoding='utf8'))
expected={x['path'].replace('\\','/'):x['sha256'] for x in manifest}
rows=[]
for name in ('a','a-v2','a-fresh','a-image'):
 for p in sorted((c1/name).glob('*.rpc.jsonl.gz')):
  rel=p.relative_to(c1).as_posix();a=sha(p);rows.append({'path':rel,'actual':a,'expected':expected.get(rel),'match':a==expected.get(rel)})
(out/'old-replay-inputs.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
if not rows or not all(x['match'] for x in rows):raise RuntimeError('old replay inputs missing or mismatched')
lock=app/'pubspec.lock';original=lock.read_bytes()
if run('pub-get',[flutter,'pub','get','--offline','--enforce-lockfile']):raise RuntimeError('pub-get')
after=lock.read_bytes()
if original.replace(b'\r\n',b'\n')!=after.replace(b'\r\n',b'\n'):raise RuntimeError('lock semantic drift')
lock.write_bytes(original)
for name in ('package_config.json','package_graph.json'):
 p=app/'.dart_tool'/name
 (out/(name+'.sha256')).write_text(sha(p),encoding='utf8')
before=inventory('source-before.json')
codes={}
codes['multi-six']=run('multi-six',[dart,'run','test/logic/multi_tool_frames_test.dart'])
for name in ('a','a-v2','a-fresh','a-image'):
 codes['replay-'+name]=run('replay-'+name,[dart,'run','test/logic/c1_stream_replay.dart',c1/name])
empty=temp/'empty-replay-final';empty.mkdir()
codes['empty-replay']=run('empty-replay',[dart,'run','test/logic/c1_stream_replay.dart',empty])
codes['analyze']=run('analyze',[dart,'analyze'])
codes['logic']=run('logic',[pwsh,'-NoProfile','-File',repo/'tools/run-logic-tests.ps1'])
codes['runtime']=run('runtime',[flutter,'test','--no-pub','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','test/host/settings_manager_host.dart','test/runtime/composer_overflow_test.dart','test/runtime/c3_abort_wiring_test.dart','test/runtime/session_guard_hardening_test.dart','test/runtime/settled_barrier_test.dart','--reporter','expanded'])
after=inventory('source-after.json')
drift=[] if before==after else {'before':before,'after':after}
(out/'source-drift.json').write_text(json.dumps(drift,indent=2),encoding='utf8')
success=all(v==0 for k,v in codes.items() if k!='empty-replay') and codes['empty-replay']!=0 and not drift
(out/'final-result.json').write_text(json.dumps({'exit_codes':codes,'source_stable':not bool(drift),'success':success,'old_replay_input_files':len(rows)},indent=2),encoding='utf8')
print('CHECKS COMPLETE',json.dumps(codes),flush=True)
sys.exit(0 if success else 1)
