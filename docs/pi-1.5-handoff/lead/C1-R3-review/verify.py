import collections
import difflib
import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[3]
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else SOURCE
OUT.mkdir(parents=True, exist_ok=True)
assert not (OUT / 'replay').exists(), 'Use a new output directory; preserve previous evidence'
PACKET = ROOT / 'docs/pi-1.5-handoff/C1-R3'
R2 = PACKET.parent / 'C1-R2'
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

records = read(PACKET / 'SHA256.json')
checks = []
for row in records:
    p = PACKET / row['path']
    checks.append({'path': row['path'], 'actual': sha(p.read_bytes()),
                   'match': sha(p.read_bytes()) == row['sha256'].lower()})
save('input-verification.json', checks)
assert all(x['match'] for x in checks)
rows = read(PACKET / 'COVERAGE-ROWS.json')
prior = {r['id']: r for r in read(R2 / 'COVERAGE-ROWS.json')}
new = [r['id'] for r in rows if r['status'] == 'FACT_LOCAL' and prior[r['id']]['status'] != 'FACT_LOCAL']
assert set(new) == set(read(PACKET / 'COVERAGE-SUMMARY.json')['newLocal'])
assert len({r['id'] for r in rows}) == 134
seven = []
for r in read(PACKET / 'SEVEN-FILES-VERIFY.json'):
    p = PACKET / 'final-files' / r['path']
    q = R2 / 'files' / r['path']
    seven.append({'path': r['path'], 'actual': sha(p.read_bytes()),
                  'sameR2': p.read_bytes() == q.read_bytes(),
                  'matchesManifest': sha(p.read_bytes()) == r['actualSha256']})
assert all(r['sameR2'] and r['matchesManifest'] for r in seven)
save('seven-files.json', seven)
save('coverage.json', {'counts': dict(collections.Counter(r['status'] for r in rows)),
                       'newLocal': new, 'openCount': sum(r['status'] != 'FACT_LOCAL' for r in rows)})
candidate = PACKET.parent / 'C3-R2/local-continuation/candidate-source.zip'
with zipfile.ZipFile(candidate) as z:
    name, = [n for n in z.namelist() if n.endswith('app/lib/chat_reducer.dart')]
    reducer = z.read(name)
save('c3-candidate.json', {'archive': str(candidate), 'archiveSha256': sha(candidate.read_bytes()),
                          'member': name, 'reducerSha256': sha(reducer),
                          'C1R3Sha256': seven[0]['actual'], 'same': sha(reducer) == seven[0]['actual']})
cleanup = read(PACKET / 'CLEANUP.json')
save('worker-cleanup-check.json', {'path': cleanup['ownRoot'], 'existsNow': Path(cleanup['ownRoot']).exists()})
temp = Path(tempfile.mkdtemp(prefix='pipocket-lead-c1r3-'))
save('temporary-root.json', {'root': str(temp)})
source = PACKET / 'upstream-r3/source.tgz'
assert sha(source.read_bytes()) == read(PACKET / 'upstream-r3/SOURCE.json')['sha256']
with tarfile.open(source) as t:
    name, = [m for m in t.getnames() if m.endswith('/packages/codemode/README.md')]
    original = t.extractfile(name).read()
target = temp / 'doc/packages/codemode/README.md'
target.parent.mkdir(parents=True)
target.write_bytes(original)
commands = []

def command(label, args, cwd):
    r = subprocess.run(args, cwd=cwd, capture_output=True, timeout=180)
    (OUT / (label + '.stdout')).write_bytes(r.stdout)
    (OUT / (label + '.stderr')).write_bytes(r.stderr)
    commands.append({'label': label, 'command': list(map(str, args)), 'cwd': str(cwd), 'exit': r.returncode})
    save('commands.json', commands)
    assert r.returncode == 0, label

patch = PACKET / 'patches/C1-R3-upstream-codemode-readme.patch'
command('original-patch-check', ['git', 'apply', '--check', str(patch)], temp / 'doc')
command('original-patch-apply', ['git', 'apply', str(patch)], temp / 'doc')
updated = target.read_bytes()
before = original.decode().splitlines(keepends=True)
after = updated.decode().replace('\r\n', '\n').splitlines(keepends=True)
minimal = ''.join(difflib.unified_diff(before, after,
                  fromfile='a/packages/codemode/README.md', tofile='b/packages/codemode/README.md'))
minimal_path = OUT / 'codemode-readme-minimal.patch'
minimal_path.write_bytes(minimal.encode())
target.write_bytes(original)
command('minimal-patch-check', ['git', 'apply', '--check', str(minimal_path)], temp / 'doc')
command('minimal-patch-apply', ['git', 'apply', str(minimal_path)], temp / 'doc')
assert target.read_bytes().decode().splitlines() == updated.decode().splitlines()
save('patch-equivalence.json', {'originalBytes': patch.stat().st_size, 'minimalBytes': minimal_path.stat().st_size,
                               'sameLogicalLines': True, 'originalSourceSha256': sha(original),
                               'patchedSourceSha256': sha(target.read_bytes()), 'minimalPatchSha256': sha(minimal_path.read_bytes())})
asset = PACKET.parent / 'W3/candidate/app/assets/engine/pi.tgz'
assert sha(asset.read_bytes()) == '65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
(temp / 'engine150').mkdir()
with tarfile.open(asset) as t:
    t.extractall(temp / 'engine150', filter='data')
for name in ['launch.py', 'run.py', 'local-r3.mjs', 'mcp-cli-r3.mjs', 'sessions-r3-v2.mjs', 'mcp-r3.mjs']:
    shutil.copyfile(PACKET / 'scripts' / name, temp / name)
for name in ['local-r3', 'mcp-cli-r3', 'sessions-r3-v2']:
    command(name, ['python', '-X', 'utf8', str(temp / 'launch.py'), name], temp)
shutil.copytree(temp / 'delivery', OUT / 'replay')
save('summary.json', {'manifestCount': len(checks), 'manifestMatches': True, 'sevenFilesSameR2': True,
                      'newLocalCount': len(new), 'probes': [r for r in commands if r['label'] in ['local-r3', 'mcp-cli-r3', 'sessions-r3-v2']]})
print(json.dumps({'manifest': len(checks), 'newLocal': len(new), 'probes': 3, 'temp': str(temp)}))
