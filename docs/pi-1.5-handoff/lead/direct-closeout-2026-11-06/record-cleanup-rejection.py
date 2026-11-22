from pathlib import Path
import json

out=Path(__file__).resolve().parent
plan=json.loads((out/'CLEANUP-PLAN.json').read_text(encoding='utf-8'))
record={'classification':'FACT','status':'RETAINED_AUTOMATIC_REVIEW_REJECTION','attemptedAction':'Native PowerShell Remove-Item -LiteralPath -Recurse -Force against four explicitly recorded owned system TEMP children, preceded by absolute path/ownership and old-denial exclusion checks','toolResult':'exec_command CreateProcess rejected: blocked by policy','processCreated':False,'deletionExecuted':False,'alternateRetryOrDelegation':False,'targets':[{**e,'existsAfterRejectedCall':Path(e['path']).exists()} for e in plan['targets']],'oldDeniedRootsNotTouched':plan['oldDeniedRootsNotTouched'],'retainedForensicOrUnverifiedRoots':plan['retainedForensicOrUnverifiedRoots'],'durableDeliveries':'FINAL16 source/APK/patches/logs/fixture-source verified before cleanup; device and own ports/server already cleaned and read back'}
(out/'CLEANUP.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
p=out/'FINAL16/REPORT.md'
text=p.read_text(encoding='utf-8')
old='**UNKNOWN 未知**：临时展开目录文件消失的归因、旧拒删目录及本轮宿主清理结果，以最终CLEANUP记录为准；禁止归咎其他worker或绕过自动审批。共享App/原封存交付的收尾复核另见FINAL-CHECKS.json。'
new='**FACT 事实**：自动审批拒绝本轮4个已核所有权TEMP根的原生清理，原因仅为blocked by policy；CreateProcess未启动、删除未执行，四根复读仍在，未重试或换方式。此前5个被拒根及2个取证/归属未完成根也未触碰。全部源码与证据已耐久归档。依据：CLEANUP.json、CLEANUP-PLAN.json。\n\n**UNKNOWN 未知**：临时展开目录文件消失的归因仍缺进程/删除事件证据，不归咎其他worker或App。共享App/原封存交付收尾复核见FINAL-CHECKS.json。'
assert text.count(old)==1
p.write_text(text.replace(old,new),encoding='utf-8')
print(json.dumps({'retainedRoots':len(record['targets']),'allStillExist':all(e['existsAfterRejectedCall'] for e in record['targets']),'retry':False}))
