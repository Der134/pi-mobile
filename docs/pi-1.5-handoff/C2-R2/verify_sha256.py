import hashlib
import json
from pathlib import Path

root=Path(__file__).resolve().parent
entries=json.loads((root/'SHA256.json').read_text(encoding='utf-8'))
actual_paths={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.name!='SHA256.json'}
expected_paths={x['path'] for x in entries}
bad=[]
for e in entries:
    p=root/e['path']
    h=hashlib.sha256()
    if p.is_file():
        with p.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    if not p.is_file() or h.hexdigest()!=e['sha256'] or p.stat().st_size!=e['bytes']: bad.append(e['path'])
print(json.dumps({'entries':len(entries),'missing_or_changed':bad,'unexpected':sorted(actual_paths-expected_paths),'missing_from_disk':sorted(expected_paths-actual_paths)},indent=2))
if bad or actual_paths!=expected_paths: raise SystemExit(1)
