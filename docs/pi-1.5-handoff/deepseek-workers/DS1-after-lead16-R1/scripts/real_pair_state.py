
import hashlib, json, time
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537')
sup = ROOT/'r1pair-first-save'/'support'
def snap(d):
    out={}
    if not d.exists(): return {'exists':False,'entries':{}}
    for p in sorted(d.rglob('*')):
        rel=p.relative_to(d).as_posix(); st=p.stat()
        out[rel]={'type':'dir'} if p.is_dir() else {'type':'file','bytes':st.st_size,'mtime_ns':st.st_mtime_ns}
    return {'exists':True,'entries':out}
s1=snap(sup)
print('support exists =', s1['exists'], 'entries =', len(s1['entries']))
staging=[k for k in s1['entries'] if '.engine-assets-staging' in k]
print('staging entries =', len(staging), staging[:6])
active=[k for k in s1['entries'] if '.engine-assets-active' in k]
print('active marker entries =', active)
lock=[k for k in s1['entries'] if 'lock' in k.lower()][:6]
print('lock-ish entries =', lock)
time.sleep(8)
s2=snap(sup)
same=json.dumps(s1,sort_keys=True)==json.dumps(s2,sort_keys=True)
print('identical after 8 s =', same)
changed=[k for k in set(s1['entries'])|set(s2['entries']) if s1['entries'].get(k)!=s2['entries'].get(k)]
print('changed =', len(changed), changed[:8])
(ROOT/'checks'/'REAL-PAIR-STATE.json').write_text(json.dumps({'support':str(sup),'afterExit':{'exists':s1['exists'],'entries':len(s1['entries']),'stagingEntries':len(staging),'activeMarker':active,'lockEntries':lock},'plus8s':{'entries':len(s2['entries'])},'identicalAfter8s':same,'changed':changed[:20]}, ensure_ascii=False, indent=1), encoding='utf-8')
print('WROTE checks/REAL-PAIR-STATE.json')
