import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
members = {}
for path in sorted(root.rglob('*')):
    if not path.is_file() or path.name == 'SHA256.json':
        continue
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''): digest.update(block)
    members[path.relative_to(root).as_posix()] = {'sha256': digest.hexdigest(), 'bytes': path.stat().st_size}
(root/'SHA256.json').write_text(json.dumps(members, indent=2), encoding='utf-8')
print('members',len(members))
