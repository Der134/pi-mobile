import hashlib
import difflib
import json
import pathlib
import subprocess

out = pathlib.Path(__file__).resolve().parent
state = json.loads((out / 'INPUT-VERIFY.json').read_text(encoding='utf-8'))
shadow = pathlib.Path(state['work']) / 'replay3'
app = shadow / 'app'
base = pathlib.Path('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/app')
lead = out.parent / 'ds2-r6-direct-fix-2026-11-06'
delivery = out.parents[1] / 'deepseek-workers/DS2-after-lead16-R7'
expected = json.loads((lead / 'lifecycle/SOURCE-HASHES.json').read_text(encoding='utf-8'))
for name in ('lib/engine_service.dart', 'lib/ui/engine_page.dart', 'lib/ui/theme_signature.dart'):
    data = (base / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected[name]
    p = app / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
steps = []
for patch, cwd in ((lead / 'matrix/readiness/request-driven-r6/readiness-candidate-v6.patch', app),
                   (delivery / 'patches/readiness-write-failure-fix-crlf.patch', app),
                   (delivery / 'patches/orphan-cleanup.patch', shadow)):
    for check in (True, False):
        command = ['git', '-c', 'core.autocrlf=false', 'apply'] + (['--check'] if check else []) + [str(patch)]
        r = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
        steps.append({'patch': str(patch), 'sha256': hashlib.sha256(patch.read_bytes()).hexdigest(),
                      'check': check, 'exit': r.returncode, 'stdout': r.stdout, 'stderr': r.stderr})
        assert r.returncode == 0, r.stderr
test_patch = ''
for p in (delivery / 'after-images/test').rglob('*.dart'):
    name = p.relative_to(delivery / 'after-images')
    existing = app / name
    old = existing.read_bytes() if existing.exists() else b''
    test_patch += ''.join(difflib.unified_diff(old.decode().splitlines(keepends=True),
        p.read_bytes().decode().splitlines(keepends=True),
        fromfile='a/' + name.as_posix() if old else '/dev/null', tofile='b/' + name.as_posix()))
completion = out / 'test-afterimage-completion.patch'
completion.write_bytes(test_patch.encode())
for check in (True, False):
    command = ['git', '-c', 'core.autocrlf=false', 'apply'] + (['--check'] if check else []) + [str(completion)]
    r = subprocess.run(command, cwd=app, capture_output=True, text=True)
    steps.append({'reviewer_test_completion': True, 'check': check, 'exit': r.returncode, 'stderr': r.stderr})
    assert r.returncode == 0, r.stderr
matches = {}
for p in (delivery / 'after-images').rglob('*'):
    if not p.is_file():
        continue
    name = p.relative_to(delivery / 'after-images')
    matches[name.as_posix()] = (app / name).read_bytes() == p.read_bytes()
assert all(matches.values())
(out / 'PATCH-REPLAY.json').write_text(json.dumps({'steps': steps, 'matches': matches}, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'check_apply': len(steps), 'post_images': matches}))
