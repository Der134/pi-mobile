from pathlib import Path
import hashlib
import json
import subprocess

out = Path(__file__).resolve().parent
repo = Path(json.loads((out / 'TEMP.json').read_text())['repo'])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
records = []
for name, metadata in [
    ('runtime-fixture-adaptations.patch', 'RUNTIME-FIXTURE-ADAPTATIONS.json'),
    ('native-fixture-adaptations.patch', 'NATIVE-FIXTURE-ADAPTATIONS.json'),
    ('first-save-fixture-adaptation.patch', None),
]:
    patch = out / 'VALIDATION' / name
    if metadata:
        expected = json.loads((out / 'VALIDATION' / metadata).read_text())
        expected = expected.get('changes', []) if isinstance(expected, dict) else expected
        for e in expected:
            assert sha(repo / e['path']) == e['beforeSha256'], e['path']
    for check in [True, False]:
        cmd = ['git', '-c', 'core.autocrlf=false', 'apply', *(['--check'] if check else []), str(patch)]
        p = subprocess.run(cmd, cwd=repo, capture_output=True)
        assert p.returncode == 0, p.stderr
        records.append({'argv': cmd, 'exit': p.returncode})
    if metadata:
        for e in expected:
            assert sha(repo / e['path']) == e['afterSha256'], e['path']

p = repo / 'app/lib/engine_service.dart'
before = sha(p)
b = p.read_bytes()
for anchor, addition in [
    (b"          'PIPOCKET_NODE_BIN': nodeBin.path,\r\n", b"          'PIPOCKET_BUNDLED_PACKAGES_ROOT': '${support.path}/npm/pipocket-extensions/node_modules',\r\n"),
    (b"          'PI_CODING_AGENT_DIR': home,\r\n", b"          'PIPOCKET_BUNDLED_PACKAGES_ROOT': '$supportPath/npm/pipocket-extensions/node_modules',\r\n"),
]:
    assert b.count(anchor) == 1
    b = b.replace(anchor, anchor + addition)
p.write_bytes(b)
records.append({'path': str(p.relative_to(repo)), 'beforeSha256': before, 'afterSha256': sha(p), 'change': 'Expose immutable bundled package location to existing RPC and CLI environments; no selection auto-enable'})

p = repo / 'app/test/runtime/provider_form_lifecycle_test.dart'
before = sha(p)
b = p.read_bytes()
assert b.count(b'= skipSettingsTransaction;') == 1
p.write_bytes(b.replace(b'= skipSettingsTransaction;', b'= passthroughSettingsTransaction;'))
records.append({'path': str(p.relative_to(repo)), 'beforeSha256': before, 'afterSha256': sha(p), 'change': 'Keep actual provider persistence assertions executable across declared test process boundary'})

patch = out.parent / 'deepseek-review-2026-11-05/small-fix/static-capabilities.patch'
for check in [True, False]:
    cmd = ['git', '-c', 'core.autocrlf=false', 'apply', *(['--check'] if check else []), str(patch)]
    p = subprocess.run(cmd, cwd=repo, capture_output=True)
    assert p.returncode == 0, p.stderr
    records.append({'argv': cmd, 'exit': p.returncode})
(out / 'ASSET16-SOURCE-CHANGES.json').write_text(json.dumps(records, indent=2), encoding='utf8')
print(json.dumps({'steps': len(records), 'productionScope': '2 launch environment fields and accepted truthful static capability text; other changes test-only'}))
