import hashlib
import json
from pathlib import Path
import subprocess

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'app'
target=root/'assetgate/app'
check=root/'assetgate-r2-patch-check'
check.mkdir(exist_ok=True)
products=['lib/engine_service.dart','lib/engine_runtime_deps.dart','lib/ui/engine_page.dart']
tests=['test/runtime/engine_lifecycle_test.dart']
hashes={}
def digest(b):return hashlib.sha256(b).hexdigest()
for group,files in [('product',products),('tests',tests)]:
    patch_bytes=bytearray()
    for rel in files:
        old=(source/rel).read_bytes(); new=(target/rel).read_bytes()
        relpath='app/'+rel
        baseline=check/relpath
        baseline.parent.mkdir(parents=True,exist_ok=True)
        baseline.write_bytes(old)
        r=subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--',str(baseline),str(target/rel)],capture_output=True)
        assert r.returncode==1,rel
        lines=r.stdout.splitlines(keepends=True)
        for i,line in enumerate(lines):
            if line.startswith(b'diff --git '):lines[i]=f'diff --git a/{relpath} b/{relpath}\n'.encode()
            elif line.startswith(b'--- '):lines[i]=f'--- a/{relpath}\n'.encode()
            elif line.startswith(b'+++ '):lines[i]=f'+++ b/{relpath}\n'.encode()
        patch_bytes.extend(b''.join(lines))
        hashes[relpath]={'before':digest(old),'after':digest(new)}
    patch=out/f'assetgate-r2-{group}.patch'
    patch.write_bytes(patch_bytes)
    for flag in (['--check'],[]):
        r=subprocess.run(['git','-c','core.autocrlf=false','apply',*flag,str(patch)],cwd=check,capture_output=True)
        assert r.returncode==0,r.stderr.decode(errors='replace')
    for rel in files:assert (check/'app'/rel).read_bytes()==(target/rel).read_bytes()
    hashes[group+'_patch_sha256']=digest(patch_bytes)
(out/'ASSETGATE-R2-PATCHES.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
print(json.dumps(hashes,indent=2))
