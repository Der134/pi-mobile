import collections
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[3]
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else SOURCE
OUT.mkdir(parents=True, exist_ok=True)
assert not (OUT / 'temporary-root.json').exists(), 'Use a fresh output directory; preserve previous evidence'
PACKET = ROOT / 'docs/pi-1.5-handoff/C3-R3'
sha = lambda data: hashlib.sha256(data).hexdigest()
read = lambda path: json.loads(path.read_text(encoding='utf-8-sig'))

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

records = read(PACKET / 'SHA256.json')['files']
checks = []
for row in records:
    p = PACKET / row['path']
    checks.append({'path': row['path'], 'match': p.stat().st_size == row['bytes'] and sha(p.read_bytes()) == row['sha256']})
save('input-verification.json', checks)
assert all(r['match'] for r in checks)
bindings = []
for rel, expected in [
    ('final-ui/pipocket-C3-R3-final-debug.apk', '11994062340c6544494f90a2317e202e3c72b2ce0937a5561f17ad0838e294bb'),
    ('pipocket-C3-R3-trace-debug.apk', '29be1b8013653a48bcd0c301e2aaecc4a1d2e77f6daca7e6089fb1ce1f5037b4')]:
    p = PACKET / rel
    with zipfile.ZipFile(p) as z:
        corrupt = z.testzip()
        asset = z.read('assets/flutter_assets/assets/engine/pi.tgz')
        manifest = json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
    actual = sha(p.read_bytes())
    assert actual == expected and corrupt is None
    assert sha(asset) == '65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
    assert manifest == {'assetVersion': 13, 'piVersion': '1.5.0'}
    bindings.append({'path': rel, 'sha256': actual, 'zipCorruptMember': corrupt, 'assetSha256': sha(asset), 'manifest': manifest})
save('apk-verification.json', bindings)
archive = PACKET / 'final-ui/candidate-source.zip'
temp = Path(tempfile.mkdtemp(prefix='pipocket-lead-c3r3-'))
repo = temp / 'repo'
save('temporary-root.json', {'root': str(temp)})
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    source = read(PACKET / 'final-ui/source-before.json')
    source_checks = [{'path': r['path'], 'match': sha(z.read(r['path'])) == r['sha256']} for r in source]
    assert all(r['match'] for r in source_checks)
    save('source-verification.json', {'archiveSha256': sha(archive.read_bytes()), 'fileCount': len(z.namelist()), 'checks': source_checks})
    seven = []
    for r in read(ROOT / 'docs/pi-1.5-handoff/C1-R3/SEVEN-FILES-VERIFY.json'):
        seven.append({'path': r['path'], 'match': sha(z.read(r['path'])) == r['actualSha256']})
    assert all(r['match'] for r in seven)
    save('seven-files.json', seven)
    for name in z.namelist():
        q = Path(name)
        assert not q.is_absolute() and '..' not in q.parts and q.name.lower() != 'auth.json'
    z.extractall(repo)
traces = []
for mode in ['success', 'error', 'abort']:
    p = PACKET / ('phone-c1-trace-' + mode) / 'engine-rpc-trace.jsonl'
    rows = [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s]
    rpc, tools = {}, {}
    for i, row in enumerate(rows):
        key = str(row['generation']) + '/' + str(row.get('id'))
        if row['phase'] in ['send', 'response', 'timeout']:
            rpc.setdefault(key, collections.Counter())[row['phase']] += 1
        if row['phase'] == 'line':
            e = json.loads(row['raw'])
            if e['type'].startswith('tool_execution_'):
                tools.setdefault(e['toolCallId'], collections.Counter())[e['type']] += 1
    traces.append({'mode': mode, 'sha256': sha(p.read_bytes()), 'rows': len(rows),
                   'generations': sorted({r['generation'] for r in rows}), 'rpc': rpc, 'tools': tools,
                   'lastPending': rows[-1]['pendingIds']})
save('trace-verification.json', traces)
print(json.dumps({'manifest': len(checks), 'sourceEntries': len(source_checks), 'temp': str(temp)}), flush=True)
