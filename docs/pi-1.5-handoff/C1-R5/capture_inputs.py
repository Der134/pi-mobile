import hashlib, json, subprocess, zipfile
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
E = OUT / 'evidence'
E.mkdir(exist_ok=True)
def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''): h.update(b)
    return h.hexdigest()
def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
state = {'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(), 'repositories':[]}
for label, cwd in [('root', ROOT), ('app', ROOT/'pipocket')]:
    head = subprocess.check_output(['git','rev-parse','HEAD'], cwd=cwd).decode().strip()
    status = subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'], cwd=cwd)
    (E/f'{label}-status-start.txt').write_bytes(status)
    product=[]
    if label=='app':
        for base in ['app/lib','app/assets/engine','app/android','app/test/logic','app/test/host']:
            for p in sorted((cwd/base).rglob('*')):
                if p.is_file() and not any(x in p.parts for x in ['.gradle','build','.cxx']):
                    product.append({'path':p.relative_to(cwd).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
        for n in ['app/pubspec.yaml','app/pubspec.lock']:
            p=cwd/n
            product.append({'path':n,'bytes':p.stat().st_size,'sha256':sha(p)})
        write('SHARED-APP-START.json',product)
    state['repositories'].append({'name':label,'head':head,'statusBytes':len(status),'statusSha256':hashlib.sha256(status).hexdigest(),'productFiles':len(product)})
write('START.json',state)
checks=[]
for name in ['C1-R4','C1-R4/followup-20261105-a1dca478','C1-R3']:
    base=ROOT/'docs/pi-1.5-handoff'/name
    rows=read(base/'SHA256.json'); results=[]
    for r in rows:
        p=Path(r['path']); p=p if p.is_absolute() else base/p
        result={'path':r['path'],'exists':p.is_file(),'expectedSha256':r['sha256']}
        if p.is_file(): result.update(bytes=p.stat().st_size,actualSha256=sha(p))
        result['matches']=result.get('actualSha256')==r['sha256'] and ('bytes' not in r or result.get('bytes')==r['bytes'])
        results.append(result)
    write(f'evidence/{name.replace("/","-")}-manifest-check.json',results)
    checks.append({'input':name,'entries':len(results),'matched':sum(x['matches'] for x in results),'mismatches':[x for x in results if not x['matches']]})
write('MANIFEST-CHECK.json',checks)
inputs=[]
names=['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','docs/pi-1.5-handoff/lead/C1-R4-review/REVIEW.md','docs/pi-1.5-handoff/lead/C1-R4-review/REMAINING-15.md','docs/pi-1.5-handoff/lead/C1-R4-review/CONSUMER-HANDOFF.md','docs/pi-1.5-handoff/lead/C1-R4-review/doc-fix.json','docs/pi-1.5-handoff/lead/C1-R4-review/benchmark-wording-fix.json','docs/pi-1.5-handoff/C1-R4/REPORT.md','docs/pi-1.5-handoff/C1-R4/REPRO.md','docs/pi-1.5-handoff/C1-R4/followup-20261105-a1dca478/REPORT.md','docs/pi-1.5-handoff/C1-R4/followup-20261105-a1dca478/COVERAGE-ROWS.json','docs/pi-1.5-handoff/C1-R4/followup-20261105-a1dca478/OPEN-ITEMS.json','docs/pi-1.5-handoff/C3-R3/REPORT.md','docs/pi-1.5-handoff/lead/C3-R3-review/REVIEW.md','docs/pi-1.5-handoff/C2-R4/continue-20261105/REPORT.md','docs/pi-1.5-handoff/lead/C2-R4-review/REVIEW.md']
for n in names:
    p=ROOT/n
    inputs.append({'path':n,'bytes':p.stat().st_size,'sha256':sha(p)})
write('INPUTS-START.json',inputs)
base=ROOT/'docs/pi-1.5-handoff'
binding=read(base/'C1-R4/followup-20261105-a1dca478/C3-BINDING.json')
zpath=Path(binding['archive']); result={'archive':str(zpath),'expectedSha256':binding['sha256'],'actualSha256':sha(zpath),'sevenFiles':[]}
with zipfile.ZipFile(zpath) as z:
    for r in binding['sevenFiles']:
        matches=[n for n in z.namelist() if n==r['path'] or n.endswith('/'+r['path'])]
        assert len(matches)==1, (r['path'],matches)
        data=z.read(matches[0]); actual=hashlib.sha256(data).hexdigest()
        result['sevenFiles'].append({'path':r['path'],'member':matches[0],'sha256':actual,'matches':actual==r['sha256']})
    assets=read(base/'C1-R4/ASSETS.json'); result['assets']=[]
    for r in assets:
        matches=[n for n in z.namelist() if n==r['path'] or n.endswith('/'+r['path'])]
        assert len(matches)==1, r['path']
        data=z.read(matches[0]); actual=hashlib.sha256(data).hexdigest()
        result['assets'].append({'path':r['path'],'bytes':len(data),'sha256':actual,'matches':actual==r['sha256']})
write('PRIOR-C3-SEVEN-ASSET-VERIFY.json',result)
print(json.dumps({'manifests':checks,'C3archiveMatches':result['actualSha256']==result['expectedSha256'],'sevenMatches':sum(x['matches'] for x in result['sevenFiles']),'assetMatches':sum(x['matches'] for x in result['assets']),'sharedAppFiles':state['repositories'][1]['productFiles']},ensure_ascii=False))
