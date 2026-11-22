"""Verify final artifacts and write scoped final SHA manifests; no device calls."""
from pathlib import Path
import hashlib
import json
import zipfile

OUT=Path(__file__).resolve().parent
FIX=OUT.parent/'consumer-fix'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
binding=load(FIX/'APK-BINDING.json')
reads=[]
for filename,expected in [('candidate-source.zip',binding['sourceArchiveSha256']),
                          ('pipocket-C4-R2-provider-debug.apk',binding['sha256'])]:
    p=FIX/filename
    hashes=[sha(p),sha(p)]
    assert hashes==[expected,expected]
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
    reads.append({'path':filename,'bytes':p.stat().st_size,'sha256Reads':hashes,'zipValid':True})
manifest=load(FIX/'SOURCE-MANIFEST.json')
with zipfile.ZipFile(FIX/'candidate-source.zip') as z:
    assert len(manifest['files'])==601
    for row in manifest['files']:
        data=z.read(row['path'])
        assert hashlib.sha256(data).hexdigest()==row['sha256']
    assert z.read('app/lib/ui/providers_page.dart')==(FIX/'providers_page.dart').read_bytes()
    assert z.read('app/test/runtime/provider_form_lifecycle_test.dart')==(FIX/'provider_form_lifecycle_test.dart').read_bytes()
archive=load(FIX/'HOST-ARCHIVE.json')
assert sha(FIX/archive['archive'])==archive['sha256']
with zipfile.ZipFile(FIX/archive['archive']) as z:
    assert z.testzip() is None
    for row in archive['fixtureFiles']:
        assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
checks={name:load(FIX/(name+'-command.json')) for name in ['before','after','analyze','logic']}
assert checks['before']['exit']==1
assert all(checks[name]['exit']==0 for name in ['after','analyze','logic'])
assert 'A TextEditingController was used after being disposed.' in (FIX/'before.stdout').read_text(encoding='utf-8')
assert '_dependents.isEmpty' in (FIX/'before.stdout').read_text(encoding='utf-8')
assert 'All tests passed!' in (FIX/'after.stdout').read_text(encoding='utf-8')
assert 'No issues found!' in (FIX/'analyze.stdout').read_text(encoding='utf-8')
assert '63/63' in (FIX/'logic.stdout').read_text(encoding='utf-8')
assert load(FIX/'patch-verification.json')['appliedSha256']==binding['providerSha256']
assert sha(FIX/'providers_page.dart')==binding['providerSha256']
safety=load(OUT/'DEVICE-SAFETY.json')
assert safety['allRecordedInputsHavePriorGate'] and not safety['systemBackRecorded']
assert sha(OUT/'commands.review-snapshot.jsonl')==safety['commandsSnapshotSha256']
assert sha(OUT/'device.review-snapshot.py')==safety['deviceScriptSha256']
device=load(OUT/'FINAL-PROVIDER-VERIFY.json')
assert all(row['rawByteEqual'] and row['semanticEquality'] for row in device['deviceRows'])
residual=load(FIX/'CLEANUP-RESIDUAL.json')
assert residual['existsAfterPolicyRejection'] and not residual['deletionRetryPerformed']
write(FIX/'FINAL-READS.json',{'classification':'FACT','artifactReads':reads,'source601RowsVerified':True,
    'archive20SyntheticRowsVerified':True,'testsFromActualCompletedCommandRecords':checks,
    'deviceBindingSha256':sha(OUT.parent/'tablet/INSTALLED-FINAL-APK.json'),
    'newOwnedTempResidual':residual['ownedRoot'],'cleanupBlockedByPolicy':True})
write(OUT/'VERIFY.json',{'classification':'FACT','reviewerDeviceActions':0,
    'source601RowsVerified':True,'productChanged':['app/lib/ui/providers_page.dart'],
    'addedTest':'app/test/runtime/provider_form_lifecycle_test.dart',
    'actualDeviceProviderStages':len(device['deviceRows']),
    'recordedInputSnapshotCount':len(safety['recordedInputs']),
    'allRecordedInputsHavePriorGate':True,'systemBackRecorded':False,
    'hostChecksExit':{k:v['exit'] for k,v in checks.items()},
    'finalReadsSha256':sha(FIX/'FINAL-READS.json'),
    'providerVerifySha256':sha(OUT/'FINAL-PROVIDER-VERIFY.json'),
    'scope':'Provider save/clear and recorded safety snapshot; root owns later device closeout; old R1 remains frozen',
    'newOwnedTempCleanup':'blocked by policy; residual retained; no retry'})
for root in [FIX,OUT]:
    rows=[{'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
          for p in sorted(root.rglob('*')) if p.is_file() and p.name!='SHA256.json']
    write(root/'SHA256.json',{'classification':'FACT','root':str(root),'selfExcluded':True,'files':rows})
print(json.dumps({'sourceSha256':binding['sourceArchiveSha256'],'apkSha256':binding['sha256'],
    'fixManifestSha256':sha(FIX/'SHA256.json'),'reviewManifestSha256':sha(OUT/'SHA256.json'),
    'fixReportSha256':sha(FIX/'REPORT.md'),'reviewSha256':sha(OUT/'REVIEW.md')}))
