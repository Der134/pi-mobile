import hashlib
import json
from pathlib import Path
import zipfile

out=Path(__file__).resolve().parent
task=Path((out/'temp-path.txt').read_text(encoding='utf-8').strip())
repo=task/'candidate'
before=json.loads((out/'c3-combination.json').read_text(encoding='utf-8'))
archive=out.parent/'C3-R4/final/candidate-source.zip'
manifest=json.loads((out.parent/'C3-R4/final-checks/source-before.json').read_text(encoding='utf-8'))
def sha(data): return hashlib.sha256(data).hexdigest()
rows=[]
with zipfile.ZipFile(archive) as z:
    for name in before['bad']:
        path=repo/name
        current=path.read_bytes()
        expected=z.read(name)
        if current.replace(b'\r\n',b'\n') != expected.replace(b'\r\n',b'\n'):
            raise RuntimeError('not only newline difference: '+name)
        path.write_bytes(expected)
        rows.append({'path':name,'applied_sha256':sha(current),'archive_sha256':sha(expected),'after_sha256':sha(path.read_bytes())})
bad=[row['path'] for row in manifest if not (repo/row['path']).is_file() or sha((repo/row['path']).read_bytes())!=row['sha256']]
actual={p.relative_to(repo).as_posix() for p in repo.rglob('*') if p.is_file()}
extra=sorted(actual-{row['path'] for row in manifest})
result={'line_ending_reconciled':rows,'verified_files':len(manifest),'bad':bad,'extra':extra}
(out/'c3-reconciled.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
if bad or extra: raise SystemExit(1)
