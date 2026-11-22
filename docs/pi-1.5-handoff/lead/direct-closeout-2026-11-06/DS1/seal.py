from pathlib import Path
import datetime,hashlib,json,tempfile
OUT=Path(__file__).resolve().parent
work=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
assert work.resolve().parent==Path(tempfile.gettempdir()).resolve()
assert work.name.startswith('pi15-ds1close-')
(OUT/'CLEANUP.json').write_text(json.dumps({'classification':'FACT','root':str(work),'request':'Native inline PowerShell validates owned absolute TEMP child then Remove-Item -LiteralPath -Recurse and readback','toolResult':'CreateProcess rejected: blocked by policy','processCreated':False,'deletionExecuted':False,'existsAfterRejectedCall':work.exists(),'readOnlyContainmentCheckAfterRejection':True,'oldRetainedRootsTouched':False,'policyOverrideOrAlternateRetry':False,'state':'Retained; root notified not to retry this rejected deletion'},indent=2),encoding='utf8')
testnames=['leader_settings_closeout_test.dart','leader_auth_lock_test.dart','leader_engine_first_create_test.dart','leader_auth_first_create_test.dart','leader_exception_classification_test.dart']
(OUT/'TEST-SOURCE-HASHES.json').write_text(json.dumps({'classification':'FACT','files':[{'path':n,'sha256':hashlib.sha256((OUT/n).read_bytes()).hexdigest()} for n in testnames],'engineModuleCoverage':'Unbundled modules only; bundle_runtime_closeout owns actual bundled CLI'},indent=2),encoding='utf8')
manifest=OUT/'SHA256.json'
files=sorted((p for p in OUT.rglob('*') if p.is_file() and p!=manifest),key=lambda p:p.relative_to(OUT).as_posix())
rows=[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
manifest.write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'selfIncluded':False,'scope':'DS1 direct closeout App patches, unbundled engine modules, actual-entry host proofs and existing-contract regressions; not Android/bundled CLI acceptance','files':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for repeat in range(2):
    assert {p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file() and p!=manifest}=={r['path'] for r in rows}
    for row in rows:
        p=OUT/row['path'];assert p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
print(json.dumps({'members':len(rows),'doubleReadAllMatch':True,'sha256Manifest':hashlib.sha256(manifest.read_bytes()).hexdigest(),'bytes':sum(r['bytes'] for r in rows),'ownedTempRetainedAfterPolicyRejection':work.exists()}))
