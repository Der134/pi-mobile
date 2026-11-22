from pathlib import Path
import datetime
import hashlib
import json
import subprocess
import tarfile
import tempfile
import zipfile

out = Path(__file__).resolve().parent
project = out.parents[3]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
inputs = []
assert not (out / 'TEMP.json').exists(), 'Use the recorded root; do not overwrite ownership metadata'
for name in ['DS1-R2', 'DS2-R2', 'DS3-R2']:
    root = project / 'docs/pi-1.5-handoff/deepseek-workers' / name
    manifest = root / 'SHA256.json'
    data = json.loads(manifest.read_text(encoding='utf-8-sig'))
    rows = data.get('files', data.get('rows', data.get('members')))
    assert rows is not None
    names = set()
    for repeat in range(2):
        for row in rows:
            rel = row['path']; p = root / rel
            assert p.resolve().is_relative_to(root.resolve())
            assert p.is_file() and sha(p) == row['sha256'].lower() and p.stat().st_size == row['bytes'], (name, rel)
            names.add(rel.replace('\\', '/'))
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p != manifest}
    assert names == actual and len(names) == len(rows)
    inputs.append({'worker': name, 'manifestSha256': sha(manifest), 'members': len(rows), 'doubleRead': True, 'allMatch': True})
work = Path(tempfile.mkdtemp(prefix='pipocket-direct-closeout-20261106-'))
repo = work / 'repo'
source = project / 'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert sha(source) == '9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    assert len(z.namelist()) == 600
    assert all(not Path(n).is_absolute() and '..' not in Path(n).parts and Path(n).name != 'auth.json' and not n.endswith('.keystore') for n in z.namelist())
    z.extractall(repo)
    for n in z.namelist(): assert (repo / n).read_bytes() == z.read(n)
meta = {'root': str(work), 'repo': str(repo), 'createdAt': datetime.datetime.now().astimezone().isoformat(), 'owner': 'root direct resolution 2026-11-06; not any old retained TEMP'}
(out / 'TEMP.json').write_text(json.dumps(meta, indent=2), encoding='utf8')
(out / 'INPUT-VERIFICATION.json').write_text(json.dumps({'workers': inputs, 'source': str(source), 'sourceSha256': sha(source), 'sourceFiles': 600}, indent=2), encoding='utf8')
for label, path in [('root', project), ('app', project / 'pipocket')]:
    result = subprocess.run(['git', '-C', str(path), 'status', '--porcelain=v1', '-uno'], capture_output=True)
    assert result.returncode == 0
    (out / (label + '-status-before.txt')).write_bytes(result.stdout)
with tarfile.open(repo / 'app/assets/engine/pi.tgz') as t:
    targets = ['dist/modes/rpc/rpc-types.js', 'dist/modes/rpc/rpc-mode.js']
    for target in targets:
        member = next(m for m in t.getmembers() if m.name.endswith('/' + target) or m.name == target)
        p = out / 'reference' / Path(target).name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(t.extractfile(member).read())
print(json.dumps({'members': sum(x['members'] for x in inputs), 'workers': inputs, 'repo': str(repo)}))
