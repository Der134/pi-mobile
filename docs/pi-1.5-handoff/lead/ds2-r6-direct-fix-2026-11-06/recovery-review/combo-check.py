import hashlib
import json
from pathlib import Path
import subprocess
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
check=root/'recovery-entry-r3-combo-check'
file=check/'app/lib/engine_asset_transaction.dart'
file.parent.mkdir(parents=True)
file.write_bytes((root/'app/lib/engine_asset_transaction.dart').read_bytes())
patches=[out.parent/'fsync/entry-fix-r2.patch',out/'recovery-r3-product.patch']
steps=[]
for patch in patches:
    for flag in (['--check'],[]):
        r=subprocess.run(['git','-c','core.autocrlf=false','apply',*flag,str(patch)],cwd=check,capture_output=True)
        steps.append({'patch':str(patch),'flag':flag,'exit':r.returncode,'stderr':r.stderr.decode(errors='replace')})
        assert r.returncode==0,steps[-1]
result={'steps':steps,'combined_after_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'limitation':'bytewise apply only; combined runtime not tested'}
(out/'COMBO-CHECK-R3.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
