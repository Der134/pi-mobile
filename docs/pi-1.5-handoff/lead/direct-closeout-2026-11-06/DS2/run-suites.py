from pathlib import Path
import datetime,json,os,subprocess,sys
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','SECRET','CREDENTIAL','API_KEY'])}
env.update(TEMP=str(work/'test-temp'),TMP=str(work/'test-temp'),PYTHONDONTWRITEBYTECODE='1')
rows=[]
for case in ['test_no_device_negatives.py','test_app_runner_no_device.py']:
    argv=[sys.executable,'-B','-X','utf8',str(work/'candidate/tests'/case)]
    start=datetime.datetime.now().astimezone().isoformat()
    result=subprocess.run(argv,cwd=work/'candidate/tests',env=env,capture_output=True,timeout=300)
    (out/(case+'.stdout')).write_bytes(result.stdout)
    (out/(case+'.stderr')).write_bytes(result.stderr)
    rows.append({'argv':argv,'cwd':str(work/'candidate/tests'),'startedAt':start,'exit':result.returncode})
    print(json.dumps({'case':case,'exit':result.returncode}),flush=True)
(out/'SUITES.json').write_text(json.dumps({'scope':'Actual copied and patched public suites; explicitly fake transport; no real device', 'commands':rows},indent=2),encoding='utf8')
assert all(r['exit']==0 for r in rows)
