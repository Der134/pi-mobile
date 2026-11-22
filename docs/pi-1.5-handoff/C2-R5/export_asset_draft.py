import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

out=Path(__file__).resolve().parent
evidence=out/'handoff-20261105'
candidate=Path(json.loads((evidence/'candidate-input.json').read_text())['candidate_root'])
archive=out.parent/'C3-R4/final-v2/candidate-source.zip'
paths=['app/lib/engine_asset_transaction.dart','app/lib/lens_assets.dart','app/pubspec.yaml','app/pubspec.lock','app/tool/c2_lens_assets_test.dart']
parts=[]
with zipfile.ZipFile(archive) as z:
    names=set(z.namelist())
    for path in paths:
        old=z.read(path).decode('utf8').replace('\r\n','\n').splitlines(keepends=True) if path in names else []
        new=(candidate/path).read_text(encoding='utf8').splitlines(keepends=True)
        parts.extend(difflib.unified_diff(old,new,fromfile='a/'+path if old else '/dev/null',tofile='b/'+path,n=3))
patch=''.join(parts).encode('utf8')
(evidence/'lens-assets-draft.patch').write_bytes(patch)
(evidence/'lens-assets-manifest.json').write_bytes((candidate/'app/assets/engine/lens-assets-manifest.json').read_bytes())
with tempfile.TemporaryDirectory(prefix='pipocket-c2-patch-check-') as tmp:
    base=Path(tmp)
    with zipfile.ZipFile(archive) as z:
        for path in paths:
            if path in names: z.extract(path,base)
    results=[]
    for args in [['git','-c','core.autocrlf=false','apply','--ignore-space-change','--check',str(evidence/'lens-assets-draft.patch')],['git','-c','core.autocrlf=false','apply','--ignore-space-change',str(evidence/'lens-assets-draft.patch')]]:
        p=subprocess.run(args,cwd=base,capture_output=True)
        results.append({'argv':args,'exit':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')})
        if p.returncode: raise RuntimeError(results[-1])
    differing=[p for p in paths if (base/p).read_bytes()!=(candidate/p).read_bytes()]
    semantic=[p for p in differing if (base/p).read_bytes().replace(b'\r\n',b'\n')!=(candidate/p).read_bytes().replace(b'\r\n',b'\n')]
result={'scope':'draft installer only; not connected to product startup','patch_sha256':hashlib.sha256(patch).hexdigest(),'commands':results,'line_ending_differences':differing,'semantic_differences':semantic}
(evidence/'draft-patch-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result,indent=2))
if semantic: raise SystemExit(1)
