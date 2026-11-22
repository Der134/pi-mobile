
import json, hashlib, sys
from pathlib import Path
DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
m=json.loads((DELIV/'SHA256.json').read_text(encoding='utf-8'))
bad=[e['path'] for e in m['entries'] if not (DELIV/e['path']).exists() or sha(DELIV/e['path'])!=e['sha256']]
agg=hashlib.sha256(''.join(e['sha256'] for e in m['entries']).encode()).hexdigest()
ondisk=sorted(p.relative_to(DELIV).as_posix() for p in DELIV.rglob('*') if p.is_file() and p.name!='SHA256.json')
print(json.dumps({'files':m['files'],'bytes':m['bytes'],'aggregateClaim':m['aggregate'],'aggregateRecomputed':agg,
 'bad':bad,'unlisted':[p for p in ondisk if p not in {e['path'] for e in m['entries']}],
 'ok': not bad and agg==m['aggregate'] and len(ondisk)==m['files'], 'sha256JsonSha256':sha(DELIV/'SHA256.json')}, ensure_ascii=False))
