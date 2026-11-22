from pathlib import Path
import hashlib,json,os,shutil,subprocess,time

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'work-root.json').read_text(encoding='utf8'))['root'])
repo=work/'diagnostic-fixed'
source=work/'repo'
checks=out/'final-fix-checks';checks.mkdir(exist_ok=True)
if not repo.exists():
    shutil.copytree(source,repo,ignore=shutil.ignore_patterns('.dart_tool','build','.gradle'))
for name in ['engine_log.dart','engine_service.dart']:
    shutil.copyfile(out/'structured/variant-files/app/lib'/name,repo/'app/lib'/name)
app=repo/'app'
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
testtemp=work/'fixed-test-tmp';testtemp.mkdir(exist_ok=True)
env.update(TEMP=str(testtemp),TMP=str(testtemp),TMPDIR=str(testtemp),DART_SUPPRESS_ANALYTICS='true',C1_R2_SUPPORT=str(work/'fixed-settings-support'),C1_R2_EVIDENCE=str(checks/'settings-host-evidence'),C3_ABORT_TRACE=str(project/'docs/pi-1.5-handoff/C3-R3/phone-c1-trace-abort/engine-rpc-trace.jsonl'))
dart='F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe';flutter='F:/flutter-sdk/bin/flutter.bat'
rows=[]
def run(name,args):
    started=time.monotonic()
    with (checks/(name+'.stdout')).open('wb') as stdout,(checks/(name+'.stderr')).open('wb') as stderr:
        r=subprocess.run(args,cwd=app,env=env,stdout=stdout,stderr=stderr,timeout=1800)
    rows.append({'name':name,'argv':args,'cwd':str(app),'exit':r.returncode,'seconds':round(time.monotonic()-started,3)})
    (checks/'commands.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    tail=(checks/(name+'.stdout')).read_bytes().decode('utf8',errors='replace')[-180:]
    print(name,r.returncode,tail,flush=True)
    return r.returncode
lock=app/'pubspec.lock';before=lock.read_bytes()
assert run('pub',[flutter,'pub','get','--offline','--enforce-lockfile'])==0
assert lock.read_bytes().replace(b'\r\n',b'\n')==before.replace(b'\r\n',b'\n')
lock.write_bytes(before)
snapshot=lambda:{str(p.relative_to(app)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (app/'lib').rglob('*.dart')}
initial=snapshot()
assert run('analyze',[dart,'analyze'])==0
assert run('logic',['powershell','-NoProfile','-File',str(repo/'tools/run-logic-tests.ps1')])==0
assert run('runtime',[flutter,'test','--no-pub','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','test/host/settings_manager_host.dart','test/runtime/composer_overflow_test.dart','test/runtime/c3_abort_wiring_test.dart','test/runtime/session_guard_hardening_test.dart','test/runtime/settled_barrier_test.dart','--reporter','expanded'])==0
assert snapshot()==initial
(checks/'RESULT.json').write_text(json.dumps({'classification':'FACT','productSourceStable':True,'commands':rows,'source':initial,'scope':'diagnostic variant on Windows; not an APK build or device verification'},indent=2),encoding='utf8')
