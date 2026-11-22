import collections
import hashlib
import io
import json
import subprocess
import tarfile
import tomllib
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
BASE = ROOT / 'docs/pi-1.5-handoff/C2-R4'
NEW = BASE / 'continue-20261105'
OLD = BASE / 'resume-20261105'
sha = lambda data: hashlib.sha256(data).hexdigest()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

verification = []
for name, folder in [('continue', NEW), ('resume', OLD)]:
    manifest = read(folder / 'SHA256.json')
    items = manifest.get('files', manifest) if isinstance(manifest, dict) else manifest
    if isinstance(items, dict):
        entries = [{'path': k, 'sha256': v} for k, v in items.items()]
    else:
        entries = items
    rows = []
    for row in entries:
        p = folder / row['path']
        actual = sha(p.read_bytes()) if p.is_file() else None
        rows.append({'path': row['path'], 'expected': row['sha256'], 'actual': actual, 'match': actual == row['sha256']})
    save(name + '-verification.json', rows)
    verification.append({'name': name, 'count': len(rows), 'mismatches': [r for r in rows if not r['match']]})
save('input-summary.json', verification)
# Recompute the worker's nine assertions on a copied evidence set, preserving the delivery.
recheck = OUT / 'host-evidence-recheck'
recheck.mkdir(exist_ok=False)
for name in ['verify_host_evidence.py', 'host-lens-raw.json', 'host-mark-lens-raw.json', 'host-mark-mark-events.jsonl']:
    (recheck / name).write_bytes((NEW / name).read_bytes())
r = subprocess.run(['python', '-X', 'utf8', str(recheck / 'verify_host_evidence.py')], capture_output=True)
(OUT / 'host-evidence.stdout').write_bytes(r.stdout)
(OUT / 'host-evidence.stderr').write_bytes(r.stderr)
assert r.returncode == 0
save('host-evidence-command.json', {'exit': r.returncode, 'kind': 'independent assertions on archived raw outputs; not a new lens invocation'})

rows = read(NEW / 'compiled-license-evidence.json')['no_archived_license_file']
needed = {f"{r['name']}-{r['version']}.crate" for r in rows if r['source'] is not None}
crate_info = []
with tarfile.open(OLD / 'cargo-offline-registry.tar') as t:
    for m in t:
        if not m.isfile() or Path(m.name).name not in needed:
            continue
        blob = t.extractfile(m).read()
        with tarfile.open(fileobj=io.BytesIO(blob), mode='r:gz') as c:
            names = c.getnames()
            top = names[0].split('/')[0]
            manifest = tomllib.loads(c.extractfile(top + '/Cargo.toml').read().decode())
            vcs_name = top + '/.cargo_vcs_info.json'
            vcs = json.loads(c.extractfile(vcs_name).read()) if vcs_name in names else None
            crate_info.append({'crate': Path(m.name).name, 'sha256': sha(blob), 'package': manifest['package'],
                               'vcs': vcs, 'members': names})
save('missing-crate-sources.json', crate_info)
assert len(crate_info) == 15

with tarfile.open(OLD / 'android-lens-fixture.tar') as t:
    member = t.getmember('fixed-npm.tgz')
    blob = t.extractfile(member).read()
    assert sha(blob) == '44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5'
    with tarfile.open(fileobj=io.BytesIO(blob), mode='r:gz') as npm:
        grammar = []
        names = npm.getnames()
        for name in names:
            if name.endswith('.wasm') and ('tree-sitter' in name or 'pi-lens' in name):
                data = npm.extractfile(name).read()
                grammar.append({'path': name, 'bytes': len(data), 'sha256': sha(data)})
        index_name, = [name for name in names if name.endswith('/pi-lens/dist/index.js')]
        code = npm.extractfile(index_name).read()
        save('grammar-inventory.json', {'nestedArchiveSha256': sha(blob), 'wasm': grammar,
                                       'lensIndexPath': index_name, 'lensIndexSha256': sha(code)})
        (OUT / 'lens-index.reference.js').write_bytes(code)
print(json.dumps({'manifests': [(x['name'], x['count'], len(x['mismatches'])) for x in verification],
                  'missingCrates': len(crate_info), 'wasmFiles': len(grammar)}))
