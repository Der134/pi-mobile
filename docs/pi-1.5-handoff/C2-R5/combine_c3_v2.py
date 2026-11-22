import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import zipfile

out=Path(__file__).resolve().parent
task=Path((out/'temp-path.txt').read_text(encoding='utf-8').strip())
base=out.parent/'C3-R3/final-ui'
c3=out.parent/'C3-R4'
frozen=json.loads((c3/'final-v2/frozen.json').read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
old=base/'candidate-source.zip'
if sha(old)!=json.loads((base/'candidate-archive.json').read_text(encoding='utf-8'))['sha256']: raise RuntimeError('old archive mismatch')
repo=task/'candidate-v2'
repo.mkdir()
with zipfile.ZipFile(old) as z:
    if z.testzip(): raise RuntimeError('bad input archive')
    for n in z.namelist():
        p=PurePosixPath(n)
        if p.is_absolute() or '..' in p.parts or p.name.lower()=='auth.json': raise RuntimeError('unsafe input')
    z.extractall(repo)
for r in json.loads((base/'source-before.json').read_text(encoding='utf-8')):
    if not (repo/r['path']).is_file() or sha(repo/r['path'])!=r['sha256']: raise RuntimeError('input mismatch '+r['path'])
new=c3/'final-v2/candidate-source.zip'
if sha(new)!=frozen['sha256']: raise RuntimeError('v2 archive mismatch')
rows=[]
for name in ['product','tests']:
    patch=c3/'final-v2'/f'{name}.patch'
    if sha(patch)!=frozen[name+'_patch']: raise RuntimeError('patch mismatch')
    for action in ['check','apply']:
        args=['git','-c','core.autocrlf=false','apply']+(['--check'] if action=='check' else [])+[str(patch)]
        p=subprocess.run(args,cwd=repo,capture_output=True)
        (out/f'c3v2-{name}-{action}.stdout').write_bytes(p.stdout)
        (out/f'c3v2-{name}-{action}.stderr').write_bytes(p.stderr)
        rows.append({'name':name+'-'+action,'argv':args,'exit':p.returncode})
        if p.returncode: raise RuntimeError(name+' '+action)
manifest=json.loads((c3/'final-v2-checks/source-before.json').read_text(encoding='utf-8'))
line_endings=[]
with zipfile.ZipFile(new) as z:
    if z.testzip(): raise RuntimeError('bad v2 archive')
    for r in manifest:
        path=repo/r['path']
        if not path.is_file(): raise RuntimeError('missing '+r['path'])
        if sha(path)==r['sha256']: continue
        current=path.read_bytes(); expected=z.read(r['path'])
        if hashlib.sha256(expected).hexdigest()!=r['sha256'] or current.replace(b'\r\n',b'\n')!=expected.replace(b'\r\n',b'\n'):
            raise RuntimeError('non-newline mismatch '+r['path'])
        line_endings.append({'path':r['path'],'applied_sha256':hashlib.sha256(current).hexdigest(),'frozen_sha256':r['sha256']})
        path.write_bytes(expected)
bad=[r['path'] for r in manifest if sha(repo/r['path'])!=r['sha256']]
extra=sorted({p.relative_to(repo).as_posix() for p in repo.rglob('*') if p.is_file()}-{r['path'] for r in manifest})
result={'archive_sha256':sha(new),'commands':rows,'line_ending_reconciled':line_endings,'verified_files':len(manifest),'bad':bad,'extra':extra,'startup_experiment_included':False,'scope':'C3 v2 source input; device work still active'}
(out/'c3-v2-combination.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
if bad or extra: raise SystemExit(1)
