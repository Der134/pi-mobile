
import json, hashlib
from pathlib import Path
D = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
def sha(p):
    h=hashlib.sha256()
    h.update(p.read_bytes()); return h.hexdigest()
snaps={}
for name in ('SOURCE-BEFORE.json','SOURCE-CHECK-after-deletion.json','SOURCE-CHECK-final.json'):
    p=D/'checks'/name
    data=json.loads(p.read_text(encoding='utf-8'))
    snaps[name]={e['path']:e for e in data}
    print('%-40s entries=%-5d sha256=%s bytes=%d' % (name, len(data), sha(p), p.stat().st_size))
b=snaps['SOURCE-BEFORE.json']; a=snaps['SOURCE-CHECK-after-deletion.json']; f=snaps['SOURCE-CHECK-final.json']
print()
print('BEFORE vs after-deletion:')
print('  only in BEFORE :', sorted(set(b)-set(a))[:20], 'count', len(set(b)-set(a)))
print('  only in after  :', sorted(set(a)-set(b))[:20], 'count', len(set(a)-set(b)))
diff=[k for k in set(b)&set(a) if b[k]!=a[k]]
print('  same path, different content:', diff[:10], 'count', len(diff))
print()
print('BEFORE vs final:')
print('  only in BEFORE :', sorted(set(b)-set(f))[:20], 'count', len(set(b)-set(f)))
print('  only in final  :', sorted(set(f)-set(b))[:20], 'count', len(set(f)-set(b)))
diff2=[k for k in set(b)&set(f) if b[k]!=f[k]]
print('  same path, different content:', diff2[:10], 'count', len(diff2))
print()
print('after-deletion vs final:')
print('  only in after :', sorted(set(a)-set(f))[:20], 'count', len(set(a)-set(f)))
print('  only in final :', sorted(set(f)-set(a))[:20], 'count', len(set(f)-set(a)))
diff3=[k for k in set(a)&set(f) if a[k]!=f[k]]
print('  same path, different content:', diff3[:10], 'count', len(diff3))
print()
print('== paths added in after-deletion ==')
for k in sorted(set(a)-set(b)): print('   +', k, a[k])
print()
print('== ops mentioning delete/remove/ensure/prep (prior OPERATIONS.jsonl) ==')
ops=[]
for i,line in enumerate((D/'OPERATIONS.jsonl').read_text(encoding='utf-8').splitlines(),1):
    if not line.strip(): continue
    try: o=json.loads(line)
    except Exception: continue
    ops.append(o)
print('total ops =', len(ops))
import re
pat=re.compile(r'(delete|remove|rmdir|Remove-Item|del |ensure-fixtures|prep-fixtures|SOURCE-CHECK|after-deletion|rebuild|重建|删除)', re.I)
for o in ops:
    s=json.dumps(o, ensure_ascii=False)
    if pat.search(s):
        argv=o.get('argv') or o.get('command')
        print('  %s | %s | %s' % (o.get('startedAt','?'), str(argv)[:220], str(o.get('note',''))[:80]))
