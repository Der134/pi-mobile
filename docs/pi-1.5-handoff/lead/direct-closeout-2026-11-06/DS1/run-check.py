from pathlib import Path
import datetime,json,os,subprocess,sys,time
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
phase=sys.argv[1]
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','SECRET','API_KEY','CREDENTIAL'])}
env.update(DS1_CLOSEOUT_ROOT=str(WORK),DS1_CLOSEOUT_NODE='D:/Programs/nodejs/node.exe',DS1_CLOSEOUT_PHASE=phase)
command=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--reporter','expanded','--concurrency=1','test/host/leader_settings_closeout_test.dart']
started=datetime.datetime.now().astimezone().isoformat();tick=time.monotonic()
p=subprocess.run(command,cwd=WORK/'repo/app',env=env,capture_output=True,timeout=160)
(OUT/(phase+'.stdout')).write_bytes(p.stdout);(OUT/(phase+'.stderr')).write_bytes(p.stderr)
proofs=[]
for proof in WORK.glob(phase+'-*-proof.json'):
    target=OUT/proof.name;target.write_bytes(proof.read_bytes());proofs.append(target.name)
(OUT/(phase+'.json')).write_text(json.dumps({'command':command,'cwd':str(WORK/'repo/app'),'startedAt':started,'elapsedSeconds':time.monotonic()-tick,'exit':p.returncode,'proofs':proofs},indent=2),encoding='utf8')
print(json.dumps({'phase':phase,'exit':p.returncode,'seconds':time.monotonic()-tick,'proofs':proofs}))
