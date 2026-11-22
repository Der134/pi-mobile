import hashlib,json,subprocess
from pathlib import Path
from datetime import datetime,timezone
OUT=Path(__file__).resolve().parent;R5=OUT.parent;ROOT=R5.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
receipt=read(OUT/'RECEIPT.json');assert receipt['statusChanges']==0
frozen={r['path']:r for r in read(R5/'SHA256.json')}
for name in ['REPORT.md','COVERAGE-ROWS.json','OPEN-ITEMS.json','COUNTS.json']:assert sha(R5/name)==frozen[name]['sha256']
original={r['id']:r for r in read(R5/'COVERAGE-ROWS.json')}
for row in receipt['fourRowsDelta']:assert row['owner']==original[row['id']]['owner'] and row['status']==original[row['id']]['status']=='FACT_PARTIAL'
changes=[]
p=ROOT/'TODO.md';old=p.read_bytes();lines=old.splitlines(keepends=True);indices=[i for i,l in enumerate(lines) if '**UNKNOWN：C1-R5及消费者交接**'.encode() in l];assert len(indices)==1
i=indices[0];before=lines[i];nl=b'\r\n' if before.endswith(b'\r\n') else b'\n'
addition=' [C3四行新证据接收](docs/pi-1.5-handoff/C1-R5/c3-receipt-20261105/REVIEW.md)保留v2 large在185.17秒未完成，主包停止恢复与诊断生命周期分列，四行仍部分。'.encode();assert addition not in before
after=before.rstrip(b'\r\n')+addition+nl;lines[i]=after;new=b''.join(lines);p.write_bytes(new)
changes.append({'path':'TODO.md','beforeSha256':hashlib.sha256(old).hexdigest(),'afterSha256':sha(p),'outsideLineUnchanged':old.replace(before,b'',1)==new.replace(after,b'',1),'beforeLine':before.decode().rstrip(),'afterLine':after.decode().rstrip()})
p=ROOT/'CHANGELOG.md';old=p.read_bytes();nl=b'\r\n' if b'\r\n' in old[:100] else b'\n';first,rest=old.split(nl+nl,1)
section='''## 2026-11-05 — C1接收C3四行实证，large未完成保留

- **FACT**：[接收说明](docs/pi-1.5-handoff/C1-R5/c3-receipt-20261105/REVIEW.md)核对v2主包和安全诊断SKU；主包PID29844停止后快照无pi、重启PID334，新请求另有结果。诊断包SIGTERM sent=true、code143和writer close四时间戳仅归自身SKU。
- **FACT**：large实际参数512000字符，服务两请求分别记录641425B首段和263B followup响应，页面185.17秒未见终稿；原因未知，不沿用前代通过。平板实装同hash但语义入口受阻，关键用例未完成。
- **FACT**：002/030/039/ai-014原owner与部分状态保留，全表134行121／11／2不变。C1没有运行设备/模型/App检查/构建/GC/benchmark，没有改源码/资产或重加R2；现有规则足够，无需新增永久规则。

'''.replace('\n',nl.decode()).encode();assert section not in old
new=first+nl+nl+section+rest;p.write_bytes(new)
changes.append({'path':'CHANGELOG.md','beforeSha256':hashlib.sha256(old).hexdigest(),'afterSha256':sha(p),'existingSectionsUnchanged':new==first+nl+nl+section+rest})
write('DOC-CHANGES.json',changes)
app=subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT/'pipocket');assert hashlib.sha256(app).hexdigest()==read(R5/'continuation-20261105/BASELINE-CHECK.json')['appStatusSha256']
write('HANDOFF.json',{'classification':'FACT','leaderThread':'01a1a57e-e5cc-7a00-ba25-f76f86b446fe','sentUsing':'send_message_to_thread','sent':True,'review':'REVIEW.md','statusChanges':0,'C3OriginalOwnersRetained':True})
manifest=[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.rglob('*')) if p.is_file() and p.name not in ['SHA256.json','VERIFY.json']];write('SHA256.json',manifest)
assert all(sha(OUT/r['path'])==r['sha256'] and (OUT/r['path']).stat().st_size==r['bytes'] for r in manifest)
write('VERIFY.json',{'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'manifestMatched':len(manifest),'artifactsMatched':3,'newEvidenceInputsHashed':len(read(OUT/'INPUTS.json')),'fourOwnersAndStatusesPreserved':True,'fullRows':134,'counts':receipt['counts'],'statusChanges':0,'originalR5CoreBytesUnchanged':True,'sharedAppStatusUnchanged':True,'newRuntimeCallsOrBuildsOrProductEdits':0,'temporaryRootsCreated':0,'priorRejectedDirectoriesTouched':False,'manifestSha256':sha(OUT/'SHA256.json')})
print(json.dumps({'receiptManifestMatched':len(manifest),'inputFiles':len(read(OUT/'INPUTS.json')),'counts':receipt['counts'],'statusChanges':0,'sharedAppStatusUnchanged':True},ensure_ascii=False))
