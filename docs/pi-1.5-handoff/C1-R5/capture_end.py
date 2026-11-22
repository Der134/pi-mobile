import hashlib, json, subprocess
from pathlib import Path
from datetime import datetime, timezone

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
BASE=OUT.parent
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def write(n,d): (OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
end={'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'repositories':[]}
for label,cwd in [('root',ROOT),('app',ROOT/'pipocket')]:
    status=subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=cwd)
    (OUT/f'evidence/{label}-status-end.txt').write_bytes(status)
    start=(OUT/f'evidence/{label}-status-start.txt').read_bytes()
    end['repositories'].append({'name':label,'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=cwd).decode().strip(),'statusSha256':hashlib.sha256(status).hexdigest(),'statusEqualsStart':status==start})
before=load(OUT/'SHARED-APP-START.json'); diff=[]
for r in before:
    p=ROOT/'pipocket'/r['path']
    if not p.is_file() or sha(p)!=r['sha256']: diff.append({'path':r['path'],'expected':r['sha256'],'actual':sha(p) if p.is_file() else None})
end.update(sharedAppFilesCompared=len(before),sharedAppDifferences=diff,newAppChecks=0,newBuilds=0,deviceOperations=0,oauthGrantOperations=0,modelRequests=0)
input_drift=[]
for r in load(OUT/'INPUTS-START.json'):
    p=ROOT/r['path']; actual=sha(p)
    if actual!=r['sha256']: input_drift.append({'path':r['path'],'beforeSha256':r['sha256'],'afterSha256':actual,'attribution':'C1-R5 surgical documentation update' if r['path'] in ['TODO.md'] else 'observed; source not inferred'})
end['inputDrift']=input_drift
write('END-STATE.json',end)
peers=[]
for folder in ['C3-R4','C2-R5']:
    b=BASE/folder
    files=[]
    for name in ['REPORT.md','frozen.json','preflight.json','candidate-source.zip','product.patch','tests.patch','SHA256.json']:
        p=b/name
        if p.is_file():files.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    peers.append({'owner':folder,'capturedTimeUtc':datetime.now(timezone.utc).isoformat(),'reportExists':(b/'REPORT.md').is_file(),'artifacts':files,'scope':'observed concurrent inputs; not final product approval or independent replay'})
write('LATEST-PEERS.json',peers)
checks=[]
for folder,name in [('ai016','SHA256.json'),('schema001','SHA256.json'),('consumers','FIELD-44-OUTPUTS-SHA256.json'),('benchmark-platform','SHA256.json')]:
    p=OUT/folder/name
    if not p.is_file():continue
    rows=load(p); bad=[]
    for r in rows:
        item=Path(r['path']); item=item if item.is_absolute() else OUT/folder/item
        if not item.is_file() or sha(item)!=r['sha256'] or ('bytes' in r and item.stat().st_size!=r['bytes']):bad.append(r['path'])
    checks.append({'path':p.relative_to(OUT).as_posix(),'entries':len(rows),'matches':len(rows)-len(bad),'mismatches':bad})
write('SUBPACKET-VERIFY.json',checks)
assert not diff, diff
assert all(not x['mismatches'] for x in checks), checks
print(json.dumps({'sharedAppCompared':len(before),'sharedAppDifferences':len(diff),'appStatusEqualsStart':end['repositories'][1]['statusEqualsStart'],'subpackets':checks,'inputDrift':input_drift},ensure_ascii=False))
