import hashlib
import json
from pathlib import Path
import subprocess
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'app/lib/engine_asset_transaction.dart'
candidate=root/'recovery-review/app/lib/engine_asset_transaction.dart'
check=root/'recovery-r3-patch-check'
relative='app/lib/engine_asset_transaction.dart'
pre=check/relative;pre.parent.mkdir(parents=True);pre.write_bytes(source.read_bytes())
r=subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--',str(pre),str(candidate)],capture_output=True)
assert r.returncode==1
lines=r.stdout.splitlines(keepends=True)
for i,line in enumerate(lines):
    if line.startswith(b'diff --git '):lines[i]=f'diff --git a/{relative} b/{relative}\n'.encode()
    elif line.startswith(b'--- '):lines[i]=f'--- a/{relative}\n'.encode()
    elif line.startswith(b'+++ '):lines[i]=f'+++ b/{relative}\n'.encode()
patch=out/'recovery-r3-product.patch';patch.write_bytes(b''.join(lines))
for flag in (['--check'],[]):
    r=subprocess.run(['git','-c','core.autocrlf=false','apply',*flag,str(patch)],cwd=check,capture_output=True)
    assert r.returncode==0,r.stderr.decode(errors='replace')
assert pre.read_bytes()==candidate.read_bytes()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
result={'before':sha(source),'after':sha(candidate),'patch':sha(patch),'check_apply_postimage':True}
(out/'RECOVERY-R3-PATCH.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
