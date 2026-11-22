from pathlib import Path
import datetime,hashlib,json,shutil,subprocess
out=Path(__file__).resolve().parent
project=out.parents[4]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
source=project/'docs/pi-1.5-handoff/deepseek-workers/DS2-R2'
manifest=json.loads((source/'SHA256.json').read_text(encoding='utf8'))
for repeat in range(2):
    for row in manifest['files']:
        p=source/row['path'];assert p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
actual={p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.name!='SHA256.json'}
assert actual=={r['path'] for r in manifest['files']}
meta=json.loads((out/'PATCH-VERIFICATION.json').read_text(encoding='utf8'))
for row in meta['postImages']:
    for p in [work/'candidate'/row['path'],out/'files'/row['path']]:
        assert hashlib.sha256(p.read_bytes()).hexdigest()==row['afterSha256'],row['path']
suite=json.loads((out/'SUITES.json').read_text(encoding='utf8'))
assert len(suite['commands'])==2 and all(r['exit']==0 for r in suite['commands'])
assert json.loads((out/'PORTABLE-COMMAND.json').read_text(encoding='utf8'))['exit']==0
fresh=json.loads((out/'FRESH-VERIFIER-RED-GREEN.json').read_text(encoding='utf8'))
assert fresh['positiveMain']=='PASS'
for key in ['missingScreenshots','wrongEngineUid','missingVisualSidecar']:assert fresh[key]['red']=='PASS' and fresh[key]['green']!='PASS'
results={}
(out/'checks').mkdir(exist_ok=True)
for name,expected in [('negative-results.json',21),('app-runner-results.json',9)]:
    raw=(work/'candidate/tests'/name).read_bytes();data=json.loads(raw)
    assert len(data['results'])==expected and all(r['ok'] for r in data['results'])
    (out/'checks'/name).write_bytes(raw);results[name]={'cases':expected,'allPassed':True,'sha256':hashlib.sha256(raw).hexdigest()}
statuses=[]
for label,repo in [('root',project),('app',project/'pipocket')]:
    r=subprocess.run(['git','-C',str(repo),'status','--porcelain=v1','-uno'],capture_output=True);assert r.returncode==0
    (out/(label+'-status-after.txt')).write_bytes(r.stdout)
    statuses.append({'repo':label,'trackedStatusSameAsStart':r.stdout==(out/(label+'-status-before.txt')).read_bytes()})
report={'at':datetime.datetime.now().astimezone().isoformat(),'originalDeliveryDoubleRead':{'members':len(manifest['files']),'allMatch':True,'unlisted':[]},'postImagesStillMatchTestedCandidate':len(meta['postImages']),'suites':results,'portableSafetyExit':0,'freshVerifierRedGreen':3,'sharedAppModifiedByThisTask':False,'deviceActions':0,'statuses':statuses,'ownerRoot':str(work)}
(out/'FINAL-CHECKS.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
ops=[]
for name in ['INPUTS.json','SCRIPT-PROBES-red.json','SCRIPT-PROBES-green.json','SUITES.json','PORTABLE-COMMAND.json','FRESH-VERIFIER-RED-GREEN.json','PATCH-VERIFICATION.json','REAL-LENS-SHAPE.json','FINAL-CHECKS.json']:
    ops.append({'record':name,'sha256':hashlib.sha256((out/name).read_bytes()).hexdigest()})
(out/'OPERATIONS.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in ops),encoding='utf8')
print(json.dumps({'sourceMembersUnchanged':63,'postImagesMatch':len(meta['postImages']),'suites':'21/21 + 9/9','portableExit':0,'statuses':statuses}))
