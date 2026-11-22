from pathlib import Path
import hashlib,json,os,shutil,subprocess,tempfile

OUT=Path(__file__).resolve().parent
PROJECT=OUT.parents[4]
C3=PROJECT/'docs/pi-1.5-handoff/C3-R4'
SOURCE=Path(r'C:/Users/12648/AppData/Local/Temp/pipocket-c3-large-lead-nlv58upu/repo/app')
CANONICAL=OUT.parent/'structured/variant-files/app/lib'
WORK=Path(tempfile.mkdtemp(prefix='pipocket-c3-entry-review-'))
REPO=WORK/'entry-app'
APP=REPO/'app'
sha=lambda b:hashlib.sha256(b).hexdigest()
save=lambda n,x:(OUT/n).write_text(json.dumps(x,indent=2),encoding='utf8')
save('temporary-root.json',{'root':str(WORK),'entryApp':str(APP),'sourceAppReadOnly':str(SOURCE)})
shutil.copytree(SOURCE,APP,ignore=shutil.ignore_patterns('build','.dart_tool','.gradle','.gradle-kotlin','key.properties','local.properties'))
assert sha((APP/'lib/engine_service.dart').read_bytes())=='2a6bb92d408d1debe894705a12fe651643655287fdd7b17c703ffb3710dd2317'
assert sha((APP/'lib/engine_log.dart').read_bytes())=='91889caa139b5d28935cb0c4a073bc00a4b82118ae916ff8d3f5ed2fcf3bf80d'
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env['DART_SUPPRESS_ANALYTICS']='true'
commands=[]
def run(name,args,cwd=APP,extra=None):
    r=subprocess.run(args,cwd=cwd,env={**env,**(extra or {})},capture_output=True,timeout=180)
    (OUT/(name+'.stdout')).write_bytes(r.stdout);(OUT/(name+'.stderr')).write_bytes(r.stderr)
    commands.append({'name':name,'argv':list(map(str,args)),'cwd':str(cwd),'exit':r.returncode})
    save('COMMANDS.json',commands)
    print(name,r.returncode,flush=True)
    return r.returncode
lock=(APP/'pubspec.lock').read_bytes()
assert run('pub',['F:/flutter-sdk/bin/flutter.bat','pub','get','--offline','--enforce-lockfile'])==0
assert (APP/'pubspec.lock').read_bytes().replace(b'\r\n',b'\n')==lock.replace(b'\r\n',b'\n')
(APP/'pubspec.lock').write_bytes(lock)
patch=C3/'trace-structured/trace-structured.patch'
service=APP/'lib/engine_service.dart'
service.write_bytes(service.read_bytes().replace(b'\r\n',b'\n'))
assert run('baseline-patch-check',['git','-c','core.autocrlf=false','apply','--check',str(patch)],REPO)==0
assert run('baseline-patch-apply',['git','-c','core.autocrlf=false','apply',str(patch)],REPO)==0
service.write_bytes(service.read_bytes().replace(b'\r\n',b'\n'))
assert sha(service.read_bytes())=='8fec6601b7084a963e8c66726eaf7ec82d7dbe38a2cf81a5845811ac32411b1e'
test=APP/'test/runtime/leader_trace_entry_test.dart'
shutil.copyfile(OUT/'trace_entry_test.dart',test)
variants={}
for variant in ['baseline','final']:
    if variant=='final':
        for name in ['engine_log.dart','engine_service.dart']:shutil.copyfile(CANONICAL/name,APP/'lib'/name)
        assert sha((APP/'lib/engine_log.dart').read_bytes())=='7d3dc6b25bc2d45e12656496bf4064c39aa8bfcf51d2ac324acc57b0e40abf62'
        assert sha(service.read_bytes())=='d625961795634582c8c89f01dd12857f68404ebd645f90c3418f83f638137d61'
    before={name:sha((APP/'lib'/name).read_bytes()) for name in ['engine_log.dart','engine_service.dart']}
    code=run(variant,['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--dart-define=C3_R3_TRACE=true','test/runtime/leader_trace_entry_test.dart','--reporter','expanded'],extra={'ENTRY_VARIANT':variant,'ENTRY_RESULT':str(OUT/(variant+'-result.json')),'ENTRY_TRACE_COPY':str(OUT/(variant+'-synthetic-trace.jsonl'))})
    result=json.loads((OUT/(variant+'-result.json')).read_text(encoding='utf8'))
    variants[variant]={'exit':code,'sourceHashes':before,'sourceStable':before=={name:sha((APP/'lib'/name).read_bytes()) for name in before},'fixtureSupportAbsentAfterTeardown':not Path(result['fixtureSupportRoot']).exists(),'result':result}
    save('RESULTS.json',variants)
    if variant=='baseline':assert code!=0 and not result['diagnosticDeltaPreserved'] and result['publishedDeltaPreserved']
    else:assert code==0 and result['diagnosticDeltaPreserved'] and result['diagnosticPathPreserved']
save('FINAL-VERIFY.json',{'classification':'FACT','variants':variants,'canonicalFilesStable':all(sha((CANONICAL/name).read_bytes())==variants['final']['sourceHashes'][name] for name in variants['final']['sourceHashes']),'newProductApi':False,'apkBuilt':False,'deviceTested':False,'oldDeniedRootsWrittenOrCleaned':False,'temporaryRoot':str(WORK),'testSha256':sha(test.read_bytes())})
print(json.dumps({'baselineExit':variants['baseline']['exit'],'finalExit':variants['final']['exit'],'actualEntryExercised':True,'apkBuilt':False}))
