
import json, hashlib, os
from pathlib import Path
DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
# fix the combined log path entry
opsfile = DELIV/'OPERATIONS.jsonl'
ops=[json.loads(l) for l in opsfile.read_text(encoding='utf-8').splitlines() if l.strip()]
for o in ops:
    if o.get('opId','').startswith('zip-survey'):
        o['stdoutLog'] = 'checks/ops/raw-zip-survey.stdout.txt'
        o['extraLogs'] = ['checks/ops/raw-flutter-version.txt']
opsfile.write_text('\n'.join(json.dumps(o, ensure_ascii=False) for o in ops)+'\n', encoding='utf-8')
missing=[o.get('stdoutLog') for o in ops if o.get('stdoutLog') and not (DELIV/o['stdoutLog']).exists()]
print('ops entries:', len(ops), 'missing logs:', missing)

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()

target = DELIV/'SHA256.json'
files = sorted(p for p in DELIV.rglob('*') if p.is_file() and p != target)
entries=[]
for p in files:
    entries.append({'path': p.relative_to(DELIV).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)})
total = sum(e['bytes'] for e in entries)
cat = ''.join(e['sha256'] for e in entries)
man = {
 'root': str(DELIV).replace('\\','/'),
 'files': len(entries), 'bytes': total,
 'aggregate': hashlib.sha256(cat.encode()).hexdigest(),
 'algorithm': 'sha256 over file bytes; aggregate = sha256 of the concatenated per-file hex digests in path order',
 'selfExcluded': 'SHA256.json does not list itself (not self-contained)',
 'note': 'double-read after writing; see checks/SEAL-VERIFICATION.json',
 'entries': entries,
}
target.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')
print('SHA256.json written: files=%d bytes=%d aggregate=%s' % (len(entries), total, man['aggregate']))
