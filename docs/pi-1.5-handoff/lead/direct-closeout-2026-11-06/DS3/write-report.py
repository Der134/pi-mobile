from pathlib import Path
import hashlib,json
out=Path(__file__).resolve().parent
proof=json.loads((out/'FINAL-FROZEN-37.json').read_text())
cli=json.loads((out/'CLI.json').read_text())
target=json.loads((out/'PROBE-STATE-TESTS.json').read_text())
assert proof['tests']==proof['passed']==37 and proof['realSubprocessCalls']==0
assert cli['pass'] and all(r['expected']==r['observed'] for r in cli['results']['exitCodeMatrix']['matrix'].values())
assert target['tests']==target['passed']==18
patch=json.loads((out/'PATCH-VERIFICATION.json').read_text())
report='''# DS3-R2 独立复审与直接修复

**FACT｜结果**：DS3-R2的运行状态/暂停恢复局部改进保留，但其首轮仍会在不知道真实当前模型的情况下发出请求；本轮已直接补齐发送前实际App身份探针消费。脚本修复已归档，无需再向DeepSeek返工。手机/平板与large归因没有由本子任务关闭。

## 已复现的剩余缺陷

**FACT**：104成员及原manifest两次逐项匹配，原交付保持只读；manifest SHA256为`8673964c46e348d71be9a79ffa4bd8bfbe7b60821ed1b8a5be5c2297d9d19fdd`（INPUTS.json）。

**FACT**：实际封存R2 Device在明确fake transport下，compact UI chip仍显示正确provider、实际synthetic model另一个名称时，先发1次请求/1次model tap，随后才报SessionBindingError；同一流程还枚举全部历史session三次。证据FIRST-SEND-RED.json。它证明脚本合同错误，非真实计费或设备证据。

**FACT**：pi活动分支可只改内存leaf而不追加磁盘；磁盘最后entry不证明当前活动分支。root固定实际1.5.0 RPC提供get_tree.leafId，已据此新增只读接口；本脚本显式消费该leaf，不再用磁盘最后entry证明发送前身份。后续本轮消息仍需满足已确认leaf的子节点及精确user/tool链。（root生产实现及本目录ACTUAL-RUNTIME-CONSUMER.json）

## 直接修正

**FACT**：8个脚本/测试文件修改，DS3-direct-on-R2.patch基于封存R2 check/apply退出0、8后像逐字节相符；完整可执行后像及未变fixture在candidate/，便携归档candidate-script-source.zip。完整前后哈希在PATCH-VERIFICATION.json。

- **FACT**：真正模型消息前：核包/APK/前台与精确composer → 发送严格本地`/probe-state <nonce>` → 等固定私有文件的新nonce结果 → 核schema/类型、ok、实际faux模型、idle、当前sessionId/路径与活动leaf → 只读该单文件 → 恢复精确prompt并fresh布局门 → 真正模型发送。失败结果/旧nonce/错误模型/错误路径/错误分支均不产生模型请求。
- **FACT**：首轮要求专用新建空会话；含既往用户消息的会话拒绝。无全量历史枚举或备用cat扫描；无关decoy文件不会读取。当前会话未落盘时仅接受明确not-exists响应并记录baseline0。
- **FACT**：运行身份schema提升3，旧R2未完成state不能静默作为新合同续跑。resume先核run/当前APK/前台/本地PNG和保存文件prefix，再取得fresh App身份；错误模型或活动分支即阻断。局部本地probe动作与模型请求分别记账。
- **FACT**：新增草稿保护红绿：原本地probe会清除resume现场的意外草稿；现先核composer等于预期（resume必须空），不符保持原文、0localProbe、0modelSend。（RESUME-DRAFT-RED.json、PROBE-STATE-TESTS.json）
- **FACT**：root提供的实际SessionManager投影原字节已由实际Python consumer解析成功；root的runtime过程边界明确fake，JSON的历史completedAt不冒称当前设备fresh。消费者用随机新nonce建立时效关联。（ACTUAL-RUNTIME-CONSUMER.json）

## 执行验证及判据变更

**FACT**：最终冻结源的37项回归37/37、realSubprocessCalls=0、exit0；新探针及草稿/分支定向18/18。真实跨进程CLI再次pass=true，五退出码PASS0/FAILED1/PAUSED3/BLOCKED4/USAGE2吻合；所有执行使用fake transport，无ADB或真实模型调用。证据FINAL-FROZEN-37.json、PROBE-STATE-TESTS.json、CLI.json及对应COMMANDS/stdout/stderr。

**FACT**：真实归档整数时间戳红绿、精确focus真实样本、静态安全和归档9断言分别exit0；原时间戳expected保留，仅其假边界改用明确当前身份、不再枚举全盘。（TIMESTAMP.json、FOCUS.json、STATIC.json、ARCHIVED.json）

**FACT**：没有把旧37原判据全绿伪称为事实：接口初接后、旧测试未改时为31/37，日志ORIGINAL-37-AFTER-PROBE.json保留；明确接口合同调整后曾36/37，INTERFACE-37.json也保留。经root确认，以下测试变化均在补丁中可审：

1. 本地probe必然产生本地tap；原“send tap”拆为modelSend/localProbe/原始总tap。正常流程仍只有1个模型请求；所有原始操作留在transport与世界状态，不删调用记录。
2. hidden-model负例原来期待发送后报错，改为发送前BLOCK且0modelSend，判据更严格。
3. `cat-fallback`全盘快照被删除，改验不依赖sha256sum、只读明确当前文件且0枚举。
4. 无关另一session并发写不再因全盘扫描失败；改验其不被读取/不被绑定。当前session/内存活动分支错配另有发送前阻断反例。
5. resume在本地probe后发现用户数/分支变化时，保留localProbe真实输入记录，要求0新增modelSend；坏APK/错包/错误run/错误PNG等仍在任何App输入之前拒绝。未把本地操作静默记成零输入。

**FACT**：原DS3-R2在PowerShell5.1签名策略拒绝后换pwsh7执行，不能据此把签名策略问题记为已解决。本轮跨进程检查只执行Python入口与AST解析，wrapperRun明确NOT_EXECUTED，无策略更改或换壳重试。

## 交接给root的边界

**FACT**：本子任务未改共享pipocket、未改原封存交付、未改App产品文件/测试、未操作任何设备或构建APK。root单独实现的App只读探针仍须与最终候选共同冻结；本脚本只能搭配提供该接口的同一debug APK。

**UNKNOWN**：真实手机/平板的命令分派、App页面/模型卡、暂停恢复、大小与内存行为、large185.17s归因和四行设备项仍缺最终APK设备实证，均交root后续执行，不计本机通过。每个新的case先新建专用空session；同case resume沿同一session。

**UNKNOWN**：上游R2清理949项只有通用前缀+创建时间汇总，逐目录原记录已被删除，无法独立证明全部归本worker/未碰其他worker；不据此推断发生了他人数据删除。本轮全部测试TEMP限定WORK.json唯一根内，不按通用前缀扫删。

**FACT｜复盘**：现有实际入口、发送前身份、证据分级、归档后清理和不绕审批规则已覆盖本轮问题，无需新增永久AGENTS规则。教训：发送后关联不能替代发送前的模型/会话确认；运行中的leaf不能从磁盘最后entry猜；新只读probe应保留不符合预期的草稿。
'''
(out/'REPORT.md').write_text(report,encoding='utf8')
(out/'CHANGED_FILES.json').write_text(json.dumps({'productFilesChangedByThisSubtask':[],'sharedPipocketChanges':[],'originalDeliveryChanges':[],'scriptsAndTests':patch['changedFiles'],'completeAfterImages':'candidate/','patch':'DS3-direct-on-R2.patch'},indent=2),encoding='utf8')
(out/'OPEN-ITEMS.json').write_text(json.dumps({'items':[{'id':'OPEN-1','status':'LOCAL_IMPLEMENTED_AND_CONSUMER_VERIFIED','missing':'Same final debug APK/actual device command routing and readback evidence; root owns production and device closure'},{'id':'OPEN-DEVICE','status':'UNKNOWN','missing':'Physical phone/tablet A/B, real screenshot approval, lifecycle/large/resource evidence bound to final APK'},{'id':'OPEN-HISTORICAL-CLEANUP','status':'UNKNOWN','missing':'Original per-directory ownership record removed by DS3-R2; no inference of actual harm'}]},indent=2),encoding='utf8')
print(json.dumps({'reportWritten':True,'scripts':len(patch['changedFiles']),'regressions':'37/37','targeted':'18/18','cli':True}))
