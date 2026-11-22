"""Fail closed on actual input mismatches, then double-read this review's files."""
import hashlib
import json
import sys
from pathlib import Path

root = Path(__file__).parent
workers = root.parents[1] / 'deepseek-workers'
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
def verify(path, expected):
    actual = digest(path)
    if actual != expected:
        raise ValueError(f'SHA256 mismatch: {path}; expected={expected}; actual={actual}')
    return actual
def run():
    if '--negative-self-test' in sys.argv:
        verify(workers / 'DS1-after-lead16/REPORT.md', '0' * 64)
        raise RuntimeError('Negative self-test unexpectedly accepted wrong hash')
    checks = {}
    for name, manifest_hash in {
        'DS1-after-lead16': '0203b9dcfef28d3314ffd111dc717f6bf4b1894bdfbda014fee050ddf7ac0dbe',
        'DS3-after-lead16': '5565b65abdbb01db97462007f9018cae41a70ec74e98850530a912c67add644c',
    }.items():
        delivery = workers / name
        verify(delivery / 'SHA256.json', manifest_hash)
        manifest = json.loads((delivery / 'SHA256.json').read_text(encoding='utf-8'))
        entries = manifest['entries'] if 'entries' in manifest else [
            {'path': path, 'sha256': value} for path, value in manifest['files'].items()]
        for _ in range(2):
            for item in entries:
                path = delivery / item['path']
                path.resolve().relative_to(delivery.resolve())
                verify(path, item['sha256'])
                if 'bytes' in item and path.stat().st_size != item['bytes']:
                    raise ValueError('Byte count mismatch: ' + str(path))
        extras = {'SHA256.json', 'checks/SHA256-VERIFY.json'} if name.startswith('DS1') else {
            'SHA256.json', 'checks/SEAL-VERIFICATION.json'}
        actual = {path.relative_to(delivery).as_posix() for path in delivery.rglob('*') if path.is_file()}
        listed = {item['path'].replace('\\', '/') for item in entries}
        if actual - listed != extras:
            raise ValueError('Unexpected delivery members: ' + name)
        checks[name] = {'verifiedMembers': len(entries), 'doubleRead': True,
                        'manifestSha256': manifest_hash, 'extraFiles': {p: digest(delivery / p) for p in sorted(extras)}}
    prior = root.parent / 'ds1-ds3-review-2026-11-06'
    prior_manifest = json.loads((prior / 'SHA256.json').read_text(encoding='utf-8'))
    for path, expected in prior_manifest['files'].items():
        verify(prior / path, expected)
    checks['previousLeaderReview'] = {'verifiedMembers': len(prior_manifest['files']), 'scope': 'Current files compared to previous manifest, not a claim about all historic writes or device actions'}
    (root / 'INPUT-VERIFY.json').write_text(json.dumps(checks, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    files = sorted(path for path in root.rglob('*') if path.is_file() and path.name != 'SHA256.json')
    first = {path.relative_to(root).as_posix(): digest(path) for path in files}
    for path in files:
        verify(path, first[path.relative_to(root).as_posix()])
    (root / 'SHA256.json').write_text(json.dumps({'algorithm': 'SHA256', 'excludes': ['SHA256.json'],
        'fileCount': len(files), 'files': first}, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'verifiedInputs': checks, 'reviewMembers': len(files), 'mismatches': 0}))

if __name__ == '__main__':
    try:
        run()
    except (ValueError, OSError, KeyError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1)
