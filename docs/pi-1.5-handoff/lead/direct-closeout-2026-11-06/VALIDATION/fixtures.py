from pathlib import Path
import hashlib,json,subprocess

OUT=Path(__file__).resolve().parent
PROJECT=OUT.parents[4]
WORK=Path(json.loads((OUT/'TEMP.json').read_text())['root'])
APP=WORK/'repo/app'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=PROJECT/'docs/pi-1.5-handoff/deepseek-workers/DS1-R2/checks/fixtures/prep_cases.py'
script=source.read_text(encoding='utf8')
script=script.replace('ROOT = Path(r"C:\\Users\\12648\\AppData\\Local\\Temp\\pi15-ds1r2-20261105-230106")','ROOT = Path('+repr(str(WORK/'fixtures'))+')')
script=script.replace("PI_TGZ = PROJECT/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz'",'PI_TGZ = Path('+repr(str(APP/'assets/engine/pi.tgz'))+')')
script=script.replace("PI_SHA = '65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'",'PI_SHA = '+repr(sha(APP/'assets/engine/pi.tgz')))
script=script.replace("with zipfile.ZipFile(C3) as z:\n    npm_tgz = z.read('app/assets/engine/npm.tgz')",'npm_tgz = Path('+repr(str(APP/'assets/engine/npm.tgz'))+').read_bytes()')
assert 'ROOT = Path('+repr(str(WORK/'fixtures'))+')' in script
assert not (WORK/'fixtures').exists()
target=WORK/'prepare-ds1-fixtures.py';target.write_text(script,encoding='utf8')
r=subprocess.run(['python','-B',str(target)],capture_output=True,timeout=90)
(OUT/'DS1-PREP.stdout').write_bytes(r.stdout);(OUT/'DS1-PREP.stderr').write_bytes(r.stderr)
assert r.returncode==0,r.stderr
import shutil
for name in ['pi-apk','npm']:
    shutil.copytree(WORK/'fixtures/pristine'/name,WORK/'legacy-repro/case/support'/name)
records=[]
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
    records.append({'path':p.relative_to(WORK/'repo').as_posix(),'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'change':'Test-only mock asset handler supplies actual frozen .so asset bytes to actual ensureLibs; production and expected assertions untouched'})
(OUT/'TEST-ENVIRONMENT-ADAPTATIONS.json').write_text(json.dumps({'fixtureBuilderSource':str(source),'fixtureBuilderSourceSha256':sha(source),'fixtureBuilderAdaptedSha256':sha(target),'fixtureChanges':'New owned root, final actual pi.tgz and npm.tgz as pristine runtime; original case names, controlled manifest13/14/error states, lock and preservation assertions retained. No policy bypass.','nativeFixtureChanges':records,'exit':r.returncode},indent=2),encoding='utf8')
print(json.dumps({'exit':r.returncode,'nativeMockFiles':len(records)}),flush=True)
