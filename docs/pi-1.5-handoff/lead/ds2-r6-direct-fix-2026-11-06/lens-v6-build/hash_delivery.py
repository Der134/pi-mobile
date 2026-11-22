import hashlib
import json
from pathlib import Path
root=Path(__file__).parent
items={}
for p in sorted(root.iterdir()):
    if p.is_file() and p.name!='SHA256.json':
        h=hashlib.sha256()
        with p.open('rb') as f:
            for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
        items[p.name]={'sha256':h.hexdigest(),'bytes':p.stat().st_size}
(root/'SHA256.json').write_text(json.dumps(items,indent=2),encoding='utf-8')
print('members',len(items))
