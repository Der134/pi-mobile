from pathlib import Path
import difflib,hashlib,json,zipfile

project=Path(__file__).resolve().parents[4]
out=project/'docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05'
out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=project/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert sha(source)=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
integration=project/'docs/pi-1.5-handoff/lead/direct-fixes/C2-integrate'
work=Path(json.loads((integration/'work-root.json').read_text(encoding='utf8'))['root'])
repo=work/'repo';frozen=[]
with zipfile.ZipFile(source) as base,zipfile.ZipFile(out/'C2-INCOMPLETE-OVERLAY.zip','w',zipfile.ZIP_DEFLATED) as archive:
    names=[n for n in base.namelist() if not n.endswith('/')]
    extras=['app/lib/lens_assets.dart','app/test/logic/lens_assets_test.dart','app/test/runtime/lens_startup_test.dart','app/assets/engine/lens-assets.tgz','app/assets/engine/lens-assets-manifest.json','app/android/app/src/main/jniLibs/arm64-v8a/libast_grep.so']
    for rel in sorted(set(names+extras)):
        p=repo/rel
        if not p.exists():
            if rel in names:raise RuntimeError('missing base file '+rel)
            continue
        assert p.name.lower() not in ['auth.json','key.properties'] and not rel.endswith('.keystore')
        data=p.read_bytes();before=base.read(rel) if rel in names else None
        if data==before:continue
        archive.writestr(rel,data)
        frozen.append({'path':rel,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'baseSha256':hashlib.sha256(before).hexdigest() if before is not None else None})
    rel='engine/pi-apk/dist/core/package-manager.js';p=work/rel
    archive.write(p,rel)
    frozen.append({'path':rel,'bytes':p.stat().st_size,'sha256':sha(p),'placement':'Separate unpacked W3 engine tree, not yet in pi.tgz'})
with zipfile.ZipFile(out/'C2-INCOMPLETE-OVERLAY.zip') as z:
    assert z.testzip() is None
    for row in frozen:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
(out/'C2-INCOMPLETE-OVERLAY.json').write_text(json.dumps({'status':'INCOMPLETE_NOT_ACCEPTED','baseSourceSha256':sha(source),'sourceTempReadOnly':str(repo),'archiveSha256':sha(out/'C2-INCOMPLETE-OVERLAY.zip'),'files':frozen,'warning':'Selective changed files only, not an independently buildable source. Engine routing is not repacked. Existing logs do not certify Android symlinks or complete suite.'},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'overlayFiles':len(frozen),'zipSha256':sha(out/'C2-INCOMPLETE-OVERLAY.zip')}))
