from pathlib import Path
import difflib,hashlib,json
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text())['root'])
APP=WORK/'repo/app'
records=[];patch=[]
native_boundary="""    if (key.startsWith('assets/engine/') && key.contains('.so')) {
      final bytes = File(key).readAsBytesSync();
      return ByteData.view(bytes.buffer, bytes.offsetInBytes, bytes.lengthInBytes);
    }
"""
for name,anchor in [
    ('leader_engine_first_create_test.dart',"    if(key!='assets/engine/engine_manifest.json') return null;"),
    ('leader_auth_first_create_test.dart',"        if(key!='assets/engine/engine_manifest.json')return null;"),
    ('leader_auth_lock_test.dart',"    if (key != 'assets/engine/engine_manifest.json') return null;"),
    ('leader_settings_closeout_test.dart',"    final value = switch (key) {"),
    ('leader_exception_classification_test.dart',"   if(key!='assets/engine/engine_manifest.json') return null;"),
    ('ds1_r2_exception_host.dart',"    if (key != 'assets/engine/engine_manifest.json') return null;")]:
    p=APP/'test/host'/name
    before=p.read_bytes();eol='\r\n' if b'\r\n' in before else '\n'
    old=anchor.replace('\n',eol).encode();assert before.count(old)==1,name
    after=before.replace(old,native_boundary.replace('\n',eol).encode()+old)
    p.write_bytes(after)
    relative=p.relative_to(WORK/'repo').as_posix()
    records.append({'path':relative,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'change':'Test-only mock asset handler supplies actual frozen .so asset bytes to actual ensureLibs; production and expected assertions untouched'})
    patch.extend(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+relative,tofile='b/'+relative))
(OUT/'native-fixture-adaptations.patch').write_bytes(''.join(patch).encode())
(OUT/'NATIVE-FIXTURE-ADAPTATIONS.json').write_text(json.dumps(records,indent=2),encoding='utf8')
print(json.dumps({'files':len(records),'expectedAssertionsChanged':False}))
