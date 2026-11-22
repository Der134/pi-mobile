
import hashlib, json, time
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537')
iso = ROOT/'iso'/'a'
def snap(d):
    out={}
    if not d.exists(): return {'exists':False}
    for p in sorted(d.rglob('*')):
        rel = p.relative_to(d).as_posix()
        st = p.stat()
        if p.is_dir(): out[rel] = {'type':'dir'}
        else: out[rel] = {'type':'file','bytes':st.st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'mtime':st.st_mtime_ns}
    return {'exists':True,'entries':out}
s1 = snap(iso)
print('== immediately after the polluting run ==')
print(json.dumps(s1, ensure_ascii=False, indent=1)[:2500])
print()
for name in ('timed-out-case.json','next-case.json'):
    p = iso/name
    print('--', name, '--', 'MISSING' if not p.exists() else '')
    if p.exists(): print(p.read_text(encoding='utf-8'))
print()
wait=8; print('waiting %d s' % wait); time.sleep(wait)
s2 = snap(iso)
same = json.dumps(s1, sort_keys=True)==json.dumps(s2, sort_keys=True)
print('snapshot identical after %ds = %s' % (wait, same))
if not same:
    for k in set(s1.get('entries',{}))|set(s2.get('entries',{})):
        if s1.get('entries',{}).get(k)!=s2.get('entries',{}).get(k): print('  CHANGED', k)
(ROOT/'checks'/'ISOLATION-STATE.json').write_text(json.dumps({'afterExit':s1,'plus8s':s2,'identical':same,'waitSeconds':wait}, ensure_ascii=False, indent=1), encoding='utf-8')
print('WROTE checks/ISOLATION-STATE.json')
