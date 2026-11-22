from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile

out=Path(__file__).resolve().parent
structured=out/'structured'
work=Path(json.loads((out/'work-root.json').read_text(encoding='utf8'))['root'])
baseline=Path(json.loads((structured/'variant-inputs.json').read_text(encoding='utf8'))['baseline'])
target=work/'leader-leaf-apply'
target.mkdir()
metadata=json.loads((structured/'variant-delivery.json').read_text(encoding='utf8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
for row in metadata['files']:
    before=baseline/row['path']
    assert sha(before.read_bytes())==row['beforeSha256']
    p=target/row['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(before,p)
commands=[]
for flags in [['--check'],[]]:
    args=['git','-c','core.autocrlf=false','apply',*flags,str(structured/'diagnostic-leaf-fix.patch')]
    r=subprocess.run(args,cwd=target,capture_output=True)
    commands.append({'argv':args,'exit':r.returncode,'stderr':r.stderr.decode('utf8',errors='replace')})
    assert r.returncode==0,commands[-1]
for row in metadata['files']:
    assert sha((target/row['path']).read_bytes())==row['afterSha256']
    assert (target/row['path']).read_bytes()==(structured/'variant-files'/row['path']).read_bytes()
with zipfile.ZipFile(structured/'diagnostic-leaf-source-overlay.zip','w',zipfile.ZIP_DEFLATED) as z:
    for row in metadata['files']:z.write(target/row['path'],row['path'])
(out/'leader-patch-verification.json').write_text(json.dumps({'classification':'FACT','patchSha256':sha((structured/'diagnostic-leaf-fix.patch').read_bytes()),'commands':commands,'files':metadata['files'],'byteExact':True,'apkBuilt':False,'deviceTested':False},indent=2),encoding='utf8')
print(json.dumps({'commands':[r['exit'] for r in commands],'files':len(metadata['files']),'byteExact':True}))
