"""Validate completed evidence and check reviewed production sources against the ZIP."""
import collections
import hashlib
import json
import pathlib
import zipfile

here = pathlib.Path(__file__).resolve().parent
workspace = here.parent.parent
results = json.loads((here / 'results.json').read_text(encoding='utf-8'))
manifest = json.loads((here / 'source-manifest.json').read_text(encoding='utf-8'))
counts = collections.Counter(r['case'] for r in results)
assert len(results) == 45 and len(counts) == 9
assert all(n == 5 for n in counts.values())
assert all(r['exit'] == 0 and not r['stderr'] and 'ASSERT_OK' in r['stdout']
           and 'SKIP' not in r['stdout'] and 'ASSERT_FAIL' not in r['stdout']
           and 'CLEANUP case directory removed; all child processes terminated' in r['stdout']
           for r in results)
with zipfile.ZipFile('C:/Users/12648/Desktop/PiPocket-Review-Packs/PiPocket-Review-2-Code.zip') as z:
    same = {}
    for name in manifest['files']:
        source = workspace / 'pipocket' / 'app' / 'lib' / name
        same[name] = source.read_bytes() == z.read('app/lib/' + name)
assert all(same.values())
zip_hash = hashlib.sha256(pathlib.Path('C:/Users/12648/Desktop/PiPocket-Review-Packs/PiPocket-Review-2-Code.zip').read_bytes()).hexdigest()
assert zip_hash == manifest['zip_sha256']
verification = {'executions': len(results), 'cases': dict(counts), 'exit_zero_and_assertions_and_cleanup': True,
                'reviewed_workspace_sources_equal_zip': same, 'zip_sha256_unchanged': zip_hash}
(here / 'verification.json').write_text(json.dumps(verification, indent=2), encoding='utf-8')
log = []
for r in results:
    log.extend([f"=== {r['case']} repeat={r['repeat']} exit={r['exit']} ===", r['stdout'].rstrip(), ''])
(here / 'trace.log').write_text('\n'.join(log), encoding='utf-8')
print(json.dumps(verification, indent=2))
