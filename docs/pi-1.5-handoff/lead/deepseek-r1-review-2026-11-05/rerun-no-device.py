from pathlib import Path
import datetime,hashlib,json,os,shutil,subprocess,sys
out=Path(__file__).resolve().parent;project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
ds2=project/'docs/pi-1.5-handoff/deepseek-workers/DS2-R1';ds3=project/'docs/pi-1.5-handoff/deepseek-workers/DS3-R1'
for name,src in [('ds2/ds6',ds2/'ds6'),('ds2/tests',ds2/'tests'),('ds3/tools',ds3/'tools'),('ds3/fixtures',ds3/'fixtures')]:
    shutil.copytree(src,work/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
owned=work/'negative-temp';owned.mkdir()
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','API_KEY','SECRET','CREDENTIAL'])}
env.update(TEMP=str(owned),TMP=str(owned),PYTHONDONTWRITEBYTECODE='1')
records=[]
for label,cmd,cwd in [
 ('DS2-NEGATIVES',[sys.executable,'-B',str(work/'ds2/tests/test_no_device_negatives.py')],work/'ds2'),
 ('DS3-NEGATIVES',[sys.executable,'-B','-m','ds3r1.cli','negatives','--out',str(out/'DS3-NEGATIVES.json')],work/'ds3/tools'),
 ('DS3-ARCHIVED',[sys.executable,'-B','-m','ds3r1.cli','archived-probe','--out',str(out/'DS3-ARCHIVED.json')],work/'ds3/tools')]:
    r=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,timeout=180)
    (out/(label+'.stdout')).write_bytes(r.stdout);(out/(label+'.stderr')).write_bytes(r.stderr)
    records.append({'label':label,'argv':cmd,'cwd':str(cwd),'exit':r.returncode,'at':datetime.datetime.now().astimezone().isoformat()})
    if label=='DS2-NEGATIVES' and (work/'ds2/tests/negative-results.json').exists():shutil.copyfile(work/'ds2/tests/negative-results.json',out/'DS2-NEGATIVES.json')
    print(json.dumps({'label':label,'exit':r.returncode,'stdoutTail':r.stdout.decode('utf8',errors='replace')[-500:]},ensure_ascii=False),flush=True)
(out/'NO-DEVICE-RERUNS.json').write_text(json.dumps({'scope':'Independent existing no-device suites on copied scripts; not device/product acceptance','commands':records},indent=2),encoding='utf8')
assert all(r['exit']==0 for r in records)
