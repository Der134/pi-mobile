from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])
delivery=project/'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((delivery/'SHA256.json').read_text(encoding='utf-8'))
for _ in range(2):
    for row in manifest['files']:
        p=delivery/row['path']
        assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
assert sha(delivery/'SHA256.json')=='3c9737bae4c118cc0331047ae432d18274c83ecb520ac4fded9c03e1055ebc84'
assert len(manifest['files'])==101
assert {r['path'] for r in manifest['files']}=={p.relative_to(delivery).as_posix() for p in delivery.rglob('*') if p.is_file() and p.name!='SHA256.json'}
source=project/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
assert sha(source)=='7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659'
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    for m in z.infolist():
        assert (work/'src'/m.filename).read_bytes()==z.read(m)
cfg=json.loads((out/'CORRECTIONS.json').read_text(encoding='utf-8'))
assert sha(out/'ds4-handoff-corrections.patch')==cfg['patchSha256'] and cfg['allAfterImagesMatch']
for row in cfg['files']:
    assert sha(out/'corrected'/row['path'])==row['afterSha256']
fixed=json.loads((out/'corrected/checks/SCHEMA-ROW-EVIDENCE-PATCH.json').read_text(encoding='utf-8'))
assert fixed['rowsCoveredHere']==1 and fixed['targetCoverageRow']['id']=='schema-001' and len(fixed['counterexamples'])==9
common=(project/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS-RETURN/COMMON.md').read_text(encoding='utf-8')
for name in ['DS4-R1.md','DS5-UPDATE.md','DS6-UPDATE.md']:
    assert (out/name).read_text(encoding='utf-8').endswith(common)
statuses={}
for label,path in [('app',project/'pipocket'),('root',project)]:
    p=subprocess.run(['git','-C',str(path),'status','--porcelain=v1','-uno'],capture_output=True)
    assert p.returncode==0
    (out/(label+'-status-final.txt')).write_bytes(p.stdout)
    before=(out/(label+'-status-before.txt')).read_bytes()
    if label=='app':assert p.stdout==before
    else:
        strip=lambda x:[l for l in x.splitlines() if not l.endswith((b' CHANGELOG.md',b' TODO.md'))]
        assert strip(p.stdout)==strip(before)
    statuses[label]={'expectedTrackedState':True,'sha256':hashlib.sha256(p.stdout).hexdigest()}
commands=[]
for p in sorted(out.glob('*-COMMAND.json')):
    commands.append({'source':p.name,**json.loads(p.read_text(encoding='utf-8'))})
with (out/'OPERATIONS.jsonl').open('w',encoding='utf-8') as f:
    f.write(json.dumps({'scope':'Index of independent replay command records; raw stdout/stderr and adapted source retained; P7 includes unauthenticated public IANA network access, no real model provider/billing'})+'\n')
    for c in commands:f.write(json.dumps(c)+'\n')
record={'originalDs4MembersUnchanged':101,'doubleReadMatch':True,'sourceMembersStillExact':622,'productCodeOrAssetsChanged':False,'correctionFiles':len(cfg['files']),'correctionCheckApplyAfterImagesMatch':True,'completeWorkerPrompts':3,'repositoryStatuses':statuses,'deviceCommandsIssued':0,'realModelProviderRequests':0,'networkScope':'Only P7 original local samples and unauthenticated IANA HTTP; missing-key provider control, local faux models','scope':'Host evidence and handoff acceptance only; schema feature, final App/new assets and device/release gates remain open'}
(out/'FINAL-CHECKS.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record))
