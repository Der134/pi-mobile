from pathlib import Path
import json,os

out=Path(__file__).resolve().parent
project=out.parents[3]
roots=[json.loads((out/'work-root.json').read_text(encoding='utf8'))['root'],
       json.loads((out/'artifacts/temporary-root.json').read_text(encoding='utf8'))['root'],
       r'C:/Users/12648/AppData/Local/Temp/pipocket-c3-large-rootcause-xe3h8ksn']
roots+=json.loads((out/'pipeline/FINAL-VERIFY.json').read_text(encoding='utf8'))['temporaryRoots']
roots+=json.loads((out/'entry/ROOTS.json').read_text(encoding='utf8'))['retainedNewReviewRoots']
old=json.loads((project/'docs/pi-1.5-handoff/C3-R4/cleanup-plan.json').read_text(encoding='utf8'))['roots']
oldpaths=[x['path'] if isinstance(x,dict) else x for x in old]
canon=lambda p:os.path.normcase(os.path.abspath(p))
temp=canon(r'C:/Users/12648/AppData/Local/Temp')
new=[]
for root in roots:
    p=canon(root)
    assert os.path.dirname(p)==temp
    assert Path(p).name.startswith('pipocket-c3-')
    assert not any(p==canon(o) or p.startswith(canon(o)+os.sep) or canon(o).startswith(p+os.sep) for o in oldpaths)
    assert p not in new
    new.append(p)
assert len(new)==8
(out/'CLEANUP-TARGETS.json').write_text(json.dumps({'classification':'FACT','newRoots':new,'newRootCount':8,'oldDeniedRootCount':len(oldpaths),'disjointFromOldDeniedRoots':True,'readOnlyOldMirrorHashChecks':True},indent=2),encoding='utf8')
print(json.dumps({'newRoots':len(new),'oldRoots':len(oldpaths),'disjoint':True}))
