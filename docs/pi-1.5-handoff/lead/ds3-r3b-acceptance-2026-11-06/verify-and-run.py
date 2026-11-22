from pathlib import Path
import hashlib,json,os,subprocess,sys,uuid
out=Path(__file__).parent
workers=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers')
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
expected={'DS3-after-lead16-R3b':'b2c002d111ce292a0e051eebdceeedaeef2216dcc800e00298a959418776cbe9',
 'DS3-after-lead16-R3':'0d266b63f08dbe06346693c8666efb27d9ed5b4804d9db7b24f5d6c1a3a5398c'}
records={}
for name,value in expected.items():
    d=workers/name;m=d/'SHA256.json'
    if sha(m)!=value:raise ValueError('Manifest changed: '+name)
    data=json.loads(m.read_text(encoding='utf8'));files=data['files']
    for reading in range(2):
        for rel,row in files.items():
            p=(d/rel).resolve();p.relative_to(d.resolve())
            if sha(p)!=row['sha256'] or p.stat().st_size!=row['bytes']:raise ValueError('Member changed: '+rel)
    actual={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file()}
    if actual!=set(files)|{'SHA256.json','checks/SEAL-VERIFY-FINAL.json'}:raise ValueError('Unexpected files')
    records[name]={'manifestSha256':value,'listed':len(files),'actual':len(actual),'doubleRead':'MATCH',
      'sealRecordSha256':sha(d/'checks/SEAL-VERIFY-FINAL.json')}
(out/'INPUT-VERIFY.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf8')
controller=Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('lead-ds3r3b-'+uuid.uuid4().hex[:10])
controller.mkdir();(controller/'owner.txt').write_text(str(out),encoding='utf8')
base=controller/'replay'
(out/'WORKSPACE.json').write_text(json.dumps({'root':str(controller),'base':str(base),'owner':str(out)},indent=2)+'\n',encoding='utf8')
entry='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
args=['cmd.exe','/d','/c',entry,sys.executable,'-X','utf8','-B',str(workers/'DS3-after-lead16-R3b/tests/run_all_r3.py'),'--base',str(base)]
import time
start=time.time()
r=subprocess.run(args,cwd=out,capture_output=True,text=True,encoding='utf8')
(out/'REPLAY.stdout.txt').write_text(r.stdout,encoding='utf8')
(out/'REPLAY.stderr.txt').write_text(r.stderr,encoding='utf8')
record={'argv':args,'cwd':str(out),'exit':r.returncode,'seconds':time.time()-start,'stdout':'REPLAY.stdout.txt','stderr':'REPLAY.stderr.txt',
 'scope':'Independent sealed R3b full host replay, actual local HTTP included; no device or model'}
(out/'REPLAY-RUN.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps(record),flush=True)
if r.returncode:raise SystemExit(r.returncode)
d=json.loads((base/'checks/FINAL-CHECKS.json').read_text(encoding='utf8'))
if not d['allPassed'] or d['delivery']['seal']['manifestSha256']!=expected['DS3-after-lead16-R3b']:raise ValueError('Replay evidence identity mismatch')
print(json.dumps({'allPassed':d['allPassed'],'gates':d['gates'],'counts':d['newR3Counts'],'base':str(base)},ensure_ascii=False),flush=True)
