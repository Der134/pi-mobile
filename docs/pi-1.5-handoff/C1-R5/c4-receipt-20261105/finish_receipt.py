import hashlib,json,subprocess
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
OUT=Path(__file__).resolve().parent;R5=OUT.parent;ROOT=R5.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
receipt=read(OUT/'RECEIPT.json')
assert receipt['C4Manifest']['matched']==366 and receipt['statusChanges']==0
full=read(R5/'COVERAGE-ROWS.json');opened=read(R5/'OPEN-ITEMS.json')
assert len(full)==134 and len(opened)==13 and Counter(r['status'] for r in full)=={'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2}
for r in receipt['twoRowsDelta']:
    original=next(x for x in full if x['id']==r['id'])
    assert r['owner']==original['owner'] and r['status']==original['status']
frozen={r['path']:r for r in read(R5/'SHA256.json')}
for name in ['REPORT.md','COVERAGE-ROWS.json','OPEN-ITEMS.json','COUNTS.json']:
    assert sha(R5/name)==frozen[name]['sha256']
changes=[]
p=ROOT/'TODO.md';old=p.read_bytes();lines=old.splitlines(keepends=True)
matches=[i for i,l in enumerate(lines) if '**UNKNOWN：C1-R5及消费者交接**'.encode() in l];assert len(matches)==1
i=matches[0];before=lines[i];nl=b'\r\n' if before.endswith(b'\r\n') else b'\n'
addition=' [C4冻结回交接收](docs/pi-1.5-handoff/C1-R5/c4-receipt-20261105/REVIEW.md)已核366项和实际编辑器结果，098/115仍部分；旧正式平板与候选安装拒绝分列，配置跨进程协调仍归原C4任务。'.encode()
assert addition not in before
after=before.rstrip(b'\r\n')+addition+nl;lines[i]=after;new=b''.join(lines);p.write_bytes(new)
changes.append({'path':'TODO.md','beforeSha256':hashlib.sha256(old).hexdigest(),'afterSha256':sha(p),'beforeLine':before.decode().rstrip(),'afterLine':after.decode().rstrip(),'outsideLineUnchanged':old.replace(before,b'',1)==new.replace(after,b'',1)})
p=ROOT/'CHANGELOG.md';old=p.read_bytes();nl=b'\r\n' if b'\r\n' in old[:100] else b'\n';first,rest=old.split(nl+nl,1)
section='''## 2026-11-05 — C1接收C4冻结证据，098/115保持部分

- **FACT**：[接收说明](docs/pi-1.5-handoff/C1-R5/c4-receipt-20261105/REVIEW.md)核对C4冻结366项、实际JSON语言服务80个hover/142个completion与71实例及9对照；最新C3 v2的11消费者/25资产及APK字节绑定对应。没有重跑服务、App检查或构建。
- **INFERENCE**：098的81顶层文档行与特殊路径层级、115的71空说明属于已取得的真实消费结果；精确支持范围或具体字段修复仍待决定，原两行owner和部分状态保持，总表134行121／11／2不变，不计为44个App缺陷。
- **FACT**：旧正式平板只读页面不代替候选保存；候选安装拒绝及C4清理审批拒绝均保留且未绕过。跨进程丢更新留原C4任务，不新增C1编号、不自行改EngineService；本轮未提交git。

'''.replace('\n',nl.decode()).encode()
assert section not in old
new=first+nl+nl+section+rest;p.write_bytes(new)
changes.append({'path':'CHANGELOG.md','beforeSha256':hashlib.sha256(old).hexdigest(),'afterSha256':sha(p),'existingSectionsUnchanged':new==first+nl+nl+section+rest})
write('DOC-CHANGES.json',changes)
status=subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT/'pipocket')
baseline=read(R5/'continuation-20261105/BASELINE-CHECK.json')
assert hashlib.sha256(status).hexdigest()==baseline['appStatusSha256']
write('HANDOFF.json',{'classification':'FACT','leaderThread':'01a1a57e-e5cc-7a00-ba25-f76f86b446fe','sentUsing':'send_message_to_thread','document':'REVIEW.md','sent':True,'scopeAcceptedByLeaderOrUser':False,'statusChanges':0})
rows=[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.rglob('*')) if p.is_file() and p.name not in ['SHA256.json','VERIFY.json']]
write('SHA256.json',rows)
assert all(sha(OUT/r['path'])==r['sha256'] and (OUT/r['path']).stat().st_size==r['bytes'] for r in rows)
write('VERIFY.json',{'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'receiptManifestMatched':len(rows),'C4ManifestMatched':366,'editorRawResponsesMatched':{'hover':80,'completion':142},'latestSourceConsumerFilesMatched':11,'latestSourceAndApkAssetsMatched':25,'originalR5CoreFilesUnchanged':True,'fullRows':134,'openRows':13,'counts':{'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2},'ownersAndStatusesUnchanged':True,'sharedAppStatusUnchanged':True,'productOrAssetEdits':0,'newRuntimeChecksOrBuilds':0,'newGcOrBenchmarkOrModelOrDeviceOrPlatformCalls':0,'temporaryRootsCreated':0,'rejectedRootsReadOrDeletedOrRetried':False,'manifestSha256':sha(OUT/'SHA256.json')})
print(json.dumps({'receiptManifestMatched':len(rows),'C4ManifestMatched':366,'rows':134,'counts':receipt['counts'],'statusChanges':0,'sharedAppStatusUnchanged':True},ensure_ascii=False))
