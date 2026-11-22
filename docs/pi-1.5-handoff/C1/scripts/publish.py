from run import *
from datetime import datetime,timezone
p=OUT/'REPORT.md';s=p.read_text(encoding='utf-8');s+='\n**FACT — 末帧复核**：162次轨迹逐条核验agent_end=1、agent_settled=1、各阶段应有的tool_execution_end数量、assistant message_end、成功路径的toolResult message_end，以及get_state.isStreaming=false；见TERMINAL-VERIFICATION.json。客户端pending与App内部pending边界仍按C3接口说明。\n';p.write_text(s,encoding='utf-8')
save('CLEANUP.json',{'status':'pending','target':str(ROOT),'scope':'Only this exact task-created system temporary root and its children','archiveBeforeRemovalRequired':True})
for p in ROOT.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs','.ts']:shutil.copyfile(p,OUT/'scripts'/p.name)
dest=SHARED/'docs/pi-1.5-handoff/C1';assert not dest.exists(),'C1 already exists: compare, do not overwrite'
# All raw/model calls have finished before copying.
rows=[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(OUT.rglob('*')) if p.is_file()]
assert all(Path(r['path']).name.lower()!='auth.json' for r in rows)
shutil.copytree(OUT,dest)
for row in rows:assert digest(dest/row['path'])==row['sha256'],row['path']
receipt={'version':'C1-v1','timeUtc':datetime.now(timezone.utc).isoformat(),'copiedFiles':len(rows),'copiedBytes':sum(x['bytes'] for x in rows),'allSourceAndDestinationHashesEqual':True,'scope':'ARCHIVE-SCOPE.json','rootHead':(OUT/'logs/final-root-head.stdout').read_text().strip(),'pipocketHead':(OUT/'logs/final-pipocket-head.stdout').read_text().strip()}
(dest/'DELIVERY-RECEIPT.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=[{'path':p.relative_to(dest).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(dest.rglob('*')) if p.is_file() and p.name!='SHA256.json']
(dest/'SHA256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
assert all(digest(dest/r['path'])==r['sha256'] for r in manifest)
print(json.dumps({'dest':str(dest),'files':len(manifest),'bytes':sum(r['bytes'] for r in manifest),'sha256Manifest':digest(dest/'SHA256.json'),'patchSha256':digest(dest/'patches/C1-v1-stable-partial-tool-results.patch')},ensure_ascii=False))
