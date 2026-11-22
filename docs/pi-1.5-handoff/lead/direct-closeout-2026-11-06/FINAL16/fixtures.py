from pathlib import Path
import hashlib,json,subprocess

OUT=Path(__file__).resolve().parent
PROJECT=OUT.parents[4]
WORK=Path(json.loads((OUT/'TEMP.json').read_text())['root'])
APP=WORK/'repo/app'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=PROJECT/'docs/pi-1.5-handoff/deepseek-workers/DS1-R2/checks/fixtures/prep_cases.py'
script=source.read_text(encoding='utf8')
script=script.replace('shutil.rmtree(pristine, ignore_errors=True)', 'assert not pristine.exists()').replace('shutil.rmtree(native, ignore_errors=True)', 'assert not native.exists()').replace('shutil.rmtree(cases_dir, ignore_errors=True)', 'assert not cases_dir.exists()')
script=script.replace('ROOT = Path(r"C:\\Users\\12648\\AppData\\Local\\Temp\\pi15-ds1r2-20261105-230106")','ROOT = Path('+repr(str(WORK/'fixtures'))+')')
script=script.replace("PI_TGZ = PROJECT/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz'",'PI_TGZ = Path('+repr(str(APP/'assets/engine/pi.tgz'))+')')
script=script.replace("PI_SHA = '65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'",'PI_SHA = '+repr(sha(APP/'assets/engine/pi.tgz')))
script=script.replace("with zipfile.ZipFile(C3) as z:\n    npm_tgz = z.read('app/assets/engine/npm.tgz')",'npm_tgz = Path('+repr(str(APP/'assets/engine/npm.tgz'))+').read_bytes()')
assert 'ROOT = Path('+repr(str(WORK/'fixtures'))+')' in script
assert not (WORK/'fixtures').exists()
target=WORK/'prepare-ds1-fixtures.py';target.write_text(script,encoding='utf8')
r=subprocess.run(['python','-B',str(target)],capture_output=True,timeout=900)
(OUT/'DS1-PREP.stdout').write_bytes(r.stdout);(OUT/'DS1-PREP.stderr').write_bytes(r.stderr)
assert r.returncode==0,r.stderr
import shutil
for name in ['pi-apk','npm']:
    shutil.copytree(WORK/'fixtures/pristine'/name,WORK/'legacy-repro/case/support'/name)

(OUT/'FIXTURE-PREP.json').write_text(json.dumps({'exit':r.returncode,'sourceSha256':sha(source),'adaptedSha256':sha(target),'scope':'Final frozen pi and npm; original manifest13/14 controlled cases and unchanged preservation assertions; no pre-existing roots deleted'},indent=2),encoding='utf8')
print(json.dumps({'exit':r.returncode}),flush=True)
