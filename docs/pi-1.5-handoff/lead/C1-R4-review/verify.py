import collections
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[3]
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else SOURCE
OUT.mkdir(parents=True, exist_ok=True)
assert not (OUT / 'temporary-root.json').exists(), 'Use a new output directory; preserve previous evidence'
BASE = ROOT / 'docs/pi-1.5-handoff/C1-R4'
PACKET = BASE / 'followup-20261105-a1dca478'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

checks = []
for label, folder in [('R4', BASE), ('followup', PACKET)]:
    manifest = read(folder / 'SHA256.json')
    rows = [{'path': r['path'], 'match': sha(folder / r['path']) == r['sha256'],
             'bytesMatch': (folder / r['path']).stat().st_size == r['bytes']} for r in manifest]
    save(label + '-input-checks.json', rows)
    assert all(r['match'] and r['bytesMatch'] for r in rows)
    checks.append({'label': label, 'files': len(rows), 'matches': True})
save('input-summary.json', checks)
rows = read(PACKET / 'COVERAGE-ROWS.json')
prior = read(BASE / 'COVERAGE-ROWS.json')
assert len(rows) == len(prior) == len({r['id'] for r in rows}) == 134
assert [(r['id'], r['status']) for r in rows] == [(r['id'], r['status']) for r in prior]
open_rows = read(PACKET / 'OPEN-ITEMS.json')
assert {r['id'] for r in open_rows} == {r['id'] for r in rows if r['status'] != 'FACT_LOCAL'}
save('coverage-check.json', {'counts': dict(collections.Counter(r['status'] for r in rows)),
                            'openIds': [r['id'] for r in open_rows], 'unchanged': True})
temp = Path(tempfile.mkdtemp(prefix='pipocket-lead-c1r4-'))
save('temporary-root.json', {'root': str(temp)})
for rel, expected, name in [
    ('W3/candidate/app/assets/engine/pi.tgz', '65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c', 'engine'),
    ('C1-R4/archives/pi-official.tgz', '1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3', 'official')]:
    archive = BASE.parent / rel
    assert sha(archive) == expected
    with tarfile.open(archive) as t:
        assert all(Path(m.name).name.lower() != 'auth.json' for m in t.getmembers())
        t.extractall(temp / name, filter='data')
(temp / 'delivery').mkdir()
for name in ['diagnostic-lifetime.mjs', 'schema-boundaries.mjs']:
    shutil.copyfile(PACKET / 'scripts' / name, temp / name)
runtime = temp / 'runtime'
for name in ['home', 'agent', 'cwd', 'tmp']:
    (runtime / name).mkdir(parents=True)
env = {k: v for k, v in os.environ.items() if not re.search('API_KEY|TOKEN|SECRET|CREDENTIAL', k, re.I)}
env.update(HOME=str(runtime / 'home'), USERPROFILE=str(runtime / 'home'), TEMP=str(runtime / 'tmp'),
           TMP=str(runtime / 'tmp'), TMPDIR=str(runtime / 'tmp'), PI_CODING_AGENT_DIR=str(runtime / 'agent'),
           PI_OFFLINE='1')
commands = []
for name, args in [
    *[(mode, ['D:/Programs/nodejs/node.exe', '--expose-gc', '--max-old-space-size=256',
               str(temp / 'diagnostic-lifetime.mjs'), mode]) for mode in ['whole', 'details', 'none']],
    ('schema-boundaries', ['D:/Programs/nodejs/node.exe', str(temp / 'schema-boundaries.mjs')])]:
    r = subprocess.run(args, cwd=runtime / 'cwd', env=env, capture_output=True, timeout=60)
    (OUT / (name + '.stdout')).write_bytes(r.stdout)
    (OUT / (name + '.stderr')).write_bytes(r.stderr)
    commands.append({'name': name, 'command': args, 'cwd': str(runtime / 'cwd'), 'exit': r.returncode})
    save('commands.json', commands)
    assert r.returncode == 0
shutil.copytree(temp / 'delivery', OUT / 'replay')
summary = []
for mode in ['whole', 'details', 'none']:
    r = read(OUT / 'replay' / ('lifetime-' + mode) / 'result.json')
    summary.append({k: r[k] for k in ['mode', 'heldDelta', 'releasedDelta', 'aliveHeld',
                                    'aliveReleased', 'actualLocalSends']})
schema = read(OUT / 'replay/schema-boundaries/result.json')
save('replay-summary.json', {'memory': summary, 'schemaCalls': schema['runtimeCompileCalls'],
                            'knownExpectedActualDifferences': sum(r['actual'] != r['expectedByOfficialSuite'] for r in schema['results'])})
print(json.dumps({'inputs': checks, 'localHttpSends': sum(r['actualLocalSends'] for r in summary),
                  'schemaKnownDifferences': schema['runtimeCompileCalls'], 'temp': str(temp)}))
