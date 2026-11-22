import hashlib
import json
from pathlib import Path
import subprocess

out = Path(__file__).parent
root = Path((out / 'ROOT.txt').read_text(encoding='utf-8'))
patch = out.parent / 'integration/owned-sessions-fix.patch'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(patch) == 'e728f1b241d01de3d7c445461cb07a17d64a573a31c556d0fe5c66aadde7f393'
files = {
    'app/lib/workspace_manager.dart': ('e6affdca4097ec337f8209b29c2c78e28760694bcca5bf8522d2f62ef56b7020','d6922543a5d4dcc915516136b606fefb1ce25a855179b326f75de9d520686a23'),
    'app/lib/session_manager.dart': ('d4df2cb34b114a3470699272966e85cfa511be67dd59045841c2912c86f17ad6','9b7883be2e697fe431fcc37cbd0c89c7c4b94536ed84d0be1d615f70d8eae97f'),
}
assert all(sha(root / path) == value[0] for path, value in files.items())
steps = []
for args in (['--check'], []):
    result = subprocess.run(['git', '-c', 'core.autocrlf=false', 'apply', *args, str(patch)], cwd=root, capture_output=True, text=True)
    steps.append({'args': args, 'code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
    assert result.returncode == 0, result.stderr
assert all(sha(root / path) == value[1] for path, value in files.items())
assert sha(root / 'app/lib/engine_service.dart') == '93ae7c464c194ddcdd3a7d76704e935a11271de2c204d786881fbda0dad6fa93'
report = {'patch': str(patch), 'patch_sha256': sha(patch), 'steps': steps, 'before_after': files, 'lifecycle_after_unchanged': True}
(out / 'INTEGRATION.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report, indent=2))
