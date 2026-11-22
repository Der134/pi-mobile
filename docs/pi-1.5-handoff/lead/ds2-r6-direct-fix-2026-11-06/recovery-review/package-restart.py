import hashlib
import json
from pathlib import Path
import subprocess
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'assetgate/app';target=root/'restart-review/app';check=root/'restart-patch-check'
check.mkdir()
items={'product':'lib/engine_service.dart','tests':'test/runtime/engine_lifecycle_test.dart'}
result={}
for group,rel in items.items():
    pre=(source/rel).read_bytes();post=(target/rel).read_bytes();relative='app/'+rel
    baseline=check/relative;baseline.parent.mkdir(parents=True,exist_ok=True);baseline.write_bytes(pre)
    r=subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--',str(baseline),str(target/rel)],capture_output=True)
    assert r.returncode==1
    lines=r.stdout.splitlines(keepends=True)
    for i,line in enumerate(lines):
        if line.startswith(b'diff --git '):lines[i]=f'diff --git a/{relative} b/{relative}\n'.encode()
        elif line.startswith(b'--- '):lines[i]=f'--- a/{relative}\n'.encode()
        elif line.startswith(b'+++ '):lines[i]=f'+++ b/{relative}\n'.encode()
    patch=out/f'restart-{group}.patch';patch.write_bytes(b''.join(lines))
    for flag in (['--check'],[]):
        q=subprocess.run(['git','-c','core.autocrlf=false','apply',*flag,str(patch)],cwd=check,capture_output=True)
        assert q.returncode==0,q.stderr.decode(errors='replace')
    assert baseline.read_bytes()==post
    sha=lambda b:hashlib.sha256(b).hexdigest()
    result[group]={'before':sha(pre),'after':sha(post),'patch':sha(patch.read_bytes()),'check_apply_postimage':True}
(out/'RESTART-PATCHES.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
