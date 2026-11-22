
import json, hashlib
from pathlib import Path
DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
man = json.loads((DELIV/'SHA256.json').read_text(encoding='utf-8'))
rec = json.loads((DELIV/'checks/SEAL-VERIFY-FINAL.json').read_text(encoding='utf-8'))
declared = rec.get('scopeExcluded') or ['SHA256.json','checks/SEAL-VERIFY-FINAL.json']
bad = [e['path'] for e in man['entries'] if not (DELIV/e['path']).exists() or sha(DELIV/e['path']) != e['sha256'] or (DELIV/e['path']).stat().st_size != e['bytes']]
agg = hashlib.sha256(''.join(e['sha256'] for e in man['entries']).encode()).hexdigest()
ondisk = sorted(p.relative_to(DELIV).as_posix() for p in DELIV.rglob('*') if p.is_file())
listed = [e['path'] for e in man['entries']]
mh = sha(DELIV/'SHA256.json')
out = {'manifestSha256': mh, 'recordManifestSha256': rec.get('manifestSha256'), 'bindingMatches': mh == rec.get('manifestSha256'),
       'files': man['files'], 'bytes': man['bytes'], 'aggregateMatches': agg == man['aggregate'],
       'declaredExclusions': declared, 'bad': bad, 'onDiskFiles': len(ondisk),
       'unlisted': [p for p in ondisk if p not in set(listed) and p not in declared]}
out['ok'] = bool(not bad and agg == man['aggregate'] and mh == rec.get('manifestSha256') and not out['unlisted'])
print(json.dumps(out, ensure_ascii=False, indent=1))
