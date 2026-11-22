from pathlib import Path
import difflib,hashlib,json,subprocess,tempfile,zipfile
OUT=Path(__file__).resolve().parent
PROJECT=OUT.parents[4]
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
DS=PROJECT/'docs/pi-1.5-handoff/deepseek-workers/DS1-R2'
names=['engine_setup.dart','engine_service.dart','engine_runtime_deps.dart','settings_manager.dart']
rows=[];parts=[]
base=Path(tempfile.mkdtemp(prefix='settings-patch-check-',dir=WORK))
with zipfile.ZipFile(PROJECT/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip') as z:
    for name in names:
        relative='app/lib/'+name
        before=(DS/'files'/relative).read_bytes() if (DS/'files'/relative).exists() else z.read(relative)
        after=(WORK/'repo'/relative).read_bytes()
        dest=OUT/'files'/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(after)
        check=base/relative;check.parent.mkdir(parents=True,exist_ok=True);check.write_bytes(before)
        parts.extend(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+relative,tofile='b/'+relative))
        rows.append({'path':relative,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest()})
patch=OUT/'product-settings-closeout-on-ds1-r2.patch';patch.write_bytes(''.join(parts).encode())
commands=[]
for flags in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*flags,str(patch)]
    p=subprocess.run(argv,cwd=base,capture_output=True);assert p.returncode==0,p.stderr
    commands.append({'argv':argv,'exit':p.returncode})
for row in rows:assert hashlib.sha256((base/row['path']).read_bytes()).hexdigest()==row['afterSha256']
test=OUT/'leader_settings_closeout_test.dart'
target=OUT/'files/app/test/host/leader_settings_closeout_test.dart';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(test.read_bytes())
testpatch=OUT/'tests-settings-closeout.patch'
testpatch.write_text(''.join(difflib.unified_diff([],test.read_text(encoding='utf8').splitlines(True),fromfile='/dev/null',tofile='b/app/test/host/leader_settings_closeout_test.dart')),encoding='utf8',newline='')
for flags in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*flags,str(testpatch)]
    p=subprocess.run(argv,cwd=base,capture_output=True);assert p.returncode==0,p.stderr
    commands.append({'argv':argv,'exit':p.returncode})
(OUT/'SETTINGS-PATCH-VERIFICATION.json').write_text(json.dumps({'files':rows,'commands':commands,'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'testSha256':hashlib.sha256(test.read_bytes()).hexdigest(),'scope':'Settings seed/migration, quarantine classification, and no bare-write preinstall fallback; auth not included'},indent=2),encoding='utf8')
print(json.dumps({'productFiles':len(rows),'checkApplyAndBytes':True,'patch':str(patch)}))
