from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])/'first-narrow-check'
work.mkdir()
source=project/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
name='app/test/host/ds1_r2_exception_host.dart'
with zipfile.ZipFile(source) as z:
    p=work/name;p.parent.mkdir(parents=True);p.write_bytes(z.read(name))
old=(project/'docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16/patches/tests-rfc-first-save-budget.patch').read_bytes()
anchor=b"final budget = kind == 'fresh'"
assert old.count(anchor)==1
new=old.replace(anchor,b"final budget = name == 'fresh'")
patch=out/'tests-rfc-first-save-budget-narrow.patch';patch.write_bytes(new)
records=[]
for check in [True,False]:
    argv=['git','-c','core.autocrlf=false','apply',*(['--check'] if check else []),str(patch)]
    result=subprocess.run(argv,cwd=work,capture_output=True)
    records.append({'argv':argv,'exit':result.returncode,'stderr':result.stderr.decode(errors='replace')})
    assert result.returncode==0,result.stderr
result=subprocess.run(['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','format','--output=none',str(p)],capture_output=True)
records.append({'argv':['dart','format','--output=none',str(p)],'exit':result.returncode,'stderr':result.stderr.decode(errors='replace')})
assert result.returncode==0
data={'originalSha256':hashlib.sha256(old).hexdigest(),'correctedSha256':hashlib.sha256(new).hexdigest(),'change':'Only name=fresh receives 240s; fresh-bad-manifest and held cases retain 120s','commands':records,'scope':'Patch applies and parses; runtime suite not rerun, 240 seconds is a host test allowance, not an Android/product performance pass.'}
(out/'DS1-BUDGET-SCOPE-CORRECTION.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({'checkApply':True,'dartParse':True,'sha256':data['correctedSha256']}))
