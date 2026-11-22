from pathlib import Path
import hashlib
import json

out=Path(__file__).parent
source=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2')
def sha(p):
    with p.open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()
manifest=source/'SHA256.json'
before=sha(manifest)
data=json.loads(manifest.read_text(encoding='utf-8'))
files=data['files']
issues=[]
for reading in (1,2):
    for rel,row in files.items():
        p=(source/rel).resolve()
        p.relative_to(source.resolve())
        if p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:
            issues.append({'read':reading,'file':rel})
actual={p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file()}
if actual!=set(files)|{'SHA256.json'}: raise ValueError('Unexpected members/exclusion')
if sha(manifest)!=before or issues: raise ValueError('Hash mismatch or manifest drift')
final=json.loads((source/'checks/final-verification.json').read_text(encoding='utf8'))
record={'source':str(source),'manifestSha256':before,'listedFiles':len(files),'actualFiles':len(actual),'doubleReadMismatches':issues,
 'patches':[{ 'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted((source/'patches').glob('*.patch'))],
 'claimedChecks':final['summary'],'scope':'Input byte verification and source review; no device or worker self-acceptance'}
(out/'DS3-INPUT-VERIFY.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(record,ensure_ascii=False,indent=2))
