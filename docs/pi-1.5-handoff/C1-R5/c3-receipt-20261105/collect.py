import hashlib,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
OUT=Path(__file__).resolve().parent;R5=OUT.parent;BASE=R5.parent;C3=BASE/'C3-R4'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def entry(p):return {'path':p.relative_to(BASE).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
main=C3/'final-v2';safe=C3/'trace-life-safe';phone=main/'phone-recovery-and-cases';diag=safe/'phone-diagnostic-safe';tablet=main/'tablet-recovery-and-cases'
prior=read(R5/'c4-receipt-20261105/RECEIPT.json')['latestC3']
artifacts=[]
for p,expected in [(main/'candidate-source.zip',prior['source']['sha256']),(main/'pipocket-C3-R4-v2-debug.apk',prior['apk']['sha256']),(safe/'pipocket-C3-R4-v2-life-safe-debug.apk',read(safe/'apk-binding.json')['sha256'])]:
    e=entry(p);assert e['sha256']==expected
    if p.suffix=='.apk':
        with zipfile.ZipFile(p) as z:assert z.testzip() is None
        e['zipCRC']=True
    artifacts.append(e)
for p in [main/'phone-matrix/installed-apk.json',phone/'installed-apk.json',main/'phone-interrupt/installed-apk.json',tablet/'installed-apk.json']:
    assert read(p)['sha256']==prior['apk']['sha256']
assert read(diag/'installed-apk.json')['sha256']==artifacts[2]['sha256']
large=read(phone/'large-observation.json');assert not large['found'] and large['seenRunning'] and large['newRequests']==2
requests=[json.loads(l) for l in (phone/'server/requests.jsonl').read_text(encoding='utf-8').splitlines()]
large_requests=[r for r in requests if r['mode']=='large'];assert len(large_requests)==2
first=next(r for r in large_requests if not r['followup']);pieces={}
for line in first['response'].splitlines():
    if not line.startswith('data: ') or line=='data: [DONE]':continue
    frame=json.loads(line[6:])
    for choice in frame.get('choices',[]):
        for call in choice.get('delta',{}).get('tool_calls',[]):
            pieces[call['index']]=pieces.get(call['index'],'')+call.get('function',{}).get('arguments','')
arguments={i:json.loads(s) for i,s in pieces.items()};assert len(arguments[0]['blob'])==512000
large_summary=[{'serial':r['serial'],'followup':r['followup'],'responseBytes':len(r['response'].encode('utf-8'))} for r in large_requests]
case_evidence={};case_inputs=[]
for mode,folder in [('success',main/'phone-matrix'),('abort',main/'phone-matrix'),('error',phone)]:
    observed={}
    for p in sorted(folder.glob(mode+'-review-*.xml')):
        case_inputs.append(p)
        for n in ET.parse(p).iter('node'):
            text=n.attrib.get('content-desc','');label=re.search(r'"label"\s*:\s*"([ABC])"',text)
            if not text.startswith('工具 c1_multi') or not label or not re.search(r'"mode"\s*:\s*"'+mode+'"',text):continue
            key=label[1];expected=('partial-'+key+'-3') if mode=='abort' or (mode=='error' and key=='B') else ('FINAL-'+key)
            if expected in text:
                observed.setdefault(key,{'xml':p.relative_to(BASE).as_posix(),'description':text,'imageMarkers':text.count('图片 ·'),'expectedTextObserved':expected})
    assert set(observed)=={'A','B','C'},(mode,list(observed))
    case_evidence[mode]=observed
trace=[json.loads(l) for l in (diag/'engine-rpc-trace.jsonl').read_text(encoding='utf-8').splitlines()]
phases=['signal','process-exit','writer-close-begin','writer-close-ok'];lifecycle=[]
for index,r in enumerate(trace):
    if r['phase'] in phases:lifecycle.append({'line':index+1,'phase':r['phase'],'generation':r['generation'],'at':r['at'],'data':json.loads(r['raw'])})
assert [r['phase'] for r in lifecycle]==phases
assert lifecycle[0]['data']['sent'] is True and lifecycle[1]['data']['code']==143
assert {r['data']['pid'] for r in lifecycle}=={23441}
full=read(R5/'COVERAGE-ROWS.json');byid={r['id']:r for r in full}
assert len(full)==134 and Counter(r['status'] for r in full)=={'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2}
missing={
 'coding-agent-002':'large主包未完成的原因和完整终态；同条件冷/热缓存负载、时间/资源、图片像素与目标设备条件',
 'coding-agent-039':'最终代码/工具行Markdown和高亮缓存的实际消费；large完整终态及图文像素；页面语义无协议ID，需原帧关联',
 'ai-014':'同条件增量解析、归并与可见渲染各层工作量/时间/资源；已有采样不证明复杂度或提速',
 'coding-agent-030':'主包signal/writer close直接归因、忽略SIGTERM、PGID及所有后代退出、真实设备旧代晚帧；安全诊断包不能替代主包全部条件'}
rows=[{'id':i,'owner':byid[i]['owner'],'status':byid[i]['status'],'newEvidenceClassification':'FACT','remainingClassification':'UNKNOWN','missingForClosure':reason,'stateChange':False} for i,reason in missing.items()]
record={'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'artifacts':artifacts,'installedRecordsMatchMainAndSafeSkus':True,'reusedAssetConsumerMapping':'../c4-receipt-20261105/RECEIPT.json (same v2 source/APK; 11 consumers and25 assets; no reconstruction)','mainPhone':{'caseSemanticEvidence':case_evidence,'stopBefore':read(phone/'before-engine-stop-processes.json'),'stopAfter':read(phone/'after-engine-stop-processes.json'),'restartAfter':read(phone/'after-engine-restart-processes.json'),'engineLog':(phone/'engine-2026-11-05.log').read_text(encoding='utf-8'),'large':{'observation':large,'requests':large_summary,'actualArgumentBlobCharacters':len(arguments[0]['blob']),'toolLabels':[v['label'] for v in arguments.values()],'cause':'UNKNOWN','priorCandidatePassReused':False},'interrupt':read(main/'phone-interrupt/interrupt-observation.json'),'mainWriterCloseOrAllDescendantsProved':False},'diagnosticSafe':{'binding':read(safe/'frozen.json'),'apk':artifacts[2]['sha256'],'lifecycleEvents':lifecycle,'result':read(diag/'abort-recovery.json'),'synchronousLoggingCanAffectTiming':True,'mainApkProofClaimed':False,'unsafeDiagnosticTraceReadOrExported':False},'tablet':{'installed':read(tablet/'installed-apk.json'),'screen':read(tablet/'launched-screen.json'),'semanticClickableNodes':sum(n.attrib.get('clickable')=='true' for n in ET.parse(tablet/'engine-initial.xml').iter('node')),'failure':(tablet/'failure.txt').read_text(encoding='utf-8'),'functionalCasesCompleted':False},'fourRowsDelta':rows,'counts':{'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2},'statusChanges':0,'newModelOrDeviceOrAppCheckOrBuildOrGcOrBenchmarkOperations':0,'temporaryRootsCreated':0}
write('RECEIPT.json',record)
files=[C3/'REPORT.md',C3/'MATRIX.md',C3/'final-artifact-audit.json',main/'frozen.json',main/'apk-binding.json',phone/'installed-apk.json',phone/'large-observation.json',phone/'server/requests.jsonl',phone/'before-engine-stop-processes.json',phone/'after-engine-stop-processes.json',phone/'after-engine-restart-processes.json',phone/'engine-2026-11-05.log',phone/'large-live-meminfo.txt',phone/'large-live-ps.txt',phone/'large-live-system-meminfo.txt',main/'phone-interrupt/interrupt-observation.json',safe/'frozen.json',safe/'apk-binding.json',safe/'trace-safe.patch',safe/'source-before.json',safe/'redaction-corrected.log',diag/'installed-apk.json',diag/'engine-rpc-trace.jsonl',diag/'abort-recovery.json',tablet/'installed-apk.json',tablet/'launched-screen.json',tablet/'engine-initial.xml',tablet/'failure.txt']
files+=list(phone.glob('large-result-*.xml'))+list(phone.glob('large-result-*.png'))
files+=case_inputs+[phone/'large-result-29-screen.json']
write('INPUTS.json',[entry(p) for p in files])
print(json.dumps({'artifacts':len(artifacts),'large':large_summary,'blobCharacters':512000,'elapsedSeconds':large['elapsedSeconds'],'diagnosticLifecycleEvents':len(lifecycle),'tabletClickableNodes':record['tablet']['semanticClickableNodes'],'rows':4,'statusChanges':0},ensure_ascii=False))
