from init import *
import difflib
target=handoff/'C1-R4/followup-20261105-a1dca478';(target/'inputs-end').mkdir(exist_ok=True)
before=(out/'inputs/TODO.md').read_bytes();after=(shared/'TODO.md').read_bytes();(target/'inputs-end/TODO.md').write_bytes(after)
(target/'TODO-DRIFT.diff').write_text(''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='start/TODO.md',tofile='end/TODO.md')),encoding='utf8')
records=[]
for name in ['REVIEW.md','C3-CONTINUE.md','actual.stdout','device-trace-replay-summary.json','source-excerpts.json']:
 p=handoff/'lead/C3-R3-review'/name;records.append({'path':p.relative_to(shared).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})
(target/'LATEST-C3-INPUTS.json').write_text(json.dumps(records,indent=2),encoding='utf8')
note='''
**FACT（较新交接）**：收尾TODO的C3条目更新为C3-R4，字节差异见TODO-DRIFT.diff，未认定写入者。较新lead/C3-R3-review/REVIEW.md及actual.stdout已记录真实设备帧反例：abort最后assistant message_end后三卡变零；六案手动mark不能证明页面实际接线。输入完整hash见LATEST-C3-INPUTS.json。

**INFERENCE（沿用leader分工）**：取消意图未进入已有markRunningToolsAborted是当前主要修复方向，修复和实际页面/RPC失败/迟到代际验证归C3-R4；本次未竞争修改其页面、SessionManager或EngineService。该方向仍可能被其他恢复/页面反例推翻。**UNKNOWN**：修后最终主包的三卡图文及停止/恢复链仍须实际验证。C1纯归并器六案不得用于关闭这项接线缺陷。
'''
for file in ['REPORT.md','C3-INTERFACE.md']:
 with (target/file).open('a',encoding='utf8') as f:f.write(note)
shutil.copyfile(root/'update-handoff.py',target/'scripts/update-handoff.py')
print('current C3 cancellation finding explicitly preserved; owner C3-R4')
