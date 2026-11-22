from pathlib import Path
import json
import tempfile

out=Path(__file__).resolve().parent
roots=[]
for name in ['TEMP.json','FINAL16/TEMP.json','BUNDLE-V2/TEMP.json','VALIDATION/TEMP.json']:
    meta=json.loads((out/name).read_text(encoding='utf-8'))
    path=Path(meta['root']).resolve()
    assert path.parent==Path(tempfile.gettempdir()).resolve()
    assert path.name.startswith(('pipocket-direct-closeout-20261106-','pipocket-final16-runtime-20261106-','pipocket-bundle-v2-recovery-20261106-','pipocket-final-runtime-20261106-'))
    roots.append({'path':str(path),'ownershipRecord':name,'owner':meta.get('owner'),'existsBefore':path.exists()})
denied=[]
for name in ['DS1/CLEANUP.json','DS2/CLEANUP.json','DS3/CLEANUP.json','BUNDLE/CLEANUP.json']:
    obj=json.loads((out/name).read_text(encoding='utf-8'))
    paths=[i['path'] for i in obj.get('targets',[])] if 'targets' in obj else [obj.get('root',obj.get('path'))]
    for path in paths:
        assert path
        denied.append({'path':path,'source':name,'existsAtFinalRead':Path(path).exists(),'rule':'No retry or alternate deletion'})
for path in roots: assert Path(path['path']).resolve() not in {Path(p['path']).resolve() for p in denied}
retained=[{'path':'C:/Users/12648/AppData/Local/Temp/pipocket-bundle-v2-20261106-8f6i23ik','reason':'Original missing-tree forensic root, read-only; no new deletion requested'},{'path':'C:/Users/12648/AppData/Local/Temp/pipocket-bundle-v2-recovery-20261106-oo8f6e5m','reason':'Interrupted recovery partial root, final ownership material incomplete; no deletion requested'}]
(out/'CLEANUP-PLAN.json').write_text(json.dumps({'targets':roots,'oldDeniedRootsNotTouched':denied,'retainedForensicOrUnverifiedRoots':retained,'precondition':'Durable source/patches/assets/APK/fixture sources and all logs verified before cleanup; no active business tests or servers'},indent=2),encoding='utf-8')
print(json.dumps({'ownedRoots':len(roots),'deniedRootsExcluded':len(denied)}))
