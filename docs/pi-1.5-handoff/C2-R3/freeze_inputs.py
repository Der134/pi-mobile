import hashlib, json, subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[3]
out = Path(__file__).resolve().parent
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
results={}
for name in ('C2','C2-R2','lead/W4-followup'):
    base=root/'docs/pi-1.5-handoff'/name
    entries=json.loads((base/'SHA256.json').read_text(encoding='utf-8'))
    rows=[]
    for e in entries:
        p=base/e['path']
        exists=p.is_file()
        rows.append({'path':e['path'],'expected_sha256':e['sha256'],'actual_sha256':digest(p) if exists else None,'expected_bytes':e['bytes'],'actual_bytes':p.stat().st_size if exists else None,'match':exists and digest(p)==e['sha256'] and p.stat().st_size==e['bytes']})
    expected={e['path'] for e in entries}
    actual={p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file() and p.name!='SHA256.json'}
    results[name]={'count':len(rows),'rows':rows,'unexpected':sorted(actual-expected),'missing':sorted(expected-actual)}
paths=['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','docs/pi-1.5-handoff/lead/C2-R2-review/REVIEW.md','docs/pi-1.5-handoff/lead/C2-R2-review/preflight.py','docs/pi-1.5-handoff/C2-R2/REPORT.md','docs/pi-1.5-handoff/C2-R2/README.md','docs/pi-1.5-handoff/C2-R2/SHA256.json','docs/pi-1.5-handoff/C2-R2/build_ast_android.py','docs/pi-1.5-handoff/C2/SHA256.json','docs/pi-1.5-handoff/lead/C2-review/C2-CONTINUE.md','docs/pi-1.5-handoff/lead/W4-prompts-2026-11-05/C2.md','docs/pi-1.5-handoff/W1/W1-EXTENSIONS.md','docs/pi-1.5-handoff/W3/W3-ENGINE.md','docs/pi-1.5-handoff/W3/W3-text.patch','docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz','docs/pi-1.5-handoff/W4/README.md','docs/pi-1.5-handoff/W4/patches/app-proto/app-proto.patch','docs/pi-1.5-handoff/lead/W4-followup/REVIEW.md','docs/pi-1.5-handoff/lead/W4-followup/stable-fixes.patch','docs/pi-1.5-handoff/lead/W4-followup/SHA256.json','docs/pi-1.5-handoff/C3/status-tests.patch']
results['inputs']={x:{'sha256':digest(root/x),'bytes':(root/x).stat().st_size} if (root/x).is_file() else None for x in paths}
for name,cwd in [('root',root),('app',root/'pipocket')]:
    for kind,args in [('head',['git','rev-parse','HEAD']),('status',['git','status','--porcelain=v1'])]:
        p=subprocess.run(args,cwd=cwd,capture_output=True)
        (out/f'{name}-{kind}.stdout').write_bytes(p.stdout)
        (out/f'{name}-{kind}.stderr').write_bytes(p.stderr)
        results[f'{name}-{kind}']={'cwd':str(cwd),'argv':args,'exit':p.returncode}
(out/'input-verification.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
for name in ('C2','C2-R2','lead/W4-followup'):
    x=results[name]
    print(name,'entries',x['count'],'mismatch',sum(not r['match'] for r in x['rows']),'unexpected',len(x['unexpected']))
