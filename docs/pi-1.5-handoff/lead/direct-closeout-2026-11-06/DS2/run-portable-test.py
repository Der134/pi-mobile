from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
source=work/'candidate/tests/test_safety_closeout.py'
target=work/'portable-final'
argv=[sys.executable,'-B',str(source),'--out',str(target)]
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','SECRET','CREDENTIAL','API_KEY'])}
env.update(TEMP=str(work/'test-temp'),TMP=str(work/'test-temp'),PYTHONDONTWRITEBYTECODE='1')
start=datetime.datetime.now().astimezone().isoformat()
result=subprocess.run(argv,env=env,capture_output=True,timeout=180)
(out/'PORTABLE.stdout').write_bytes(result.stdout);(out/'PORTABLE.stderr').write_bytes(result.stderr)
(out/'PORTABLE-COMMAND.json').write_text(json.dumps({'argv':argv,'startedAt':start,'exit':result.returncode,'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest()},indent=2),encoding='utf8')
proof=target/'SCRIPT-PROBES-green.json'
if proof.exists():(out/'PORTABLE-SCRIPT-PROBES.json').write_bytes(proof.read_bytes())
print(json.dumps({'exit':result.returncode,'proofExists':proof.exists()}));assert result.returncode==0,result.stderr.decode('utf8',errors='replace')
