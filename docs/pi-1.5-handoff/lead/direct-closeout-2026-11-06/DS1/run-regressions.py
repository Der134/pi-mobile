from pathlib import Path
import datetime,json,os,subprocess,time
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','SECRET','API_KEY','CREDENTIAL'])}
private_temp=WORK/'regression-temp';private_temp.mkdir(exist_ok=True)
pi=WORK/'fixtures/pristine/pi-apk'
env.update(TEMP=str(private_temp),TMP=str(private_temp),DS1_NODE='D:/Programs/nodejs/node.exe',DS1_PI_CLI=str(pi/'dist/bundle/cli.js'),DS1_PI_SM=str(pi/'dist/core/settings-manager.js'),DS1R2_ROOT=str(WORK/'fixtures'),DS1R2_NODE='D:/Programs/nodejs/node.exe',DS1_EXCEPTION_ROOT=str(WORK/'legacy-repro'),DS1_EXCEPTION_NODE='D:/Programs/nodejs/node.exe',DS1_EXCEPTION_RESULT=str(OUT/'LEADER-CLASSIFICATION-PROOF.json'))
records=[]
for tag,name in [('r1-contract','ds1_r1_contract_host.dart'),('r2-exceptions','ds1_r2_exception_host.dart'),('leader-classification','leader_exception_classification_test.dart')]:
    argv=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--reporter','expanded','--concurrency=1','test/host/'+name]
    tick=time.monotonic();started=datetime.datetime.now().astimezone().isoformat()
    p=subprocess.run(argv,cwd=WORK/'repo/app',env=env,capture_output=True,timeout=240)
    (OUT/(tag+'.stdout')).write_bytes(p.stdout);(OUT/(tag+'.stderr')).write_bytes(p.stderr)
    records.append({'name':tag,'command':argv,'cwd':str(WORK/'repo/app'),'startedAt':started,'seconds':time.monotonic()-tick,'exit':p.returncode})
    (OUT/'REGRESSIONS.json').write_text(json.dumps({'commands':records,'externalEnvironmentSet':['DS1_NODE','DS1_PI_CLI','DS1_PI_SM','DS1R2_ROOT','DS1R2_NODE','DS1_EXCEPTION_ROOT','DS1_EXCEPTION_NODE','DS1_EXCEPTION_RESULT'],'tempScoped':str(private_temp)},indent=2),encoding='utf8')
    print(json.dumps({'name':tag,'exit':p.returncode,'seconds':records[-1]['seconds']}),flush=True)
print(json.dumps({'allExitZero':all(r['exit']==0 for r in records)}))
