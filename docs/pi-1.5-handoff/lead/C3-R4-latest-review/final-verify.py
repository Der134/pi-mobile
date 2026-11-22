from pathlib import Path
import hashlib,json,re,subprocess,zipfile

out=Path(__file__).resolve().parent
project=out.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
checks=load(out/'final-fix-checks/RESULT.json')
assert checks['productSourceStable'] and all(c['exit']==0 for c in checks['commands'])
assert '63/63' in (out/'final-fix-checks/logic.stdout').read_text(encoding='utf8',errors='replace')
assert re.search(r'\+70:\s+All tests passed!',(out/'final-fix-checks/runtime.stdout').read_text(encoding='utf8'))
meta=load(out/'structured/variant-delivery.json')
assert sha(out/'structured/diagnostic-leaf-fix.patch')==meta['patchSha256']=='7c1d0e4be49e12812bf9e4ce98f41ac4b21052215ed57af1c88cc6ddae1cc4ab'
source={k.replace('\\','/'):v for k,v in checks['source'].items()}
for row in meta['files']:
    assert sha(out/'structured/variant-files'/row['path'])==row['afterSha256']
    assert source[row['path'].removeprefix('app/')]==row['afterSha256']
with zipfile.ZipFile(out/'structured/diagnostic-leaf-source-overlay.zip') as z:
    assert z.testzip() is None
    assert {n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}=={r['path']:r['afterSha256'] for r in meta['files']}
red=load(out/'structured/leader-red-result.json');green=load(out/'structured/leader-green-result.json')
assert red['cases']==27 and red['failures']==8 and green['cases']==27 and green['failures']==0
bound=load(out/'structured/leader-boundary-results.json')
assert len(bound)==8 and all(x['exit']==0 and x['seconds']<2 for x in bound)
entry=load(out/'entry/RESULTS.json')
assert entry['baseline']['exit']==1 and entry['final']['exit']==0
for key in ['diagnosticDeltaPreserved','diagnosticPathPreserved','syntheticTokenMasked','syntheticBearerMasked','syntheticJsonKeyMasked']:
    assert entry['final']['result'][key]
assert entry['final']['result']['invalidInnerRaw']==0
pipe=load(out/'pipeline/PIPELINE-RESULT.json')
assert pipe['settledReached'] and pipe['finalAssistantObserved'] and not pipe['consumerErrors'] and not pipe['runBarrier'] and not pipe['runUnknown']
assert len(pipe['cards'])==3 and all(x['authoritativeToolOutputMatched'] and not x['running'] and x['imageCount']==1 for x in pipe['cards'])
peer=[]
for folder in ['artifacts','large','render','structured','pipeline','entry']:
    manifest=load(out/folder/'SHA256.json')
    for row in manifest:
        p=out/folder/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],str(p)
    peer.append({'folder':folder,'files':len(manifest),'allMatch':True})
assert sha(project/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip')=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
assert sha(project/'docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/pi.tgz')=='b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801'
tracked=subprocess.run(['git','-C',str(project/'pipocket'),'status','--porcelain=v1','--untracked-files=no'],capture_output=True,check=True).stdout
assert not tracked.strip()
book=(project/'pi-agent-feature-book.md').read_bytes().splitlines(keepends=True)
assert hashlib.sha256(b''.join(book[:2]+book[8:])).hexdigest()=='99124e627c41deae71bb1b1ef50e2df8c9ad2888558251faa17835582c9f98a0'
rows=[]
for p in sorted(out.rglob('*')):
    if p.is_file() and p not in [out/'SHA256.json',out/'FINAL-VERIFY.json']:
        rows.append({'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
(out/'SHA256.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
for row in rows:assert sha(out/row['path'])==row['sha256']
result={'classification':'FACT','files':len(rows),'allDeliveryHashesMatch':True,'peerManifests':peer,'patchSha256':meta['patchSha256'],'patchFiles':2,'sourceOverlayCrc':True,'functionalCases':27,'oldFunctionalFailures':8,'boundedFragmentCases':8,'actualDiagnosticEntryGreen':True,'analyzeExit':0,'logic':'63/63','runtime':'70/70','sourceStable':True,'realPipelinePassed':True,'sharedAppTrackedChanges':0,'schema14AssetUnchanged':True,'diagnosticApkBuilt':False,'deviceOperated':False,'C3Closed':False,'manifestSha256':sha(out/'SHA256.json')}
if (out/'CLEANUP.json').exists():
    cleanup=load(out/'CLEANUP.json')
    assert len(cleanup['roots'])==8 and all(r['rereadAbsent'] and not Path(r['path']).exists() for r in cleanup['roots'])
    assert not cleanup['oldDeniedRootsWrittenOrCleaned']
    result['newTemporaryRootsAbsent']=8
    result['oldDeniedRootsWrittenOrCleaned']=False
(out/'FINAL-VERIFY.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps(result))
