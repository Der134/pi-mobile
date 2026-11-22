import hashlib
import json
from pathlib import Path

root=Path(__file__).parent
items={}
for p in sorted(root.iterdir()):
    if p.is_file() and p.name != 'SHA256.json':
        items[p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
(root/'SHA256.json').write_text(json.dumps(items,indent=2),encoding='utf-8')
print('members',len(items))
