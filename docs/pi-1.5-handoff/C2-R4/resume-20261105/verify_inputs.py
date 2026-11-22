import hashlib,json,subprocess
from pathlib import Path
root=Path(r'F:\workspace\pi-mobile')
out=Path(__file__).resolve().parent
handoff=root/'docs/pi-1.5-handoff'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
result={}
for name in ['C2','C2-R2','C2-R3','C2-R4','lead/W4-followup','lead/C2-R3-review']:
 base=handoff/name
 entries=json.loads((base/'SHA256.json').read_text(encoding='utf-8'))
 rows=[]
 for item in entries:
  p=base/item['path']
  a=sha(p) if p.is_file() else None
  size=p.stat().st_size if p.is_file() else None
  rows.append({'path':item['path'],'expected':item['sha256'],'actual':a,'expected_bytes':item['bytes'],'actual_bytes':size,'match':a==item['sha256'] and size==item['bytes']})
 result[name]=rows
 print(name,len(rows),'mismatches',sum(not x['match'] for x in rows))
files=['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','docs/pi-1.5-handoff/lead/C2-R2-review/REVIEW.md','docs/pi-1.5-handoff/lead/C2-review/C2-CONTINUE.md','docs/pi-1.5-handoff/lead/W4-prompts-2026-11-05/C2.md','docs/pi-1.5-handoff/W1/W1-EXTENSIONS.md','docs/pi-1.5-handoff/W3/W3-ENGINE.md','docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz','docs/pi-1.5-handoff/W4/README.md','docs/pi-1.5-handoff/W4/patches/app-proto/app-proto.patch','docs/pi-1.5-handoff/lead/W4-followup/stable-fixes.patch','docs/pi-1.5-handoff/lead/C3-R2-review/REVIEW.md']
result['direct']={f:{'sha256':sha(root/f),'bytes':(root/f).stat().st_size} for f in files}
for name,cwd in [('root',root),('app',root/'pipocket')]:
 for kind,args in [('head',['git','rev-parse','HEAD']),('status',['git','status','--porcelain=v1'])]:
  p=subprocess.run(args,cwd=cwd,capture_output=True)
  (out/(name+'-'+kind+'.stdout')).write_bytes(p.stdout)
  (out/(name+'-'+kind+'.stderr')).write_bytes(p.stderr)
  result[name+'-'+kind]={'cwd':str(cwd),'argv':args,'exit':p.returncode}
(out/'input-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if any(not x['match'] for name in ['C2','C2-R2','C2-R3','C2-R4','lead/W4-followup','lead/C2-R3-review'] for x in result[name]): raise SystemExit(1)
