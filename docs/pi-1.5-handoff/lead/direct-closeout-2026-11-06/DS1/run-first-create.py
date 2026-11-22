from pathlib import Path
import datetime,json,os,subprocess,sys,time
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
phase=sys.argv[1]
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','SECRET','API_KEY','CREDENTIAL'])}
env.update(DS1_CLOSEOUT_ROOT=str(WORK),DS1_CLOSEOUT_NODE='D:/Programs/nodejs/node.exe',DS1_CREATE_PHASE=phase)
argv=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--reporter','expanded','--concurrency=1','test/host/leader_engine_first_create_test.dart']
tick=time.monotonic();started=datetime.datetime.now().astimezone().isoformat()
p=subprocess.run(argv,cwd=WORK/'repo/app',env=env,capture_output=True,timeout=120)
(OUT/('engine-create-'+phase+'.stdout')).write_bytes(p.stdout);(OUT/('engine-create-'+phase+'.stderr')).write_bytes(p.stderr)
proof=WORK/('engine-create-'+phase+'-proof.json')
if proof.exists():(OUT/proof.name).write_bytes(proof.read_bytes())
(OUT/('engine-create-'+phase+'.json')).write_text(json.dumps({'command':argv,'cwd':str(WORK/'repo/app'),'startedAt':started,'seconds':time.monotonic()-tick,'exit':p.returncode,'proof':proof.name if proof.exists() else None},indent=2),encoding='utf8')
print(json.dumps({'phase':phase,'exit':p.returncode,'seconds':time.monotonic()-tick,'proof':proof.name if proof.exists() else None}))
