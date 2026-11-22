from run import *
import datetime,gzip
assert (OUT/'FINAL-FREEZE-VERIFIED-v2.json').exists()
assert json.loads((OUT/'PRIVACY-CHECK.json').read_text())['tokenShapeCandidates']==[]
assert json.loads((OUT/'PRIVACY-CHECK.json').read_text())['bearerCandidates']==[]
assert json.loads((OUT/'PRIVACY-CHECK.json').read_text())['credentialFieldCandidates']==[]
# Verify immutable product/test bytes and compressed real frames before delivery.
for row in json.loads((OUT/'CHANGED-FILES.json').read_text()):assert digest(OUT/'files'/row['path'])==row['afterSha256']==digest(ROOT/'baseline'/row['path'])
for p in (OUT/'files/app/test/logic/fixtures/c1r2-multi').glob('*.gz'):
 assert all(json.loads(line) for line in gzip.decompress(p.read_bytes()).decode().splitlines() if line)
for p in ROOT.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs','.ts']:shutil.copyfile(p,OUT/'scripts'/p.name)
(OUT/'history').mkdir(exist_ok=True)
shutil.copyfile(ROOT/'STATE.md',OUT/'history/STATE-before-continuation.md')
p=OUT/'REPORT.md';p.write_text(p.read_text(encoding='utf8')+'\n**FACT（维护）**：产品补丁固定C1v1后ChatReducer；上游/基线变化时先check与源码比较，再以归档真实帧做同帧红绿、304+新多工具、受影响检查及最终完整套件。补丁检查拒绝漂移，不提供force覆盖。完整7变更字节已在独立复建验证；不依赖原临时目录。\n',encoding='utf8')
save('CLEANUP.json',{'task':'C1-R2','newTaskRoot':str(ROOT),'status':'pending-after-archive-verification','oldC1AndC3DeniedDirectories':'untouched; no retry or alternate method','scope':'only exact newly created C1-R2 root; system temp child; archive verified before delete'})
dest=SHARED/'docs/pi-1.5-handoff/C1-R2';assert not dest.exists(),'Never overwrite an existing handoff'
shutil.copytree(OUT,dest)
entries=[]
for p in sorted(OUT.rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(OUT).as_posix();target=dest/rel;entry={'path':rel,'bytes':p.stat().st_size,'sha256':digest(p)};assert target.stat().st_size==entry['bytes'] and digest(target)==entry['sha256'];entries.append(entry)
(dest/'ARCHIVE-VERIFY.json').write_text(json.dumps({'timeUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceRoot':str(OUT),'destinationRoot':str(dest),'filesVerified':len(entries),'sourceAndArchiveBytesMatch':True,'entries':entries},ensure_ascii=False,indent=2),encoding='utf8')
manifest=[{'path':p.relative_to(dest).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(dest.rglob('*')) if p.is_file() and p.name!='SHA256.json']
(dest/'SHA256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
assert all((dest/e['path']).stat().st_size==e['bytes'] and digest(dest/e['path'])==e['sha256'] for e in manifest)
print(json.dumps({'destination':str(dest),'sourceFilesArchived':len(entries),'manifestFiles':len(manifest),'manifestSha256':digest(dest/'SHA256.json')}))
