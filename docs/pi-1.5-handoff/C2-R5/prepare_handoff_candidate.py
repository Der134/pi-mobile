import hashlib
import json
from pathlib import Path, PurePosixPath
import tempfile
import zipfile

out=Path(__file__).resolve().parent
evidence=out/'handoff-20261105'
archive=out.parent/'C3-R4/final-v2/candidate-source.zip'
frozen=json.loads((archive.parent/'frozen.json').read_text(encoding='utf8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while chunk:=f.read(1024*1024): h.update(chunk)
    return h.hexdigest()
if sha(archive)!=frozen['sha256']: raise RuntimeError('C3 source archive mismatch')
root=Path(tempfile.mkdtemp(prefix='pipocket-c2-handoff-')).resolve()
(evidence/'temporary-root.txt').write_text(str(root)+'\n',encoding='utf8')
with zipfile.ZipFile(archive) as z:
    if z.testzip(): raise RuntimeError('bad archive')
    for name in z.namelist():
        p=PurePosixPath(name)
        if p.is_absolute() or '..' in p.parts or p.name.lower()=='auth.json': raise RuntimeError('unsafe archive member')
    z.extractall(root)
manifest=json.loads((out.parent/'C3-R4/final-v2-checks/source-before.json').read_text(encoding='utf8'))
bad=[x['path'] for x in manifest if not (root/x['path']).is_file() or sha(root/x['path'])!=x['sha256']]
actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
extra=sorted(actual-{x['path'] for x in manifest})
result={'archive_sha256':sha(archive),'candidate_root':str(root),'expected_files':len(manifest),'actual_files':len(actual),'bad':bad,'extra':extra}
(evidence/'candidate-input.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result,indent=2))
if bad or extra: raise SystemExit(1)
