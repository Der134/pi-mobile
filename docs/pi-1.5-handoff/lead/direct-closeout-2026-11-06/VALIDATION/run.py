from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,time

OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text())['root'])
APP=WORK/'repo/app'
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','SECRET','API_KEY','CREDENTIAL'])}
pi=WORK/'fixtures/pristine/pi-apk'
env.update(TEMP=str(WORK/'test-temp'),TMP=str(WORK/'test-temp'),TMPDIR=str(WORK/'test-temp'),DART_SUPPRESS_ANALYTICS='true',FLUTTER_SUPPRESS_ANALYTICS='true',
    C3_ABORT_TRACE=str(WORK/'traces/trace-abort/engine-rpc-trace.jsonl'),
    C4_PROVIDER_FIX_ROOT=str(WORK),C4_MODEL_FIX_ROOT=str(WORK),
    DEBUG_STATE_PROOF=str(OUT/'DEBUG-STATE-PROOF.json'),
    LOCK_BOOTSTRAP_NODE='D:/Programs/nodejs/node.exe',LOCK_BOOTSTRAP_ENGINE_CLI=str(WORK/'engine/pi-apk/dist/bundle/cli.js'),
    C2_HOST_NODE='D:/Programs/nodejs/node.exe',R1_STACK_SUPPORT=str(WORK/'stack-support'),
    C1_R2_SUPPORT=str(WORK/'c1-support'),C1_R2_EVIDENCE=str(WORK/'c1-evidence'),
    DS1_NODE='D:/Programs/nodejs/node.exe',DS1_PI_CLI=str(pi/'dist/bundle/cli.js'),DS1_PI_SM=str(pi/'dist/core/settings-manager.js'),
    DS1R2_ROOT=str(WORK/'fixtures'),DS1R2_NODE='D:/Programs/nodejs/node.exe',
    DS1_EXCEPTION_ROOT=str(WORK/'legacy-repro'),DS1_EXCEPTION_NODE='D:/Programs/nodejs/node.exe',DS1_EXCEPTION_RESULT=str(OUT/'DS1-EXCEPTION-PROOF.json'),
    DS1_CLOSEOUT_ROOT=str(WORK),DS1_CLOSEOUT_NODE='D:/Programs/nodejs/node.exe',DS1_CLOSEOUT_PHASE='final',DS1_AUTH_PHASE='final',DS1_AUTH_CREATE_PHASE='final',DS1_CREATE_PHASE='final')
mode=sys.argv[1]
if mode=='runtime':
    names=[p.relative_to(APP).as_posix() for p in sorted((APP/'test/runtime').glob('*_test.dart')) if p.name!='lens_public_reset_test.dart']
elif mode=='reset': names=['test/runtime/lens_public_reset_test.dart']
elif mode=='runtime-fixtures': names=['test/runtime/lens_startup_test.dart','test/runtime/model_picker_lifecycle_test.dart']
elif mode=='host-lock': names=['test/host/settings_lock_host.dart','test/host/ds1_r1_contract_host.dart']
elif mode=='host-first-save': names=['test/host/settings_lock_host.dart']
elif mode=='host': names=[p.relative_to(APP).as_posix() for p in sorted((APP/'test/host').glob('*.dart'))]
else: raise ValueError(mode)
argv=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--machine','--concurrency=1',*names]
if mode=='host-first-save':argv+=['--plain-name','pre-install config save']
started=datetime.datetime.now().astimezone().isoformat();tick=time.monotonic()
if '--parse-only' in sys.argv:
    code=1
    for line in (OUT/(mode+'.stdout.jsonl')).read_text(encoding='utf8',errors='replace').splitlines():
        try:event=json.loads(line)
        except json.JSONDecodeError:continue
        if isinstance(event,dict) and event.get('type')=='done':code=0 if event['success'] else 1
else:
    with (OUT/(mode+'.stdout.jsonl')).open('wb') as a,(OUT/(mode+'.stderr')).open('wb') as b:
        p=subprocess.Popen(argv,cwd=APP,env=env,stdout=a,stderr=b)
        code=p.wait(timeout=900)
    (OUT/(mode+'-COMMAND.json')).write_text(json.dumps({'argv':argv,'cwd':str(APP),'startedAt':started,'seconds':time.monotonic()-tick,'exit':code},indent=2),encoding='utf8')
tests={}; failures=[];messages=[]
for line in (OUT/(mode+'.stdout.jsonl')).read_text(encoding='utf8',errors='replace').splitlines():
    try:event=json.loads(line)
    except json.JSONDecodeError:continue
    if not isinstance(event,dict):continue
    kind=event.get('type')
    if kind=='testStart': tests[event['test']['id']]={'name':event['test']['name'],'suiteID':event['test']['suiteID'],'hidden':event['test'].get('hidden',False)}
    if kind=='testDone': tests.setdefault(event['testID'],{}).update(result=event['result'],skipped=event['skipped'],hidden=event['hidden'])
    if kind=='error': failures.append(event)
    if kind=='print': messages.append(event)
counts={key:sum(1 for t in tests.values() if not t.get('hidden') and t.get('result')==key and not t.get('skipped')) for key in ['success','failure','error']}
counts['skipped']=sum(1 for t in tests.values() if t.get('skipped') and not t.get('hidden'))
record={'mode':mode,'argv':argv,'cwd':str(APP),'startedAt':started,'seconds':time.monotonic()-tick,'exit':code,'fileCount':len(names),'counts':counts,'tests':list(tests.values()),'errors':failures,'prints':messages,'scope':'actual frozen Flutter runtime/host application entries; declared fake platform/process/controlled fixture boundaries; no device/native Android execution, paid provider, OAuth, or user configuration'}
(OUT/(mode+'-RESULT.json')).write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps({'mode':mode,'exit':code,'counts':counts,'fileCount':len(names),'seconds':record['seconds'],'errors':failures},ensure_ascii=False),flush=True)
sys.exit(0 if mode=='reset' else code)
