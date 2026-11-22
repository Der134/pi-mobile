import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

out=Path(__file__).parent
prep=json.loads((out/'PREPARE.json').read_text(encoding='utf-8'))
build=json.loads((out/'BUILD.json').read_text(encoding='utf-8'))
assert build['build']['exit']==0 and build['build']['built_message']
app=Path(prep['target']); apk=app/'build/app/outputs/flutter-apk/app-debug.apk'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
assets={}
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    for name in ('engine_manifest.json','pi.tgz','npm.tgz','lens-assets.tgz','lens-assets-manifest.json'):
        source=app/'assets/engine'/name
        digest=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/'+name)).hexdigest()
        assert digest==sha(source)
        assets[name]=digest
    for name in ('libnode.so','libast_grep.so','libbash.so'):
        source=app/'android/app/src/main/jniLibs/arm64-v8a'/name
        digest=hashlib.sha256(z.read('lib/arm64-v8a/'+name)).hexdigest()
        assert digest==sha(source)
        assets[name]=digest
    manifest=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
    assert manifest['assetVersion']==16 and manifest['piVersion']=='1.5.0'
assert assets['lens-assets.tgz']==prep['v6_assets']['lens-assets.tgz']
assert assets['lens-assets-manifest.json']==prep['v6_assets']['lens-assets-manifest.json']
tools=Path('D:/Android/sdk/build-tools/36.0.0')
commands={'apksigner':[str(tools/'apksigner.bat'),'verify','--verbose','--print-certs',str(apk)],
          'aapt':[str(tools/'aapt.exe'),'dump','badging',str(apk)]}
results={}
for name,cmd in commands.items():
    p=subprocess.run(cmd,capture_output=True)
    (out/f'{name}.stdout.log').write_bytes(p.stdout)
    (out/f'{name}.stderr.log').write_bytes(p.stderr)
    assert p.returncode==0
    if name=='aapt':assert b"package: name='com.pipocket.pipoc.codexlensv6.debug'" in p.stdout
    results[name]={'argv':cmd,'exit':p.returncode}
dest=out/'pipocket-lens-v6-diagnostic-debug.apk'
shutil.copyfile(apk,dest)
first=sha(dest); source_sha=sha(apk); second=sha(dest)
assert first==source_sha==second
report={'source_apk':str(apk),'delivery_apk':str(dest),'sha256':first,'bytes':dest.stat().st_size,'zip_test':'ok','source_delivery_equal_double_read':True,'assets_and_native':assets,'engine_manifest':manifest,'package':prep['package'],'commands':results}
(out/'APK-VERIFY.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
