import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile
import zipfile

out = Path(__file__).resolve().parent
handoff = out.parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip()).resolve()
if task.parent != Path(__import__('tempfile').gettempdir()).resolve() or not task.name.startswith('pipocket-c2-r5-'):
    raise RuntimeError('unexpected temporary root')
def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()
archive = handoff / 'C3-R3/final-ui/candidate-source.zip'
meta = json.loads((archive.parent / 'candidate-archive.json').read_text(encoding='utf-8'))
if sha(archive) != meta['sha256']:
    raise RuntimeError('C3 archive hash mismatch')
repo = task / 'candidate'
repo.mkdir()
with zipfile.ZipFile(archive) as z:
    if z.testzip():
        raise RuntimeError('bad zip')
    for n in z.namelist():
        p = PurePosixPath(n)
        if p.is_absolute() or '..' in p.parts or p.name.lower() == 'auth.json':
            raise RuntimeError('unsafe archive member: ' + n)
    z.extractall(repo)
manifest = json.loads((archive.parent / 'source-before.json').read_text(encoding='utf-8'))
bad = [row['path'] for row in manifest if not (repo / row['path']).is_file() or sha(repo / row['path']) != row['sha256']]
if bad:
    raise RuntimeError('candidate mismatch: ' + repr(bad))
npm = handoff / 'C3/fixed-npm.tgz'
if sha(npm) != '44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5':
    raise RuntimeError('fixed npm mismatch')
lens = task / 'fixed-npm'
lens.mkdir()
with tarfile.open(npm, 'r:gz') as t:
    if any(PurePosixPath(m.name).name.lower() == 'auth.json' for m in t.getmembers()):
        raise RuntimeError('unexpected credentials')
    t.extractall(lens, filter='data')
p = lens / 'npm/node_modules/pi-lens/package.json'
if json.loads(p.read_text(encoding='utf-8'))['version'] != '4.4.8':
    raise RuntimeError('unexpected lens version')
result = {'candidate_archive': str(archive), 'candidate_sha256': sha(archive), 'verified_files': len(manifest), 'fixed_npm': str(npm), 'fixed_npm_sha256': sha(npm), 'lens_version': '4.4.8', 'lens_index_sha256': sha(p.parent / 'dist/index.js'), 'candidate': str(repo), 'temporary_root': str(task), 'status': 'preliminary: C3-R4 not frozen'}
(out / 'prepared-inputs.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2))
