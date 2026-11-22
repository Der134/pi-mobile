import hashlib,json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[3]; out=Path(__file__).resolve().parent
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
results={}
for name in ['C2','C2-R2','C2-R3','lead/W4-followup','lead/C2-R3-review']:
 d=root/'docs/pi-1.5-handoff'/name
 items=json.loads((d/'SHA256.json').read_text(encoding='utf-8')); rows=[]
 for x in items:
  p=d/x['path']; actual=sha(p) if p.is_file() else None; size=p.stat().st_size if p.is_file() else None
  rows.append({'path':x['path'],'expected_sha256':x['sha256'],'actual_sha256':actual,'expected_bytes':x['bytes'],'actual_bytes':size,'match':actual==x['sha256'] and size==x['bytes']})
 exp={x['path'] for x in items}; actual={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file() and p.name!='SHA256.json'}
 results[name]={'items':rows,'unlisted':sorted(actual-exp),'missing':sorted(exp-actual)}
files=['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','docs/pi-1.5-handoff/lead/C2-R3-review/SHA256.json','docs/pi-1.5-handoff/C2-R3/SHA256.json','docs/pi-1.5-handoff/C2-R3/lsp_probe.cjs','docs/pi-1.5-handoff/lead/C2-R2-review/REVIEW.md','docs/pi-1.5-handoff/lead/C2-R2-review/preflight.py','docs/pi-1.5-handoff/lead/C2-review/C2-CONTINUE.md','docs/pi-1.5-handoff/lead/W4-prompts-2026-11-05/C2.md','docs/pi-1.5-handoff/W1/W1-EXTENSIONS.md','docs/pi-1.5-handoff/W3/W3-ENGINE.md','docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz','docs/pi-1.5-handoff/W4/README.md','docs/pi-1.5-handoff/W4/patches/app-proto/app-proto.patch','docs/pi-1.5-handoff/lead/W4-followup/stable-fixes.patch','docs/pi-1.5-handoff/C3/fixed-npm.tgz']
results['direct']={s:{'sha256':sha(root/s),'bytes':(root/s).stat().st_size} for s in files}
for name,cwd in [('root',root),('app',root/'pipocket')]:
 for kind,args in [('head',['git','rev-parse','HEAD']),('status',['git','status','--porcelain=v1'])]:
  p=subprocess.run(args,cwd=cwd,capture_output=True); (out/f'{name}-{kind}.stdout').write_bytes(p.stdout); (out/f'{name}-{kind}.stderr').write_bytes(p.stderr)
  results[f'{name}-{kind}']={'cwd':str(cwd),'argv':args,'exit':p.returncode}
(out/'input-verification.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
for name in ['C2','C2-R2','C2-R3','lead/W4-followup','lead/C2-R3-review']:
 d=results[name]; print(name,'count',len(d['items']),'mismatches',sum(not x['match'] for x in d['items']),'unlisted',len(d['unlisted']))
