import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

out=Path(__file__).resolve().parent
task=Path((out/'temp-path.txt').read_text(encoding='utf-8').strip())
repo=task/'candidate'
c3=out.parent/'C3-R4'
frozen=json.loads((c3/'final/frozen.json').read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
archive=c3/'final/candidate-source.zip'
if sha(archive)!=frozen['sha256']: raise RuntimeError('C3 archive mismatch')
with zipfile.ZipFile(archive) as z:
    if z.testzip(): raise RuntimeError('bad C3 archive')
rows=[]
for name in ['product','tests']:
    patch=c3/'final'/f'{name}.patch'
    if sha(patch)!=frozen[name+'_patch']: raise RuntimeError('patch hash mismatch')
    for action in ['check','apply']:
        args=['git','-c','core.autocrlf=false','apply']+(['--check'] if action=='check' else [])+[str(patch)]
        p=subprocess.run(args,cwd=repo,capture_output=True)
        (out/f'c3-{name}-{action}.stdout').write_bytes(p.stdout)
        (out/f'c3-{name}-{action}.stderr').write_bytes(p.stderr)
        rows.append({'name':name+'-'+action,'argv':args,'exit':p.returncode})
        if p.returncode: raise RuntimeError(name+' '+action)
manifest=json.loads((c3/'final-checks/source-before.json').read_text(encoding='utf-8'))
bad=[x['path'] for x in manifest if not (repo/x['path']).is_file() or sha(repo/x['path'])!=x['sha256']]
actual={p.relative_to(repo).as_posix() for p in repo.rglob('*') if p.is_file()}
extra=sorted(actual-{x['path'] for x in manifest})
result={'archive_sha256':sha(archive),'patches':rows,'expected_files':len(manifest),'bad':bad,'extra':extra,'startup_experiment_included':False}
(out/'c3-combination.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
if bad or extra: raise SystemExit(1)
