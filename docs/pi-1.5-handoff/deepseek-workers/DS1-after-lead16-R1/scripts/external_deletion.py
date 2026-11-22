
import json, re
from pathlib import Path
D = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
CLEAN = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06')

print('== grep previous delivery for deletion/rebuild mentions (non-raw) ==')
pat = re.compile(r'(after-deletion|EXTERNAL-DELETION|rebuild|重建|删除|delet)', re.I)
n=0
for p in sorted(D.rglob('*')):
    if not p.is_file(): continue
    if '\\checks\\raw\\' in str(p): continue
    if p.suffix.lower() not in ('.md','.json','.txt','.ps1','.py','.dart'): continue
    try: txt=p.read_text(encoding='utf-8', errors='replace')
    except Exception: continue
    for i,line in enumerate(txt.splitlines(),1):
        if pat.search(line):
            n+=1
            if n<=30: print('  %s:%d: %s' % (p.name, i, line.strip()[:150]))
print('  total =', n)
print()
print('== fixtures-prep.json / source-extraction.json ==')
for name in ('fixtures-prep.json','source-extraction.json'):
    p=D/'checks'/name
    print('--',name); print(p.read_text(encoding='utf-8')[:1600])
print()
print('== ensure-fixtures.py head ==')
print('\n'.join((D/'ensure-fixtures.py').read_text(encoding='utf-8').splitlines()[:45]))
print()
print('== disk-cleanup: does any record name the prior DS1 temp root? ==')
pat2 = re.compile(r'pipocket-ds1-after-lead16', re.I)
hits=0
for p in sorted(CLEAN.rglob('*')):
    if not p.is_file(): continue
    if p.stat().st_size > 6_000_000: continue
    try: txt=p.read_text(encoding='utf-8', errors='replace')
    except Exception: continue
    if pat2.search(txt):
        hits+=1
        for i,line in enumerate(txt.splitlines(),1):
            if pat2.search(line):
                print('  %s:%d: %s' % (p.relative_to(CLEAN), i, line.strip()[:220]))
print('  files referencing it =', hits)
print()
print('== cleanup delete summaries (timestamps) ==')
for p in sorted(CLEAN.glob('DELETE-*-SUMMARY.json')):
    print(' ', p.name, p.read_text(encoding='utf-8').replace('\n',' ')[:300])
print()
print('== TARGETS-14.json (names only) ==')
try:
    t=json.loads((CLEAN/'TARGETS-14.json').read_text(encoding='utf-8'))
    print(json.dumps(t, ensure_ascii=False)[:2500])
except Exception as e: print('ERR', e)
