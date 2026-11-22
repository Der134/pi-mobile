import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

out = Path(__file__).parent
root = Path((out / 'ROOT.txt').read_text(encoding='utf-8'))
project = Path('F:/workspace/pi-mobile')
delivery = project / 'docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/patches/after-images'
source = project / 'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
baseline = root / 'verify-baseline'
baseline.mkdir(exist_ok=True)
files = {
    'app/lib/engine_service.dart': (delivery / 'app__lib__engine_service.dart').read_bytes(),
    'app/test/runtime/engine_lifecycle_test.dart': zipfile.ZipFile(source).read('app/test/runtime/engine_lifecycle_test.dart'),
}
hashes = {}
for rel, data in files.items():
    before = baseline / rel
    before.parent.mkdir(parents=True, exist_ok=True)
    before.write_bytes(data)
    after = root / rel
    r = subprocess.run(['git', '-c', 'core.autocrlf=false', 'diff', '--no-index', '--', str(before), str(after)], capture_output=True)
    assert r.returncode == 1
    lines = r.stdout.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith(b'diff --git '): lines[i] = f'diff --git a/{rel} b/{rel}\n'.encode()
        elif line.startswith(b'--- '): lines[i] = f'--- a/{rel}\n'.encode()
        elif line.startswith(b'+++ '): lines[i] = f'+++ b/{rel}\n'.encode()
    patch = out / ('product.patch' if rel.startswith('app/lib/') else 'test.patch')
    patch.write_bytes(b''.join(lines))
    for flag in (['--check'], []):
        a = subprocess.run(['git', '-c', 'core.autocrlf=false', 'apply', *flag, str(patch)], cwd=baseline, capture_output=True)
        assert a.returncode == 0, a.stderr.decode(errors='replace')
    assert before.read_bytes() == after.read_bytes()
    hashes[rel] = {'before': hashlib.sha256(data).hexdigest(), 'after': hashlib.sha256(after.read_bytes()).hexdigest(), 'patch_sha256': hashlib.sha256(patch.read_bytes()).hexdigest(), 'check_apply_postimage': True}
(out / 'PATCHES.json').write_text(json.dumps(hashes, indent=2), encoding='utf-8')
print(json.dumps(hashes, indent=2))
