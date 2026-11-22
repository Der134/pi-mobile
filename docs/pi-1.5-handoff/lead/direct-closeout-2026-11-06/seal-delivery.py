from pathlib import Path
import hashlib
import json

out=Path(__file__).resolve().parent
manifest=out/'SHA256.json'
rows=[]
for p in sorted(out.rglob('*')):
    if not p.is_file() or p==manifest:continue
    assert not p.is_symlink() and p.resolve().is_relative_to(out.resolve())
    rows.append({'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for repeat in range(2):
    for row in rows:
        p=out/row['path']
        assert p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
    assert {r['path'] for r in rows}=={p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file() and p!=manifest}
record={'scope':'Entire direct-closeout delivery, including historical invalid15 evidence and final16 candidate; validity follows FINAL16/GATE.json, not mere presence','files':rows,'members':len(rows),'bytes':sum(r['bytes'] for r in rows),'verificationPasses':2,'manifestSelfExcluded':True}
manifest.write_text(json.dumps(record,indent=2),encoding='utf-8')
assert json.loads(manifest.read_text(encoding='utf-8'))==record
print(json.dumps({'members':len(rows),'bytes':record['bytes'],'sha256Manifest':hashlib.sha256(manifest.read_bytes()).hexdigest(),'doubleRead':True}))
