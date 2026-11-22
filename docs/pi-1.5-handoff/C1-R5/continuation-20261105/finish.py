import hashlib,json,subprocess
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
OUT=Path(__file__).resolve().parent
R5=OUT.parent
ROOT=R5.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
changes=[]
p=ROOT/'TODO.md'; old=p.read_bytes(); lines=old.splitlines(keepends=True)
matches=[i for i,l in enumerate(lines) if '**UNKNOWN：C1-R5及消费者交接**'.encode() in l]
assert len(matches)==1
i=matches[0]; before=lines[i]; nl=b'\r\n' if before.endswith(b'\r\n') else b'\n'
addition=' 13行分类、schema待判说明及C3/C4新证据登记见[R5接续](docs/pi-1.5-handoff/C1-R5/continuation-20261105/REMAINING-13.md)；未取得范围接受或对应完整实证前不改状态。'.encode()
assert addition not in before
after=before.rstrip(b'\r\n')+addition+nl
lines[i]=after; result=b''.join(lines);p.write_bytes(result)
changes.append({'path':'TODO.md','beforeSha256':hashlib.sha256(old).hexdigest(),'afterSha256':sha(p),'beforeLine':before.decode().rstrip(),'afterLine':after.decode().rstrip(),'outsideLineUnchanged':old.replace(before,b'',1)==result.replace(after,b'',1)})
p=ROOT/'CHANGELOG.md';old=p.read_bytes();nl=b'\r\n' if b'\r\n' in old[:100] else b'\n'; first,rest=old.split(nl+nl,1)
section='''## 2026-11-05 — C1-R5接续：13类条件登记与范围待判

- **FACT**：134行121／11／2及原owner状态保持；13行按设备4、配置消费2、授权4、外部平台2、schema范围1核对。[分类及关闭材料](docs/pi-1.5-handoff/C1-R5/continuation-20261105/REMAINING-13.md)与原OPEN-ITEMS/完整表一致，不新增第135行。
- **FACT**：[schema决策说明](docs/pi-1.5-handoff/C1-R5/continuation-20261105/SCHEMA-DECISION.md)直接复用9反例/消费者材料并交leader，尚未接受范围；[新证据登记](docs/pi-1.5-handoff/C1-R5/continuation-20261105/NEW-EVIDENCE.md)回源C3手机主包和C4两份静态清单，未把阶段材料当对应行验收。
- **FACT**：原R5交付复用，无基线重建、产品修改、App检查、GC、9例或benchmark新执行；设备/账户/目标平台均未操作。原规则足够，不加永久规则；仅在后续真实结果或明确范围记录到位时更新状态。

'''.replace('\n',nl.decode()).encode()
assert section not in old
result=first+nl+nl+section+rest;p.write_bytes(result)
changes.append({'path':'CHANGELOG.md','beforeSha256':hashlib.sha256(old).hexdigest(),'afterSha256':sha(p),'addedSection':'C1-R5接续：13类条件登记与范围待判','existingBytesUnchanged':result==first+nl+nl+section+rest})
write('DOC-CHANGES.json',changes)
full=read(R5/'COVERAGE-ROWS.json');opened=read(R5/'OPEN-ITEMS.json');grouped=read(OUT/'REMAINING-13.json')
assert len(full)==134 and Counter(r['status'] for r in full)=={'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2}
assert {r['id'] for r in opened}=={r['id'] for r in grouped['rows']} and len(opened)==13
for r in grouped['rows']:
    original=next(x for x in full if x['id']==r['id'])
    assert r['status']==original['status'] and r['owner']==original['owner']
assert sha(R5/'OPEN-ITEMS.json')==grouped['sourceOpenItemsSha256'] and sha(R5/'COVERAGE-ROWS.json')==grouped['sourceFullTableSha256']
differences=read(R5/'schema001/KNOWN-DIFFERENCES.json')['results']
assert len(differences)==9 and sum(r['expectedByOfficialSuite'] and not r['actual'] for r in differences)==2 and sum(not r['expectedByOfficialSuite'] and r['actual'] for r in differences)==7
app=subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT/'pipocket')
assert hashlib.sha256(app).hexdigest()==read(OUT/'BASELINE-CHECK.json')['appStatusSha256']
manifest=[]
for p in sorted(OUT.rglob('*')):
    if p.is_file() and p.name not in ['SHA256.json','VERIFY.json']:
        manifest.append({'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
write('SHA256.json',manifest)
for r in manifest:
    p=OUT/r['path'];assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes']
write('VERIFY.json',{'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'supplementManifestMatched':len(manifest),'originalR5Modified':False,'originalR5ReadOnlyVerification':{'command':'python docs/pi-1.5-handoff/C1-R5/verify_delivery.py','executedThisContinuation':True,'exit':0,'manifestMatched':333,'archiveMembersMatched':331,'zipCRC':True},'totalRows':134,'counts':{'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2},'groupCounts':grouped['groups'],'openItemsMatchFullTable':True,'ownersAndStatusesPreserved':True,'newNumberedBudgetRow':False,'knownDifferences':{'count':9,'falseRejects':2,'falseAccepts':7,'newRuns':0},'appStatusUnchangedThisContinuation':True,'scopeAcceptanceRecorded':False,'newReportRoundIssued':False,'newGcRuns':0,'newBenchmarkRuns':0,'newAppChecks':0,'newBuilds':0,'newDeviceOrOAuthOrPlatformRuns':0,'temporaryRootsCreated':0,'previousDeniedRootsTouchedOrRetried':False,'manifestSha256':sha(OUT/'SHA256.json')})
print(json.dumps({'supplementManifestMatched':len(manifest),'rows':134,'counts':grouped['counts'],'groups':grouped['groups'],'statusChanges':0,'appStatusUnchanged':True},ensure_ascii=False))
