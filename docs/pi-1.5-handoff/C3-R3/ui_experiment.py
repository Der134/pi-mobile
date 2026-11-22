import pathlib,subprocess,os,shutil,json,time,sys
out=pathlib.Path(__file__).parent;temp=pathlib.Path((out/'temp-path.txt').read_text().strip());src=temp/'repo/app';app=temp/'ui-experiment/app'
if app.exists():raise RuntimeError('already exists')
app.mkdir(parents=True)
env=dict(os.environ,TEMP=str(temp/'test-tmp'),TMP=str(temp/'test-tmp'),TMPDIR=str(temp/'test-tmp'),DART_SUPPRESS_ANALYTICS='true')
def run(name,cmd,ok):
 t=time.time()
 with (out/(name+'.stdout')).open('wb') as a,(out/(name+'.stderr')).open('wb') as b:p=subprocess.run(list(map(str,cmd)),cwd=app,env=env,stdout=a,stderr=b)
 row={'name':name,'argv':list(map(str,cmd)),'exit':p.returncode,'seconds':round(time.time()-t,3)}
 with (out/'ui-experiment.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode not in ok:raise RuntimeError(name)
 return p.returncode
run('ui-copy',['robocopy',src,app,'/E','/XD','build','.dart_tool','.gradle','.gradle-kotlin','/XF','key.properties','local.properties','/NFL','/NDL','/NJH','/NJS','/NP'],tuple(range(8)))
lock=app/'pubspec.lock';before=lock.read_bytes()
run('ui-pub',[r'F:\flutter-sdk\bin\flutter.bat','pub','get','--offline','--enforce-lockfile'],(0,))
if lock.read_bytes().replace(b'\r\n',b'\n')!=before.replace(b'\r\n',b'\n'):raise RuntimeError('lock drift')
lock.write_bytes(before)
test=out/'composer_overflow_test.dart'
s=test.read_text(encoding='utf8').replace('    await tester.view.resetPhysicalSize();\n','')
test.write_text(s,encoding='utf8');target=app/'test/runtime/composer_overflow_test.dart';shutil.copyfile(test,target)
rc=run('ui-before',[r'F:\flutter-sdk\bin\flutter.bat','test','--no-pub','test/runtime/composer_overflow_test.dart','--reporter','expanded'],(0,1))
if rc==0:
 print('NO REPRO; leave source unchanged')
 raise SystemExit(0)
log=(out/'ui-before.stdout').read_text(encoding='utf8',errors='replace')+(out/'ui-before.stderr').read_text(encoding='utf8',errors='replace')
if 'overflowed' not in log.lower():raise RuntimeError('failure not identified as overflow; no source change')
print('Reproduced overflow; source unchanged pending diagnosis',flush=True)
