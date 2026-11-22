import hashlib
import json
import os
from pathlib import Path
import subprocess
import uuid
import zipfile

project = Path('F:/workspace/pi-mobile')
source = project / 'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
delivery = project / 'docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/patches'
out = Path(__file__).parent
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(source) == '7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659'
assert os.environ['TEMP'].replace('\\', '/').lower() == 'd:/piandroidtemp/temp'
root = Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']) / ('lifecycle-' + uuid.uuid4().hex)
root.mkdir()
(out / 'ROOT.txt').write_text(str(root), encoding='utf-8')
records = {'root': str(root), 'source_sha256': digest(source), 'patches': []}
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    for item in z.infolist():
        p = Path(item.filename)
        assert not p.is_absolute() and '..' not in p.parts and not (item.external_attr >> 16 & 0o170000 == 0o120000)
    z.extractall(root)
for patch in sorted((delivery / 'product').glob('*.patch')):
    checks = []
    for args in (['--check'], []):
        result = subprocess.run(['git', '-c', 'core.autocrlf=false', 'apply', *args, str(patch)], cwd=root, capture_output=True, text=True)
        checks.append({'args': args, 'code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
        if result.returncode:
            raise RuntimeError(f'{patch}: {checks[-1]}')
    name = patch.name.removesuffix('.patch')
    actual = root.joinpath(*name.split('__'))
    expected = delivery / 'after-images' / name
    assert digest(actual) == digest(expected), name
    records['patches'].append({'path': str(patch), 'sha256': digest(patch), 'after_sha256': digest(actual), 'steps': checks})
(out / 'PREPARE.json').write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding='utf-8')
print(json.dumps({'root': str(root), 'patches': len(records['patches'])}, ensure_ascii=False))
