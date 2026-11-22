#!/usr/bin/env python3
import hashlib,json,os,shutil,uuid
from pathlib import Path
source=Path('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/app')
expected='93ae7c464c194ddcdd3a7d76704e935a11271de2c204d786881fbda0dad6fa93'
if hashlib.sha256((source/'lib/engine_service.dart').read_bytes()).hexdigest()!=expected:raise ValueError('source changed')
base=Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve(strict=True)
root=base/('lead-readiness-'+uuid.uuid4().hex);root.mkdir()
def ignore(directory,names):
    return {n for n in names if n in ('build','.gradle','.git','flutter_build')}
shutil.copytree(source,root/'app',ignore=ignore,symlinks=True)
actual=hashlib.sha256((root/'app/lib/engine_service.dart').read_bytes()).hexdigest()
if actual!=expected:raise ValueError('copy changed')
out=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/readiness/PREPARE.json')
out.parent.mkdir(parents=True,exist_ok=True)
with out.open('x',encoding='utf8') as f:json.dump({'root':str(root),'engine_sha256':actual,'source':str(source)},f,indent=2);f.write('\n')
print(root)
