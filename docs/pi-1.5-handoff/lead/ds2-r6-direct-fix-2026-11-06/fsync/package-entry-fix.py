import hashlib
import json
from pathlib import Path
import subprocess

out = Path(__file__).parent
task = Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
repo = task/'entry-patch-check'
rel = Path('app/lib/engine_asset_transaction.dart')
before = repo/rel
before.parent.mkdir(parents=True,exist_ok=True)
original = (task/rel).read_bytes()
before.write_bytes(original)
after = out/'entry-fix.dart'
r = subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--',str(before),str(after)],capture_output=True)
assert r.returncode == 1
lines = r.stdout.splitlines(keepends=True)
for i,line in enumerate(lines):
    if line.startswith(b'diff --git '): lines[i] = b'diff --git a/app/lib/engine_asset_transaction.dart b/app/lib/engine_asset_transaction.dart\n'
    elif line.startswith(b'--- '): lines[i] = b'--- a/app/lib/engine_asset_transaction.dart\n'
    elif line.startswith(b'+++ '): lines[i] = b'+++ b/app/lib/engine_asset_transaction.dart\n'
patch = out/'entry-fix.patch'
patch.write_bytes(b''.join(lines))
for flag in (['--check'],[]):
    p = subprocess.run(['git','-c','core.autocrlf=false','apply',*flag,str(patch)],cwd=repo,capture_output=True)
    assert p.returncode == 0, p.stderr.decode(errors='replace')
assert before.read_bytes() == after.read_bytes()
sha = lambda x: hashlib.sha256(x).hexdigest()
report={'before_sha256':sha(original),'after_sha256':sha(after.read_bytes()),'patch_sha256':sha(patch.read_bytes()),'check_apply_postimage':True}
(out/'ENTRY-PATCH.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
