import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import tempfile
import zipfile

out=Path(__file__).resolve().parent
evidence=out/'handoff-20261105'
source=out.parent/'C3-R4/final-v2/candidate-source.zip'
expected=json.loads((out.parent/'C3-R4/final-v2/frozen.json').read_text(encoding='utf8'))['sha256']
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while b:=f.read(1024*1024): h.update(b)
    return h.hexdigest()
if digest(source)!=expected: raise RuntimeError('source archive mismatch')
manifest=json.loads((evidence/'lens-assets-manifest.json').read_text(encoding='utf8'))
asset=out/'lens-assets-candidate.tgz'
if digest(asset)!=manifest['archiveSha256']: raise RuntimeError('candidate asset mismatch')
rows=[]
with tempfile.TemporaryDirectory(prefix='pipocket-c2-replay-') as temp:
    root=Path(temp).resolve()
    with zipfile.ZipFile(source) as z:
        if z.testzip(): raise RuntimeError('invalid source archive')
        for name in z.namelist():
            p=PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or p.name.lower()=='auth.json': raise RuntimeError('unsafe source path')
        z.extractall(root)
    def run(name,args,cwd):
        p=subprocess.run(args,cwd=cwd,capture_output=True,timeout=180)
        (evidence/('replay-'+name+'.stdout')).write_bytes(p.stdout)
        (evidence/('replay-'+name+'.stderr')).write_bytes(p.stderr)
        rows.append({'name':name,'argv':args,'cwd':str(cwd),'exit':p.returncode})
        (evidence/'replay-commands.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
        if p.returncode: raise RuntimeError(name)
    patch=str(evidence/'lens-assets-draft.patch')
    run('patch-check',['git','-c','core.autocrlf=false','apply','--ignore-space-change','--check',patch],root)
    run('patch-apply',['git','-c','core.autocrlf=false','apply','--ignore-space-change',patch],root)
    app=root/'app'
    (app/'assets/engine/lens-assets.tgz').write_bytes(asset.read_bytes())
    (app/'assets/engine/lens-assets-manifest.json').write_bytes((evidence/'lens-assets-manifest.json').read_bytes())
    run('pub-get',[r'F:\flutter-sdk\bin\flutter.bat','pub','get','--offline'],app)
    run('analyze',[r'F:\flutter-sdk\bin\dart.bat','analyze','lib/lens_assets.dart','lib/engine_asset_transaction.dart','tool/c2_lens_assets_test.dart'],app)
    run('test',[r'F:\flutter-sdk\bin\dart.bat','run','tool/c2_lens_assets_test.dart'],app)
result={'source_sha256':expected,'asset_sha256':manifest['archiveSha256'],'patch_sha256':digest(evidence/'lens-assets-draft.patch'),'commands':rows,'temporary_root_removed':not root.exists(),'scope':'host draft asset installer only; no Android or engine startup'}
(evidence/'replay-result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result,indent=2))
