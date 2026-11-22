import difflib, hashlib, json, pathlib, tarfile, sys

base = pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix')
v4 = base / 'candidate-managed-version-v4/lens-assets.tgz'
version = sys.argv[1] if len(sys.argv) > 1 else 'v5'
v5dir = base / ('candidate-managed-version-' + version)
v5 = v5dir / 'lens-assets.tgz'
manifest_path = v5dir / 'lens-assets-manifest.json'
sha = lambda b: hashlib.sha256(b).hexdigest()
with tarfile.open(v4, 'r:gz') as t:
    old = {m.name: t.extractfile(m).read() for m in t if m.isfile()}
with tarfile.open(v5, 'r:gz') as t:
    new = {m.name: t.extractfile(m).read() for m in t if m.isfile()}
key = 'package/npm/node_modules/pi-lens/dist/index.js'
delta = list(difflib.unified_diff(old[key].decode().splitlines(), new[key].decode().splitlines(), fromfile='v4', tofile=version, n=3))
manifest = json.loads(manifest_path.read_bytes())
expected = manifest['files']
actual = {k.removeprefix('package/'):sha(v) for k,v in new.items()}
errors = sorted(k for k in expected.keys() | actual.keys() if expected.get(k) != actual.get(k))
out = {'archiveSha256':sha(v5.read_bytes()), 'manifestSha256':sha(manifest_path.read_bytes()), 'indexSha256':sha(new[key]), 'countV4':len(old), 'countCandidate':len(new), 'manifestCount':len(expected), 'manifestMismatch':errors, 'manifestArchiveMatches':manifest['archiveSha256']==sha(v5.read_bytes()), 'changedMembers': sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k)), 'delta':delta}
assert not errors and out['manifestArchiveMatches']
(pathlib.Path(__file__).parent / ('ASSET-' + version.upper() + '-REVIEW.json')).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps(out, ensure_ascii=False, indent=2))
