import os,sys,pathlib,subprocess,json,time,hashlib,shutil
out=pathlib.Path(__file__).parent;hand=out.parent;temp=pathlib.Path((out/'temp-path.txt').read_text().strip())
src=temp/'repo/app';root=temp/'startup-r3';app=root/'app';prior=hand/'C3-R2/local-continuation'
if root.exists():raise RuntimeError('existing experiment')
root.mkdir();app.mkdir()
env=dict(os.environ,TEMP=str(temp/'test-tmp'),TMP=str(temp/'test-tmp'),TMPDIR=str(temp/'test-tmp'),DART_SUPPRESS_ANALYTICS='true')
def run(name,cmd,cwd,ok=(0,)):
 t=time.time();print('START',name,flush=True)
 with (out/(name+'.stdout')).open('wb') as a,(out/(name+'.stderr')).open('wb') as b:
  p=subprocess.run(list(map(str,cmd)),cwd=cwd,env=env,stdout=a,stderr=b)
 row={'name':name,'argv':list(map(str,cmd)),'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.time()-t,3)}
 with (out/'startup-r3-checks.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
 print('END',name,p.returncode,flush=True)
 if p.returncode not in ok:raise RuntimeError(name)
 return p.returncode
run('startup-r3-copy',['robocopy',src,app,'/E','/XD','build','.dart_tool','.gradle','.gradle-kotlin','/XF','key.properties','local.properties','/NFL','/NDL','/NJH','/NJS','/NP'],temp,tuple(range(8)))
for name,p in [('startup',hand/'lead/W4-followup/startup-candidate.patch'),('retry',prior/'startup-retry-experimental.patch')]:
 run('startup-r3-'+name+'-check',['git','apply','--check',p],root)
 run('startup-r3-'+name+'-apply',['git','apply',p],root)
target=app/'test/runtime'
for srcname,dstname in [('startup_late_test_analyzed.dart','startup_late_test.dart'),('startup_auto_retry_test.dart','startup_auto_retry_test.dart'),('startup_real_retry_test.dart','startup_real_retry_test.dart')]:
 shutil.copyfile(prior/srcname,target/dstname)
lock=app/'pubspec.lock';old=lock.read_bytes()
run('startup-r3-pub',[r'F:\flutter-sdk\bin\flutter.bat','pub','get','--offline','--enforce-lockfile'],app)
if lock.read_bytes().replace(b'\r\n',b'\n')!=old.replace(b'\r\n',b'\n'):raise RuntimeError('dependency drift')
lock.write_bytes(old)
def inventory(name):
 rows=[]
 for p in sorted(app.rglob('*')):
  if p.is_file() and not any(x in p.parts for x in ('.git','.dart_tool','build','.gradle')):
   if p.name=='auth.json':raise RuntimeError('unexpected auth')
   h=hashlib.sha256()
   with p.open('rb') as f:
    for b in iter(lambda:f.read(1048576),b''):h.update(b)
   rows.append({'path':p.relative_to(root).as_posix(),'sha256':h.hexdigest()})
 (out/name).write_text(json.dumps(rows,indent=2),encoding='utf8');return rows
before=inventory('startup-r3-before.json')
run('startup-r3-analyze',[r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe','analyze'],app)
run('startup-r3-runtime',[r'F:\flutter-sdk\bin\flutter.bat','test','--no-pub','test/runtime/startup_late_test.dart','test/runtime/startup_auto_retry_test.dart','test/runtime/startup_real_retry_test.dart','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','--reporter','expanded'],app)
after=inventory('startup-r3-after.json')
(out/'startup-r3-drift.json').write_text(json.dumps([] if before==after else {'drift':True}),encoding='utf8')
if before!=after:raise RuntimeError('source drift')
print('startup isolated experiment checks complete',flush=True)
