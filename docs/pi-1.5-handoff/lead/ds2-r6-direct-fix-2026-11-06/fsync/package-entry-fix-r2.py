import hashlib
import json
from pathlib import Path
import subprocess

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
repo=root/'entry-patch-r2-check'
rel=Path('app/lib/engine_asset_transaction.dart')
before=repo/rel
before.parent.mkdir(parents=True,exist_ok=True)
old=(root/rel).read_bytes()
before.write_bytes(old)
after=out/'entry-fix-r2.dart'
p=subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--',str(before),str(after)],capture_output=True)
assert p.returncode==1
lines=p.stdout.splitlines(keepends=True)
for i,line in enumerate(lines):
    if line.startswith(b'diff --git '): lines[i]=b'diff --git a/app/lib/engine_asset_transaction.dart b/app/lib/engine_asset_transaction.dart\n'
    elif line.startswith(b'--- '): lines[i]=b'--- a/app/lib/engine_asset_transaction.dart\n'
    elif line.startswith(b'+++ '): lines[i]=b'+++ b/app/lib/engine_asset_transaction.dart\n'
patch=out/'entry-fix-r2.patch'
patch.write_bytes(b''.join(lines))
for flag in (['--check'],[]):
    p=subprocess.run(['git','-c','core.autocrlf=false','apply',*flag,str(patch)],cwd=repo,capture_output=True)
    assert p.returncode==0,p.stderr.decode(errors='replace')
assert before.read_bytes()==after.read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
info={'before_sha256':sha(old),'after_sha256':sha(after.read_bytes()),'patch_sha256':sha(patch.read_bytes()),'check_apply_postimage':True}
(out/'ENTRY-PATCH-R2.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
print(json.dumps(info,indent=2))
