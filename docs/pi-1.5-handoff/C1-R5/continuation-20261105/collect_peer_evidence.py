import hashlib,json,re,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime,timezone
OUT=Path(__file__).resolve().parent
R5=OUT.parent
BASE=R5.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def entry(p):return {'path':p.relative_to(BASE).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
known=read(R5/'C3-R4-LATEST-BINDING.json')
record={'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'C3':{},'C4':{},'statusChanges':0}
c3=BASE/'C3-R4'; simple=c3/'final/phone-abort-recovery-simple'
record['C3']['latestFrozenSource']=entry(c3/'final/candidate-source.zip')
record['C3']['sourceMatchesR5LatestBinding']=record['C3']['latestFrozenSource']['sha256']==known['sourceArchiveSha256']
record['C3']['latestMainApk']=entry(c3/'final/pipocket-C3-R4-debug.apk')
record['C3']['apkMatchesR5LatestBinding']=record['C3']['latestMainApk']['sha256']==known['apk']['sha256']
record['C3']['installedSimple']=read(simple/'installed-apk.json')
record['C3']['installedSimpleMatchesMain']=record['C3']['installedSimple']['sha256']==record['C3']['latestMainApk']['sha256']
record['C3']['frozenAssetBinding']='../C3-R4-LATEST-BINDING.json (25 assets equal prior C3; 23 equal C1 bytes and two pre-existing CRLF differences)'
cards={}
for p in sorted(simple.glob('abort-review-*.xml')):
    for n in ET.parse(p).iter('node'):
        text=n.attrib.get('content-desc','')
        match=re.search(r'partial-([ABC])-3',text)
        if match and text.startswith('工具 c1_multi'):
            cards.setdefault(match[1],{'xml':p.relative_to(BASE).as_posix(),'description':text,'bounds':n.attrib.get('bounds')})
record['C3']['abortSemanticCards']=cards
record['C3']['screenshotReview']={'classification':'FACT','file':'C3-R4/final/phone-abort-recovery-simple/abort-review-1.png','observed':'manually viewed B card: label B, mode abort, partial-B-3, 15.5s failure indicator and image visible; keyboard occupies lower screen, image clipped','allThreeFullImagesClaimed':False}
record['C3']['screenMetadata']=read(simple/'abort-review-1-screen.json')
record['C3']['simpleFailure']= {'classification':'FACT','entry':entry(simple/'failure.txt'),'text':(simple/'failure.txt').read_text(encoding='utf-8'),'meaning':'navigation unavailable before stop step; not evidence that engine stop failed'}
record['C3']['simpleProbeCleanup']=read(simple/'probe-cleanup.json')
files=[c3/'REPORT.md',c3/'final/frozen.json',c3/'final/apk-binding.json',simple/'installed-apk.json',simple/'abort-review-1.png',simple/'abort-review-1-screen.json',simple/'failure.txt',simple/'probe-cleanup.json',c3/'final/device-fixture/binding.json']+sorted(simple.glob('abort-review-*.xml'))
matrix=c3/'final/phone-matrix'
for name in ['card-observations.json','installed-apk.json','failure.txt','probe-cleanup.json']:
    p=matrix/name
    if p.is_file():files.append(p)
if (matrix/'card-observations.json').is_file():
    observations=read(matrix/'card-observations.json')
    record['C3']['ongoingMatrix']={'classification':'FACT','countsAreObservationsNotPasses':{k:len(v) for k,v in observations.items()},'finalMatrixApproval':False,'input':entry(matrix/'card-observations.json')}
record['C3']['evidenceInputs']=[entry(p) for p in files]
record['C3']['rowDisposition']=[{'id':i,'status':'FACT_PARTIAL','newEvidence':'same frozen main APK + actual phone abort semantic/render evidence','missing':'final per-row Flutter/cache/workload/resource or Android termination/descendant matrix as specified in REMAINING-13'} for i in ['coding-agent-002','coding-agent-030','coding-agent-039','ai-014']]
c4=BASE/'C4-R1'
record['C4']={'threadId':'01a1a9e7-dc70-7a91-b476-0449b2faacb5','title':'C4 核对与修复','latestReportExists':(c4/'REPORT.md').is_file(),'classification':'UNKNOWN','missing':'final 098/115 per-row actual consumer/fields/ref hints and source/assets/APK/device evidence; thread acknowledgement is not execution acceptance','rowStatuses':{'coding-agent-098':'FACT_PARTIAL','coding-agent-115':'FACT_PARTIAL'}}
if (c4/'REPORT.md').is_file():record['C4']['report']=entry(c4/'REPORT.md')
if (c4/'consumer-audit/SHA256.json').is_file() and (c4/'schema-audit/OUTPUTS-SHA256.json').is_file():
    manifest_checks=[]
    for rel in ['consumer-audit/SHA256.json','schema-audit/OUTPUTS-SHA256.json']:
        manifest=c4/rel; items=read(manifest); bad=[]
        for r in items:
            p=manifest.parent/r['path']
            if not p.is_file() or sha(p)!=r['sha256'] or ('bytes' in r and p.stat().st_size!=r['bytes']):bad.append(r['path'])
        assert not bad,(rel,bad)
        manifest_checks.append({'manifest':entry(manifest),'entries':len(items),'matched':len(items)})
    verification=read(c4/'consumer-audit/SOURCE-VERIFY.json')
    fields=read(c4/'schema-audit/FIELD-44.json')
    prior=read(BASE/'C1-R4/evidence/source-audit/model-field-guidance.json')
    assert len(fields['rows'])==44 and {r['pointer'] for r in fields['rows']}=={r['pointer'] for r in prior['missing']}
    assert verification['sourceArchiveSha256']==record['C3']['latestFrozenSource']['sha256']
    full={r['id']:r for r in read(R5/'COVERAGE-ROWS.json')}
    for r in read(c4/'schema-audit/TWO-ROWS.json'):
        assert r['owner']==full[r['id']]['owner'] and r['status']==full[r['id']]['status']
    record['C4']['staticEvidence']={'classification':'FACT','consumerSourceArchiveSha256':verification['sourceArchiveSha256'],'boundToLatestC3Source':True,'manifests':manifest_checks,'fieldSummary':fields['summary'],'original44PointersUnchanged':True,'sourceReport':entry(c4/'consumer-audit/REPORT.md'),'twoRows':entry(c4/'schema-audit/TWO-ROWS.json'),'generatedMappingsAreNotDeviceOrEditorPass':True}
assert record['C3']['sourceMatchesR5LatestBinding'] and record['C3']['apkMatchesR5LatestBinding'] and record['C3']['installedSimpleMatchesMain']
assert set(cards)=={'A','B','C'}
(OUT/'NEW-EVIDENCE.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'sameC3Source':True,'sameMainAndInstalledApk':True,'newPhoneSemanticLabels':sorted(cards),'C4ReportExists':record['C4']['latestReportExists'],'statusChanges':0},ensure_ascii=False))
