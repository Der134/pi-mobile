import hashlib
import json
from pathlib import Path
import subprocess
import sys

out = Path(__file__).resolve().parent
root = out.parents[2]
logs = out/'verification'
logs.mkdir(exist_ok=False)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
inputs = ['AGENTS.md','PROJECT.md','MEMORY.md','TODO.md',
 'docs/pi-1.5-handoff/lead/C2-review/REVIEW.md','docs/pi-1.5-handoff/C2/REPORT.md',
 'docs/pi-1.5-handoff/C2/README.md','docs/pi-1.5-handoff/C2/SHA256.json',
 'docs/pi-1.5-handoff/C2/device-check.py','docs/pi-1.5-handoff/C2/setup.py',
 'docs/pi-1.5-handoff/C2/prepare-runtime.py','docs/pi-1.5-handoff/C3/REPORT.md',
 'docs/pi-1.5-handoff/C3/status-tests.patch','docs/pi-1.5-handoff/lead/W4-prompts-2026-11-05/C2.md']
binding = {n:{'bytes':(root/n).stat().st_size,'sha256':digest(root/n)} for n in inputs}
(logs/'inputs.json').write_text(json.dumps(binding,indent=2),encoding='utf-8')
c2 = root/'docs/pi-1.5-handoff/C2'
checks = []
for item in json.loads((c2/'SHA256.json').read_text(encoding='utf-8-sig')):
    p = c2/item['path']
    actual = digest(p) if p.is_file() else None
    checks.append({'path':item['path'],'expected':item['sha256'],'actual':actual,'match':actual==item['sha256']})
(logs/'c2-checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
old = json.loads((c2/'logs/npm-inputs.json').read_text(encoding='utf-8'))
new = json.loads((out/'baseline/logs/npm-inputs.json').read_text(encoding='utf-8'))
key = lambda xs:{x['path']:(x['bytes'],x['sha256']) for x in xs}
a,b=key(old),key(new)
diff=[{'path':k,'old':a.get(k),'new':b.get(k)} for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)]
(logs/'npm-comparison.json').write_text(json.dumps({'old_count':len(old),'new_count':len(new),'changed':diff},indent=2),encoding='utf-8')
work=Path(json.loads((out/'baseline/work-location.json').read_text())['work'])
commands=[('root-head',['git','rev-parse','HEAD'],root),('root-status',['git','status','--porcelain=v1'],root),
          ('app-head',['git','rev-parse','HEAD'],root/'pipocket'),('app-status',['git','status','--porcelain=v1'],root/'pipocket'),
          ('c3-patch-check',['git','apply','--check',str(root/'docs/pi-1.5-handoff/C3/status-tests.patch')],work/'pipocket'),
          ('build-preflight',[sys.executable,str(out/'build_ast_android.py')],root)]
records=[]
for name,argv,cwd in commands:
    p=subprocess.run(argv,cwd=cwd,capture_output=True)
    (logs/(name+'.stdout')).write_bytes(p.stdout)
    (logs/(name+'.stderr')).write_bytes(p.stderr)
    records.append({'name':name,'argv':list(map(str,argv)),'cwd':str(cwd),'exit':p.returncode})
(logs/'commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
for name in ['probe_environment.py','run_prerequisites.py','check_evidence.py','build_ast_android.py']:
    compile((out/name).read_text(encoding='utf-8'),str(out/name),'exec')
print(json.dumps({'c2_count':len(checks),'c2_mismatches':sum(not x['match'] for x in checks),'npm_changed':len(diff),'commands':records},indent=2))
