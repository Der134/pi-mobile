from pathlib import Path
import difflib,hashlib,json,shutil,subprocess,zipfile
out=Path(__file__).resolve().parent;project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
repo=work/'app-copy-fixed-entry';repo.mkdir()
source=project/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    assert all(not Path(n).is_absolute() and '..' not in Path(n).parts and not n.endswith('.keystore') and Path(n).name!='auth.json' for n in z.namelist())
    z.extractall(repo)
commands=[]
for name in ['product-r1-vs-c3r4.patch','tests-r1-vs-c3r4.patch']:
    patch=project/'docs/pi-1.5-handoff/deepseek-workers/DS2-R1/patches'/name
    for option in [['--check'],[]]:
        cmd=['git','-c','core.autocrlf=false','apply',*option,str(patch)]
        p=subprocess.run(cmd,cwd=repo,capture_output=True)
        commands.append({'argv':cmd,'exit':p.returncode,'stderr':p.stderr.decode('utf8',errors='replace')});assert p.returncode==0
post=json.loads((project/'docs/pi-1.5-handoff/deepseek-workers/DS2-R1/product/POST-IMAGES.json').read_text(encoding='utf8'))
checks=[]
for r in post['files']:
    if not r['path'].startswith('app/'):continue
    p=repo/r['path'];assert p.is_file(),str(p)
    actual=hashlib.sha256(p.read_bytes()).hexdigest();assert actual==r['postSha256'],r['path']
    checks.append({'path':r['path'],'sha256':actual})
overlay=project/'docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/C2-INCOMPLETE-OVERLAY.zip'
with zipfile.ZipFile(overlay) as z:
    for n in ['app/assets/engine/lens-assets.tgz','app/assets/engine/lens-assets-manifest.json','app/android/app/src/main/jniLibs/arm64-v8a/libast_grep.so']:
        p=repo/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
shutil.copyfile(repo/'app/lib/engine_setup.dart',out/'ENGINE-SETUP-PREIMAGE.dart')
(out/'PATCH-REPLAY.json').write_text(json.dumps({'commands':commands,'postImages':checks,'repo':str(repo),'scope':'App product/test patch replay plus declared lens assets; no route repack/build/device'},indent=2),encoding='utf8')
print(json.dumps({'source':str(repo),'postImagesMatched':len(checks),'checkApply':True}))
