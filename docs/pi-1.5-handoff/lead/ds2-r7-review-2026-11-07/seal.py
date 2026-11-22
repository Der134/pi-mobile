import hashlib
import json
import pathlib

root = pathlib.Path(__file__).resolve().parent
original = root.parents[1] / 'deepseek-workers/DS2-after-lead16-R7'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
m = json.loads((original / 'SHA256.json').read_text(encoding='utf-8'))
assert sha(original / 'SHA256.json') == '2fb50199c1f6aea87fafa1f7eef6ebe04555d04f5fb7c0c770922749462e3fbf'
for row in m['files']:
    assert sha(original / row['path']) == row['sha256']
(root / 'ORIGINAL-UNCHANGED.json').write_text(json.dumps({'manifest_sha256': sha(original / 'SHA256.json'),
    'verified_files': len(m['files']), 'mismatches': 0}, indent=2) + '\n', encoding='utf-8')
result = json.loads((root / 'RESULTS.json').read_text(encoding='utf-8'))
result['audit_attempt_notes'].append('Initial inline cleanup command failed parsing before execution; corrected quoting then removed only the two verified task roots. No execution-policy rejection occurred for this cleanup.')
(root / 'RESULTS.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
excluded = {'SHA256.json', 'SEAL-VERIFY.json'}
members = [{'path': p.relative_to(root).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)}
           for p in sorted(root.rglob('*')) if p.is_file() and p.relative_to(root).as_posix() not in excluded]
manifest = {'excluded': sorted(excluded), 'files': members, 'count': len(members)}
(root / 'SHA256.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
first = sha(root / 'SHA256.json')
for _ in range(2):
    assert sha(root / 'SHA256.json') == first
    for row in members:
        assert (root / row['path']).stat().st_size == row['bytes'] and sha(root / row['path']) == row['sha256']
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    assert actual - {x['path'] for x in members} <= excluded
verification = {'manifest_sha256': first, 'listed_files': len(members), 'double_read_match': True,
                'excluded': sorted(excluded), 'original_R7_unchanged': True}
(root / 'SEAL-VERIFY.json').write_text(json.dumps(verification, indent=2) + '\n', encoding='utf-8')
assert sha(root / 'SHA256.json') == first
print(json.dumps(verification))
