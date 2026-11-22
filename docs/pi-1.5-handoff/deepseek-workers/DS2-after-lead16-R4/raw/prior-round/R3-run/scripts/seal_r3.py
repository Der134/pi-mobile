import hashlib, json, shutil
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd'); EV=WS/'evidence'; DL=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R3')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
for n in ['extract-r3.json','lens-dist-patch.json','app-patches-r3.json','engine-heap-patch.json','apk-r3.json','setup-r3.json','setup-r3b.json','r3-run.json','r3-events.jsonl','patches-r3.json']:
    p=EV/n
    if p.exists(): shutil.copyfile(p, DL/'checks'/n)
for n in ['0001-app-lens_assets-tools-symlinks.patch','0002-app-engine_service-heap.patch','0003-lens-dist-managed-tools-path.patch']:
    p=DL/'patches'/n
    if p.exists(): print(n, p.stat().st_size, sha(p))
man={'algorithm':'SHA256','fileCount':0,'excludes':['SHA256.json','checks/POST-SEAL-VERIFY.json'],'files':{}}
for p in sorted(DL.rglob('*')):
    if not p.is_file(): continue
    rel=str(p.relative_to(DL)).replace(chr(92),'/')
    if rel in man['excludes']: continue
    man['files'][rel]={'bytes':p.stat().st_size,'sha256':sha(p)}
man['fileCount']=len(man['files'])
(DL/'SHA256.json').write_text(json.dumps(man,indent=2,ensure_ascii=False),encoding='utf-8')
bad=[rel for rel,row in man['files'].items() if not (DL/rel).is_file() or (DL/rel).stat().st_size!=row['bytes'] or sha(DL/rel)!=row['sha256']]
post={'manifestFileCount':man['fileCount'],'manifestSelfSha256':sha(DL/'SHA256.json'),'doubleReadMismatches':bad,'allMatch':not bad}
(DL/'checks'/'POST-SEAL-VERIFY.json').write_text(json.dumps(post,indent=2),encoding='utf-8')
print(json.dumps(post,indent=1))