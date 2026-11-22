"""Create a new current package; retain the previously sealed package unchanged."""
from pathlib import Path
import hashlib
import json
import shutil

root=Path(__file__).parent
previous=root.parent/'ds-r3-receipts-2026-11-06'
old='D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106'
new='D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2'
manifest=json.loads((previous/'SHA256.json').read_text(encoding='utf8'))
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def write(p,s):p.write_text(s.rstrip()+'\n',encoding='utf8')
for rel,value in manifest['files'].items():
    if sha(previous/rel)!=value or sha(Path(old)/rel)!=value:raise ValueError('Previous sealed input changed: '+rel)
    if rel in ('README.md','REVIEW.md','INPUT-VERIFY.json','PROMPT-SOURCES.json','ENTRY-CHECKS.json'):continue
    target=root/rel
    target.parent.mkdir(parents=True,exist_ok=True)
    if rel.startswith('DS') and rel.endswith('.md'):
        write(target,(previous/rel).read_text(encoding='utf8').replace(old,new))
    else:shutil.copyfile(previous/rel,target)
write(root/'PREVIOUS-REVIEW.md',(previous/'REVIEW.md').read_text(encoding='utf8'))
write(root/'INPUT-VERIFY.json',json.dumps({'earlierReceipts':json.loads((previous/'INPUT-VERIFY.json').read_text(encoding='utf8')),
 'DS3-R2':json.loads((root/'DS3-INPUT-VERIFY.json').read_text(encoding='utf8'))},ensure_ascii=False,indent=2))
fixed=json.loads((root/'FIXED-INPUTS.json').read_text(encoding='utf8'))
fixed['DS3currentScripts']=json.loads((root/'DS3-INPUT-VERIFY.json').read_text(encoding='utf8'))
write(root/'FIXED-INPUTS.json',json.dumps(fixed,ensure_ascii=False,indent=2))
# Replace the DS3 task only, preserving the already consolidated common behavior.
ds3=(root/'DS3.md').read_text(encoding='utf8')
front=ds3.split('## 当前任务、步骤及每步验收',1)[0]
common='## 共用执行规范（本提示词已完整包含）'+ds3.split('## 共用执行规范（本提示词已完整包含）',1)[1]
write(root/'DS3.md',front+'## 当前任务、步骤及每步验收\n\n'+(root/'DS3-TASK.txt').read_text(encoding='utf8')+'\n\n'+common)
for worker in ('DS5','DS6'):
    p=root/(worker+'.md');t=p.read_text(encoding='utf8')
    notice='''**FACT 事实｜最新接收通知**：DS3-R2已收到并核397项，51后像可重建；但真实逐HTTP序号与验收同序号合同冲突、follow-up等待和恢复/响应测试门未闭合。本轮不接收其C/D/E为设备入口，按本包DS3.md返DS3-R3。DS5可继续与脚本无关的源集成，DS6阶段B等脚本与最终APK各自经leader接收。已有已测局部证据保留，不用SIMULATED绿例代设备。\n\n'''
    marker='## 当前任务、步骤及每步验收\n'
    if t.count(marker)!=1:raise ValueError('Task header ambiguous')
    write(p,t.replace(marker,marker+'\n'+notice,1))
write(root/'README.md',r'''
# 六会话当前最终派发入口（含 DS3-R2 复审）

**FACT 事实**：三份既有清单及新 DS3-R2 的397项均已逐项双读核验。审查、小修及验证范围见 [REVIEW.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/REVIEW.md)；前轮完整结论保留为 PREVIOUS-REVIEW.md。本目录替代前一派发入口；旧封存不改、不删。

| 会话 | 当前动作 | 完整提示词 |
|---|---|---|
| DS1 | R4：修 Job 启动/握手/终态硬门 | [DS1.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS1.md) |
| DS2 | R4：修源码、受管目录/安装、NOTICE、双通道及真实构建/13工具 | [DS2.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS2.md) |
| DS3 | R3：真实两请求关联/等待、恢复与响应验收门 | [DS3.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS3.md) |
| DS4 | 已测 SDK/运行字节条件接收，本轮无需返工 | [DS4.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS4.md) |
| DS5 | 并行准备已接收部分，必要实现通过后冻结/恢复配对 | [DS5.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS5.md) |
| DS6 | 平板阶段A可先做；阶段B等最终包和合格脚本 | [DS6.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS6.md) |

**INFERENCE 推断｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，最高可用档；入口不显示则UNKNOWN。DS6须能实际目视原图，否则停相应门交leader。

每个会话只收自己的完整提示词。DS1/DS2/DS5/DS6正文保留现有任务，不因换派发目录再开重复会话或重做已完成实验；每次命令改用本目录Run-DS*.cmd，先跑Verify-Environment.py。DS3按R3新增判据修正；DS4仅收通知。

本包是提示词、入口、审查与小修候选，依赖只读F盘固定源码/SDK/历史证据，不是离线源码或APK全集。目录耐久只读；所有带输出的探针/构建复制自己D任务根再跑。各新shell/子进程按AGENTS §5.8验证D盘环境，不改全局环境或共享App。

**FACT 事实｜小修边界**：DS1只修尾部门；DS2两Dart候选只有check/apply/解析证据、尚须完整目录生命周期与资源实现；DS4直接输入预检及断言候选已做局部检查；DS3旧root删除入口已另存修正并按独立证据限定范围。全部没有合入共享App或代表设备通过。

**UNKNOWN 未知**：最终App全门、平板同包功能、手机、正式覆盖/恢复及外部授权仍待对应证据。文档功能仍为二期。完整SHA256在清单和F盘DELIVERY.json；清单排除自身，发布记录不自包含。
''')
write(root/'PROMPT-SOURCES.json',json.dumps([{'path':str(previous/'SHA256.json'),'sha256':sha(previous/'SHA256.json')},
 {'path':str(root/'DS3-TASK.txt'),'sha256':sha(root/'DS3-TASK.txt')},
 {'path':str(root/'DS3-INPUT-VERIFY.json'),'sha256':sha(root/'DS3-INPUT-VERIFY.json')}],indent=2))
print(json.dumps({'target':new,'previousManifestSha256':sha(previous/'SHA256.json'),'scope':'Prepared, not sealed'},ensure_ascii=False))
