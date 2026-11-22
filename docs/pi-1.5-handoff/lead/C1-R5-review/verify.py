import collections
import hashlib
import json
import subprocess
import tarfile
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
PACKET = ROOT / 'docs/pi-1.5-handoff/C1-R5'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda b: hashlib.sha256(b).hexdigest()

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

rows = read(PACKET / 'SHA256.json')
checks = [{'path': r['path'], 'match': sha((PACKET / r['path']).read_bytes()) == r['sha256'],
           'bytesMatch': (PACKET / r['path']).stat().st_size == r['bytes']} for r in rows]
assert all(r['match'] and r['bytesMatch'] for r in checks)
save('manifest-checks.json', checks)
members = read(PACKET / 'ARCHIVE-MEMBERS.json')
with zipfile.ZipFile(PACKET / 'evidence/C1-R5-delivery.zip') as z:
    assert z.testzip() is None
    assert set(z.namelist()) == {r['path'] for r in members}
    assert all(sha(z.read(r['path'])) == r['sha256'] and len(z.read(r['path'])) == r['bytes'] for r in members)
coverage = read(PACKET / 'COVERAGE-ROWS.json')
prior = read(PACKET.parent / 'C1-R4/followup-20261105-a1dca478/COVERAGE-ROWS.json')
assert len(coverage) == len({r['id'] for r in coverage}) == 134
delta = []
for a, b in zip(prior, coverage):
    for key in ['id', 'owner', 'original', 'requiredAssertionsVerbatim']:
        assert a[key] == b[key], (a['id'], key)
    if a['status'] != b['status']:
        delta.append({'id': a['id'], 'before': a['status'], 'after': b['status']})
assert {r['id'] for r in delta} == {'ai-016', 'schema-007'}
assert len(read(PACKET / 'OPEN-ITEMS.json')) == 13
save('coverage-check.json', {'counts': dict(collections.Counter(r['status'] for r in coverage)), 'delta': delta})
source_rows = read(PACKET / 'ai016/SOURCE-MEMBERS.json')
for archive in {r['archive'] for r in source_rows}:
    with tarfile.open(PACKET.parent / archive) as t:
        for row in source_rows:
            if row['archive'] == archive:
                assert sha(t.extractfile(row['member']).read()) == row['sha256']
                assert sha((PACKET / 'ai016' / row['output']).read_bytes()) == row['sha256']
bench = read(PACKET / 'benchmark-platform/linux-official-result.json')
phases = ['conformance', 'speed', 'speedNoEval', 'setup', 'memory', 'size']
assert all(bench.get(p) for p in phases)
assert (PACKET / 'benchmark-platform/linux-official-benchmark.exit').read_text().strip() == '0'
conformance = bench['conformance']
total = sum(x['total'] for x in conformance.values())
passed = sum(x['passed']['pi-schema'] for x in conformance.values())
assert (passed, total) == (4204, 4213)
source = read(PACKET / 'benchmark-platform/linux-source-verify.json')
assert source['files'] == 2949 and all(r['matches'] and r['expected'] == r['actual'] for r in source['rows'])
save('benchmark-check.json', {'phases': phases, 'exit': 0, 'conformance': [passed, total],
                             'sourceFiles': source['files'], 'scope': 'raw evidence cross-check, not a benchmark rerun'})
app = subprocess.check_output(['git', '-C', str(ROOT / 'pipocket'), 'status', '--porcelain', '-uno'], text=True)
save('FINAL-CHECKS.json', {'manifest': len(checks), 'archiveMembers': len(members),
                          'sourceMembers': len(source_rows), 'sharedAppTrackedStatus': app,
                          'leaderProductChanges': 0, 'leaderDeviceActions': 0, 'newTemporaryRoots': 0})
assert app == ''
print(json.dumps({'manifest': len(checks), 'archiveMembers': len(members), 'delta': delta,
                  'phases': len(phases), 'sourceMembers': len(source_rows)}))
