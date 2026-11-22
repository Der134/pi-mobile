import hashlib
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
manifest = root/'SHA256.json'
def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while data := stream.read(1024*1024): h.update(data)
    return h.hexdigest()
actual = {p.relative_to(root).as_posix(): {'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(root.rglob('*')) if p.is_file() and p != manifest}
if sys.argv[1:] == ['--write']:
    manifest.write_text(json.dumps({'algorithm':'sha256','files':actual},indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('recorded',len(actual))
else:
    expected = json.loads(manifest.read_text(encoding='utf8'))['files']
    missing = sorted(set(expected)-set(actual))
    extra = sorted(set(actual)-set(expected))
    changed = sorted(p for p in set(actual)&set(expected) if actual[p] != expected[p])
    print(json.dumps({'expected':len(expected),'actual':len(actual),'missing':missing,'extra':extra,'changed':changed},ensure_ascii=False))
    if missing or extra or changed: raise SystemExit(1)
