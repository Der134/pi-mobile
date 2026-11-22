from pathlib import Path
import hashlib
import json
import subprocess
import tempfile
import zipfile

out=Path(__file__).resolve().parent
project=out.parents[3]
worker=project/'docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16'
source=project/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659'
work=Path(tempfile.mkdtemp(prefix='pipocket-ds1-ds3-review-20261106-'))
(out/'TEMP.json').write_text(json.dumps({'root':str(work),'owner':'leader review only'},indent=2),encoding='utf-8')
names=['app/test/host/ds1_r2_exception_host.dart','app/test/host/leader_settings_closeout_test.dart']
with zipfile.ZipFile(source) as z:
    for name in names:
        p=work/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name))
original=(worker/'patches/tests-rfc-closeout-first-save-budget.patch').read_bytes()
needle=b'timeout: const Timeout(Duration(seconds: 240));'
assert original.count(needle)==1
fixed=original.replace(needle,b'timeout: const Timeout(Duration(seconds: 240)));')
patch=out/'tests-rfc-closeout-first-save-budget-fixed.patch'
patch.write_bytes(fixed)
commands=[]
for item in [worker/'patches/tests-rfc-first-save-budget.patch',patch]:
    for dry in [True,False]:
        argv=['git','-c','core.autocrlf=false','apply',*(['--check'] if dry else []),str(item)]
        p=subprocess.run(argv,cwd=work,capture_output=True)
        commands.append({'argv':argv,'exit':p.returncode,'stderr':p.stderr.decode(errors='replace')})
        assert p.returncode==0,p.stderr
for name in names:
    argv=['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','format','--output=none',str(work/name)]
    p=subprocess.run(argv,capture_output=True)
    commands.append({'argv':argv,'exit':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')})
    assert p.returncode==0,p.stderr
record={'originalPatchSha256':hashlib.sha256(original).hexdigest(),'correctedPatchSha256':hashlib.sha256(fixed).hexdigest(),'correction':'One missing closing parenthesis; no expected assertion changed','commands':commands,'scope':'Patch applies and both resulting Dart files parse. This does not establish that 240 seconds is an approved product performance target or that the complete host suite passes.'}
(out/'DS1-PATCH-CORRECTION.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps({'checkApply':True,'dartParse':True,'correctedPatchSha256':record['correctedPatchSha256']}))
