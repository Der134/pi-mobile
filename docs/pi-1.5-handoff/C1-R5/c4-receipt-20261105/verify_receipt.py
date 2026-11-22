import hashlib,json,zipfile
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
OUT=Path(__file__).resolve().parent
R5=OUT.parent
BASE=R5.parent
C4=BASE/'C4-R1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def entry(p):return {'path':p.relative_to(BASE).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
expected='da67a1213be8e1cd7df518143d25f512aff8880189f2718c9c82ea21f956a386'
assert sha(C4/'SHA256.json')==expected
manifest=read(C4/'SHA256.json')['files'];assert len(manifest)==366
for r in manifest:
    p=C4/r['path'];assert p.is_file() and sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],r['path']
editor=read(C4/'editor-audit/RESULT.json');execution=read(C4/'editor-audit/EXECUTION.json')
observations=[o for row in editor['rows'] for o in row['observations']]
assert len(editor['rows'])==44 and len(observations)==71
assert all(o['hover']['contents']==[''] for o in observations)
assert all(o['completionTargetItems'] and all(not x.get('documentation') for x in o['completionTargetItems']) for o in observations)
structural=sum(bool(o['valueCompletionResult']['items']) for o in observations)
assert structural==30 and len(editor['controls'])==9 and all(any(x for x in c['hover']['contents']) for c in editor['controls'])
requests={};responses={}
for line in (C4/'editor-audit/raw-protocol.jsonl').read_text(encoding='utf-8').splitlines():
    wire=json.loads(line);m=wire['message']
    if wire['direction']=='client-to-server' and 'method' in m and 'id' in m:requests[m['id']]=m
    if wire['direction']=='server-to-client' and 'id' in m and 'result' in m and 'method' not in m:responses[m['id']]=m['result']
hover=[responses[i] for i,r in requests.items() if r['method']=='textDocument/hover']
completion=[responses[i] for i,r in requests.items() if r['method']=='textDocument/completion']
canonical=lambda obj:json.dumps(obj,sort_keys=True,ensure_ascii=False)
assert Counter(map(canonical,hover))==Counter(canonical(o['hover']) for o in observations)+Counter(canonical(c['hover']) for c in editor['controls'])
assert Counter(map(canonical,completion))==Counter(canonical(o[k]) for o in observations for k in ['valueCompletionResult','completionResult'])
assert execution['serverExitCode']==0 and editor['fixtureDiagnostic']==[] and editor['deniedSchemaRequests']==[]
assert sha(Path(execution['command'][1]))==execution['serverSha256']
assert sha(Path(execution['schemaPath']))==execution['schemaSha256']
with zipfile.ZipFile(C4/'editor-audit/fixtures.zip') as z:assert z.testzip() is None
binding=read(C4/'checks/LATEST-V2-BINDING.json')
latest=BASE/'C3-R4/final-v2/candidate-source.zip';old=BASE/'C3-R4/final/candidate-source.zip';apk=BASE/'C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk'
assert sha(latest)==binding['latestFrozenSourceSha256'] and sha(old)==binding['oldActuallyExecutedSourceSha256']
assert sha(apk)==binding['latestApkSha256']
member_checks=[]
with zipfile.ZipFile(old) as a,zipfile.ZipFile(latest) as b,zipfile.ZipFile(apk) as app:
    assert app.testzip() is None
    for r in binding['consumerFiles']:
        assert a.read(r['path'])==b.read(r['path'])
        h=hashlib.sha256(b.read(r['path'])).hexdigest();assert h==r['latestSha256']
        member_checks.append({'path':r['path'],'sha256':h})
    assert len(member_checks)==11 and len(binding['engineAssets'])==25
    for r in binding['engineAssets']:
        assert a.read(r['path'])==b.read(r['path'])
        name='assets/flutter_assets/'+r['path'].removeprefix('app/')
        assert app.read(name)==b.read(r['path'])
full=read(R5/'COVERAGE-ROWS.json');byid={r['id']:r for r in full}
delta=[]
for r in read(C4/'TWO-ROWS.json'):
    current=byid[r['id']];assert current['owner']==r['owner'] and current['status']==r['originalStatus']=='FACT_PARTIAL'
    delta.append({'id':r['id'],'owner':current['owner'],'status':current['status'],'acceptedLocalEvidence':'generated reference mapping + actual installed JSON language service results + actual current App source boundary','remainingClassification':'UNKNOWN','remaining':'explicit scope decision for nested explanation gaps or a specific supported field defect/repair; candidate device writeback remains a separate unverified product condition; GUI evidence only if part of explicitly supported scope','evidence':['C4-R1/TWO-ROWS.json','C4-R1/editor-audit/RESULT.json','C4-R1/consumer-audit/REPORT.md','C4-R1/checks/LATEST-V2-BINDING.json'],'stateChange':False})
assert len(delta)==2 and Counter(r['status'] for r in full)=={'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2}
result={'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'C4Manifest':{'sha256':expected,'entries':366,'matched':366},'editor':{'version':execution['installedVersion'],'serverSha256':execution['serverSha256'],'serverCurrentBytesMatch':True,'paths':44,'instances':71,'emptyHovers':71,'emptyTargetCompletionDescriptions':71,'structuralValuePositions':structural,'describedControls':9,'rawProtocolHoverResponses':len(hover),'rawProtocolCompletionResponses':len(completion),'resultsMatchRawProtocolByRequestIdsAndContent':True,'GUIObserved':False,'newServiceRunsByC1':0},'latestC3':{'source':entry(latest),'apk':entry(apk),'consumerFilesCompared':member_checks,'assetsCompared':25,'apkZipCRC':True,'assetBytesEqualSource':True,'C4AppChecksWereRunOnOldSource':True,'oldSource':entry(old),'v2WholeAppChecksClaimedByC1':False},'twoRowsDelta':delta,'counts':{'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2},'statusChanges':0,'C4UnrelatedRemaining':'INTERFACE-C3.md cross-process settings coordination remains C4 original task; not a new C1 numbered row','cleanup':'C4 main-task rejected root retained; C1 did not inspect it or retry deletion','newAppOrModelOrGCOrBenchmarkOrDeviceOperations':0}
write('RECEIPT.json',result)
sources=[C4/'SHA256.json',C4/'REPORT.md',C4/'TWO-ROWS.json',C4/'FIELD-44.json',C4/'schema-audit/FULL-FIELD-COVERAGE.json',C4/'editor-audit/RESULT.json',C4/'editor-audit/EXECUTION.json',C4/'editor-audit/raw-protocol.jsonl',C4/'tablet/REPORT.md',C4/'tablet/CLOSEOUT.json',C4/'checks/LATEST-V2-BINDING.json',C4/'INTERFACE-C3.md',C4/'main-task/raw/settings-race/race-result.json',C4/'main-task/cleanup.json',R5/'COVERAGE-ROWS.json',R5/'OPEN-ITEMS.json']
write('INPUTS.json',[entry(p) for p in sources])
print(json.dumps({'C4ManifestMatched':366,'rawHoversMatched':len(hover),'rawCompletionsMatched':len(completion),'consumerFiles':11,'assets':25,'counts':result['counts'],'statusChanges':0},ensure_ascii=False))
