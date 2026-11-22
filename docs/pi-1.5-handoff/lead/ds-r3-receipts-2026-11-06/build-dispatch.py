"""Assemble a current, non-nested review and worker instruction set."""
from pathlib import Path
import hashlib
import json
import shutil

root = Path(__file__).parent
project = Path('F:/workspace/pi-mobile')
lead = project/'docs/pi-1.5-handoff/lead'
workers = project/'docs/pi-1.5-handoff/deepseek-workers'
dest = Path('D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106')
def sha(p):
    with Path(p).open('rb') as s:
        return hashlib.file_digest(s, 'sha256').hexdigest()
def write(name, text):
    (root/name).write_text(text.strip()+'\n', encoding='utf-8')

write('REVIEW.md', r'''
# DS1-R3、DS2-R3、DS4-R2 复核与当前派发决定

**FACT 事实｜身份**：INPUT-VERIFY.json 记录三份清单逐项双读：DS1 275/275、DS2 11/11、DS4 124/124；额外文件均属于各自明确排除的元文件。封存完整只证明这些文件未漂移，不证明实现可用。原交付未改。

## 当前接收决定

| Worker | 决定 | 后续 |
|---|---|---|
| DS1 | **INFERENCE 推断**：接受安装类调度“无可证 Job 即拒绝”的规则；R3 入口实现不接收 | DS1-R4 修启动握手、Job 状态硬门及异常收尾；局部候选已附 |
| DS2 | **INFERENCE 推断**：接收来源核验、历史根因和已归档局部证据；R3 产品候选不能接入 | DS2-R4 先修源码/目录/打包/NOTICE，再真实构建和验证；不能只补采集 |
| DS4 | **INFERENCE 推断**：接收同字节运行增量与本轮已测 SDK customTools/override/registry 范围，供 DS5 条件接入 | leader 修构建直接输入预检小错；本轮无需再开 DS4 返工 |
| DS3 | **UNKNOWN 未知**：本轮未收到新的合格设备脚本接收材料 | 延续此前任务；DS5/DS6 核最新 leader 接收状态，不把旧 C/D/E 当合格 |
| DS5 / DS6 | **FACT 事实**：本轮没有新的最终包或设备验收证据 | DS5 可先做已接收部分的集成准备；最终冻结等必要实现，DS6 阶段 B 等冻结接收 |

## DS1：出口修正仅是局部候选

**FACT 事实**：R3 已修首次纳入时父进程代际判断，已有真实短命中间父 Job 清理与正常退出遗留清理证据。仍存在三个可复现门缺口：① Terminate 失败/仍有活动进程可返回 124，正常残留或 Job 查询未知可返回 0；② 未 ready/未纳管仍写 go，launcher 等待耗尽后直接运行；③ kill-on-close 配置失败未在启动前拒绝。原文、原脚本与检查见 DS1-REVIEW.md、HANDSHAKE-CHECK.json 和 JOB-GATES-CHECK.json。

**FACT 事实**：leader 另存 DS1-job-result-gates.patch 与后像。原尾部与修后尾部的六组受控状态检查、PowerShell 解析均已执行；原错误放行已转为拒绝。该检查不调用真实 Job API/CIM/kill，不证明全入口或握手已修。完整过程见 DS1-CORRECTION.json、JOB-GATES-CHECK.json。

**UNKNOWN 未知**：启动前硬门、唯一信号、真实失败收尾、入口被强杀时 kill-on-close 的最终字节证据仍缺；由 DS1-R4 补证。自然 PID 复用与真实 CIM 故障不要求破坏环境来制造。

## DS2：本次不能作为可运行产品候选

**FACT 事实**：0001 新增两块同作用域的 tools 声明，其中一块使用转义字面路径；正常块建 support/tools，既有环境却导出 support/pipocket-lens-assets/tools。0002 新增了未完成的 static const 声明，真实 Dart 解析失败。leader 候选仅删除错误新块/残缺声明、对齐既有 dest/tools、拒绝占用普通文件，未接受或重做堆策略。两份修正版对 FINAL16 的 check/apply 与后像核对通过，解析通过；完整 analyze/build/runtime 未执行。依据 DART-CORRECTIONS.json。

**FACT 事实**：固定 FINAL16 的 LensAssets._matches 第106–128行检查展开树，第122行拒绝任意 Link、第125行拒绝清单外普通文件。**INFERENCE 推断**：小修候选把链接放入 dest/tools 后，下一次 ensure 会将资产判为不匹配并重新安装；这不是已接收的最终目录方案，缺真实连续两次 ensure 与安装次数/marker/字节证据。DS2须在保持完整性/归属安全门下修完整生命周期，不能简单允许任意链接绕过校验。

**FACT 事实**：R3 APK 的 kernel_blob.bin 与 FINAL16 相同，57,974,560 字节，SHA256=16da18f8d4497bb8fd3ddc8fc3f48a077bc27e6e985b40c3f6693266ae758ab7。它未包含新增 Dart 实现，不能验证工具链接或堆策略。APK 位于 DS2 临时目录，未列入耐久 R3 清单；本轮仅只读核验，未接管运行。依据 DS2-ARTIFACT-AUDIT.json。

**FACT 事实**：APK 内 tgz 顶层为 notices/npm/tools；原有效包顶层统一为 package。真实 EngineAssetTransaction 解包器要求统一顶层并剥首段。**INFERENCE 推断**：R3 包会在实际安装时因顶层冲突失败；本轮未运行有写入的解包测试，不把源码推导写成设备实测。依据固定 FINAL16 app/lib/engine_asset_transaction.dart 的 _extract 和 DS2-ARTIFACT-AUDIT.json。

**FACT 事实**：耐久 notice tgz 仅比原树新增 cue 一份，checks/patches-r3.json 仍有 12 条 NOTICE_TEXT_MISSING；APK 含另一份普通 tgz。两份完整哈希和逐顶层计数见 DS2-ARTIFACT-AUDIT.json。收到的“含 13 份 NOTICE”与实际内容不符，不能接收此表述。

**FACT 事实**：JS 新分支在原信任判断之前探测环境目录，未校验绝对路径/受管归属；当前 App 会覆盖为固定目录，因此没有当前 App 被项目利用的证据。堆策略只注入 RPC，新增任意整数环境开关无边界；继承的 NODE_OPTIONS 被替换，但之后展开的 engine_args.json 显式配置仍优先。依据原 0003 补丁与 checks/engine-heap-patch.json；缺两条通道和资源实测，不能接受默认稳定结论。

**FACT 事实**：DS2 最新回复继续明确引擎未启动、无工具层结果；R3 耐久清单内也没有 REPORT.md。**UNKNOWN 未知**：实际运行原始日志、结束/清理记录、最终源码构建与工具层绿例由 DS2-R4 耐久交付，不能用“只差一次采集”替代以上修复。

## DS4：接收范围与小错更正

**FACT 事实**：R2 两补丁和 82 成员 bundle 与 R1 run2 一致。customTools 实际调用 createAgentSession，14 次调用为 7 次执行/7 次拒绝；override 使用真实 AgentSession 与同树 Agent，4 次调用为 2 次执行/2 次拒绝。共享参数/文档身份、同对象更新、替换、provider 声明剥离有原始日志支撑。来源为原 R2 checks/SDK-CUSTOMTOOLS.json、SDK-AGENTTOOL-OVERRIDE.json、MODULE-REGISTRY-DISCRIMINATION.json。

**FACT 事实**：原 run-safe-build.py 只预检 12 个直接输入，漏了官方脚本显式构建的 8 个 OAuth 文件。leader 修正版枚举 20 个直接输入；逐个缺失的 8 组检查均在启动构建前拒绝，完整输入对照才调用构建。该检查用受控文件视图及构建调用记录，不运行官方 rmSync 或真实重建；不承诺传递依赖全闭包或失败事务恢复。依据 DS4-PREFLIGHT-CHECK.json、DS4-preflight-inputs.patch。

**FACT 事实**：customTools 的 validToolCallsExecuted 中 .every(()=>true) 恒真，不计作独立有效断言；逐工具次数和原始执行记录仍支撑上述 7/7 结论。RED JSON 的 scope 写 unresolved，而实际红例为 expected >= 10。43 schema 在 R2 新增的是路径集合检查；字节依据继承已接收 R1 加 82/82 相等。此处只追加勘误，不改原封存；见 DS4-ERRATA.json。

**FACT 事实**：leader 另存 DS4-sdk-assertion.patch，按14次调用的独立预期、toolCallId/toolName/isError检查终态，替换恒真断言。新表达式接受已归档真实事件投影，拒绝5种明确标注的篡改对照，候选语法检查通过。这里只验证断言表达式，不是重新执行整个SDK探针；旧完整探针的已清理工作路径和封存输出不可直接复跑，DS5需复制到自己D树适配。依据 DS4-SDK-ASSERTION-CHECK.json。

**UNKNOWN 未知**：完整 coding-agent 类型检查仍有 91 项错误，可分发 SDK 声明未产出；原 case 1/2 metaschema/registry 机制、动态 MCP 文档输入、App 全门及设备仍缺对应证据。既有九例编号/expected 与 134 行 owner/status 不改，SDK 局部接收不等于全部规范或外部条件关闭。

## 边界与下一步

**FACT 事实**：本轮小修仅在独立候选/自有 D 临时目录验证，未应用到共享 App、未操作 ADB/设备、未调用真实模型。自有 D 临时目录已核归属删除并复读不存在，见 CLEANUP.json；旧拒删目录和 DS2 运行目录未清理。

先并行派 DS1-R4、DS2-R4；DS5 同时准备 DS4 已接收字节和构建输入。必要实现经 leader 接收后 DS5 冻结一次新的最终身份，再交 DS6 平板阶段 B。DS6 可先做阶段 A 采集准备；手机继续缺证据。文档部分仍为二期，本轮不扩展范围。

**INFERENCE 推断｜复盘**：本轮重复出现“补丁文件完整但实际运行字节不同”“预检枚举不全”“状态记录未进入最终出口”。现有 AGENTS §0/5.2/5.3/5.8 已覆盖，不新增重复规则；worker 应把真实源码构建和终态硬门落实到本轮验收。
''')

write('DS4-ERRATA.json', json.dumps({
    'sealedDeliveryUnmodified': True,
    'scope':'Scoped SDK evidence accepted; no complete typecheck, App or device acceptance',
    'corrections':[
      {'path':'tests/sdk_customtools_probe.mjs:136-140','issue':'every(()=>true) is vacuous','treatment':'Do not count as independent evidence; actual per-tool execution counts and raw calls support 7 execute / 7 reject','candidate':'DS4-sdk-assertion.patch','check':'DS4-SDK-ASSERTION-CHECK.json','checkScope':'Exact expression on recorded event projections plus five labeled corruptions, not full SDK rerun'},
      {'path':'checks/SDK-CUSTOMTOOLS-RED.json:4','issue':'scope says unresolved','actualObservedError':'expected >= 10'},
      {'path':'checks schema input checks','issue':'R2 path-set checks are not a fresh 43-file byte check','treatment':'Use accepted R1 byte evidence plus unchanged 82-member bundle identity'},
      {'path':'build/run-safe-build.py','issue':'8 direct OAuth build inputs omitted','candidate':'run-safe-build-corrected.py','checks':'DS4-PREFLIGHT-CHECK.json','limitation':'20 enumerated direct inputs only; no transitive closure or transactional build guarantee'}]
}, ensure_ascii=False, indent=2))

# Preserve the evidence and small candidate from the dedicated DS1 review.
ds1 = lead/'ds1-r3-review-2026-11-06'
copy_map = {
 'REVIEW.md':'DS1-REVIEW.md', 'CORRECTION.json':'DS1-CORRECTION.json',
 'DS1-job-result-gates.patch':'DS1-job-result-gates.patch',
 'Run-IsolatedHostCase-job-gate-fix.ps1':'Run-IsolatedHostCase-job-gate-fix.ps1',
 'check-job-gates.ps1':'check-job-gates.ps1','JOB-GATES-CHECK.json':'JOB-GATES-CHECK.json',
 'check-handshake.ps1':'check-handshake.ps1','HANDSHAKE-CHECK.json':'HANDSHAKE-CHECK.json',
}
for a,b in copy_map.items():
    shutil.copyfile(ds1/a,root/b)
write('DS1-REVIEW.md', '**FACT 事实｜来源说明**：以下是先完成的 DS1 专门审查原文副本；其中“其他 worker 不重发”等阶段说明只指该次子审查。当前总体派发、各 worker 接收状态和清理范围以本包 REVIEW.md 为准。\n\n'+(root/'DS1-REVIEW.md').read_text(encoding='utf-8'))

# Exactly one common block per prompt, with no stack of historical tasks.
prior_common_path = lead/'ds12-r2-review-2026-11-06/DS2.md'
prior_text = prior_common_path.read_text(encoding='utf-8-sig')
common = '## 共用执行规范（本提示词已完整包含）'+prior_text.split('## 共用执行规范（本提示词已完整包含）',1)[1]
common = common.replace('除DS6，禁止任何手机/平板命令', '除DS6，禁止任何实体手机/平板命令')
common = common.replace('先核解析后的绝对路径严格在 D:/PiAndroidTemp/workspaces', '先核解析后的绝对路径严格在 D:/PiAndroidTemp/workspaces')
header = r'''
**INFERENCE 推断｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启；入口有档位时选最高可用，未显示就记 UNKNOWN，不虚构 high。DS6 必须具备真实图像查看能力。

本文件是本 worker 当前唯一完整任务正文；替代旧提示词中的任务顺序与接收状态。原证据只读，成功标准/原断言不因重写提示词降低。先读本包 REVIEW.md 与 INPUT-VERIFY.json，再读自己直接前置。

本派发包也作为耐久只读输入；带输出的检查脚本/官方构建必须先复制到自己的 D 盘任务根再执行，不能覆盖本包或原封存的 JSON。Verify-Environment.py 可由入口直接执行，它只创建并删除自己的环境探针文件。

每次新命令/新 shell 都使用 `@DEST@/Run-@WORKER@.cmd <程序及参数>`。先执行 `Run-@WORKER@.cmd python -X utf8 -B @DEST@/Verify-Environment.py`。入口调用 AGENTS §5.8 的官方 Use-ProjectTemp.cmd；TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，自己的唯一任务根建在 D:/PiAndroidTemp/workspaces/@WORKER@-<nonce>。旧脚本先复制到本轮 D 树，核旧路径及 env 赋值，复杂命令用脚本参数列表执行。F 盘固定输入/SDK/证据只读保留，最终新交付回 F 盘 handoff，不覆盖封存。

## 当前任务、步骤及每步验收
'''
tasks={
 'DS1':r'''
输出 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4/`，若已存在使用唯一后缀。直接前置 DS1-after-lead16-R3；本包 DS1-REVIEW.md、DS1-CORRECTION.json 是当前审查。

1. 复现 JOB-GATES-CHECK.json/HANDSHAKE-CHECK.json 对应旧门；在 R3 入口副本 check→apply DS1-job-result-gates.patch 并核后像。该候选只修出口，不能当完整入口接收。验收：同判据旧红新绿，注明检查是尾部状态还是实际进程。
2. 在启动任何业务前硬核 Create/SetInformationJobObject、必要 limits、kill-on-close 配置与 Assign 结果。政策已接受：安装类调度没有可证 Job 就启动前拒绝，不用树杀模式承载安装测试。验收：每类失败记录原返回/错误码，业务日志零写入，而非末尾报错时业务已先跑。
3. 改成每次唯一 nonce 的 ready/go 和启动目录。未 ready/未成功纳管/等待耗尽均拒绝；删除 R3 现有的超时 goto run 兜底，不依赖秒级 Phase。验收：同 Phase/ResultDir 连续或并发、预放旧 go、ready 迟到/缺失均不能触发错误业务。
4. 对纳管前写文件/查询/ready/Assign 失败、运行中观察失败、正常遗留、硬超时及入口异常，保留自身 Job/句柄控制并有界收尾。验收：无归属不明 kill，不按所有 dart 差集，不遗留仍写入的自身叶子；只释放自己句柄/内存。
5. 所有成功 0 和“已处理超时”124 之前，硬核终止结果与最终 ActiveProcesses=0；查询 null/失败不等于零。使用现有 CleanupGraceSec 有界重复查询，不能固定等 500ms 后猜。验收：Terminate 失败/仍活、最终查询失败、正常遗留清理失败分别拒绝，根 exit 非零/缺值继续拒绝。
6. 在最终字节执行受控故障门：创建/配置失败、ready 超时、Assign 失败、Job 查询失败、终止失败/仍活、正常遗留清理失败；回归原八场景及真实非零根、短命中间父。注入要标明，断言具体原因/日志/进程状态，任意异常不计绿。验收：原名称/expected/120秒门不变。
7. 只用自己创建的无用户数据样本验证入口被强杀时 kill-on-close，记录真实 Job/叶子身份、前后文件及 +8 秒采样；自然 PID 复用和真实 CIM 故障无需破坏环境制造。验收：注入/构造/实进程分层，未知保留而不扩大保证。
8. 最终入口跑真实安装单例，再新进程跑受害者。整9文件/单例/安装性能分列，不改 staged flush，不用 240 秒称产品性能修复。验收：原断言、真实Future完成和收尾、完整退出码及 DS5 可用调用范围耐久交付。
9. 交工具窄补丁、最终后像、验收矩阵、原始 JSON/进程/信号日志和清单。没有产品修改就明示；不改共享 App、不设备、不自批。leader 接收前 DS5 不能把新入口当标准门。
''',
 'DS2':r'''
输出 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R4/`，已有则唯一后缀。你已获隔离产品修复授权，无需再只交建议。当前 R3 不能接入，不能按“只补一次采集”执行。

1. 读本包 REVIEW.md、DS2-ARTIFACT-AUDIT.json、DART-CORRECTIONS.json，以及 R2/R3 封存原件。先把上轮运行/结束/清理原始日志耐久归档；只处理可证自己拥有的专用模拟器/包/转发，不接管其他人设备，不重试旧被拒清理。验收：当前 R3 无引擎/无工具结果如实保留，元数据错误追加勘误不改旧 raw。
2. 从 FINAL16 干净副本开始。leader 的 DS2-0001/0002 是相对 FINAL16 的替代候选，不叠加原 R3 0001/0002；先 check/apply，再核后像。它们仅修重复新增块、残缺声明和 dest/tools 对齐/普通文件占用拒绝，尚未接受堆实现。验收：先跑真实 dart analyze 零问题，不能用 node --check 或 Dart format 代替编译分析。
3. 沿既有 LensAssets→LensRuntime.environment→SgRunner 对齐唯一受管 tools 绝对目录，核 canonical/链接归属和 nativeLibraryDir 目标，拒绝已有普通文件/目录逃逸，不删除未知占用文件。leader候选的dest/tools只解决路径对齐：现有_matches拒绝资产树任意Link，必须补完整安装生命周期，不能全盘放松校验或接受任意链接。JS 原 0003 先回源再最小修正，不让相对/项目可控路径绕过信任过滤。验收：连续两次ensure不重复安装（安装次数/marker/成员字节有证据）、受管绝对路径工具发现正例、不存在/不可执行/项目不受信任等原安全负例，实际 lens 工具层红→绿，不以 shell 成功代替。
4. 资产生成恢复真实解包合同的统一 package/ 顶层，核成员路径/权限/链接/manifest 版本/哈希。跑实际 EngineAssetTransaction/LensAssets 冷装、修复、reset/再装与 canary 保留。验收：真实安装入口接受同一 tgz；不能只 tar 列表/写 marker 或 vm 直接解包冒充。
5. 按 R2 实际归档名映射13项目标 grammar 文本（TSX/TypeScript 可共用来源但逐分发路径说明），补齐当前12条 NOTICE_TEXT_MISSING，核全部18分发路径及 bash/yaml override。验收：逐 wasm hash→上游版本/提交→许可文本→最终notice成员；同一最终 tgz 的成员内容实际齐全，不能以17/18 lock或cue一份称13份完成。
6. 堆策略只限 EngineService 创建的引擎子进程，回源确认真实 RPC 和 CLI 两条通道，不用两个字符串锚点盲改。不引入任意整数新环境开关；保留用户显式 engine_args env 优先级，正确合并/保留合法既有 Node 参数和冲突规则。依据真实内存测量给必要最小默认策略，25%/512–1536只是待证候选，不自动获批。验收：两通道实际 env/argv、显式配置优先级、默认冷启/六包/峰值及资源不足准确终态；1536MB+4GB诊断条件不当设备规格。
7. 用修正后真实源码前台 Flutter 构建独立 debug APK，不在旧 APK 上只换 tgz。验收：analyze 零问题、原 logic 全套、受影响 runtime/安装用例；build exit0 且 Built build，源码/补丁后像、kernel或编译代码、lens tgz/manifest/native 与实际 APK 对应。APK 和精确源码/资产归档必须耐久列入清单，不只留 TEMP；签名成功不等于包含新 Dart。
8. 只用自有专用模拟器，先精确包/截图/新 dump 导航到引擎页，真实点击/回读状态并取得引擎进程与日志。启动失败分层定位安装、导航、引擎，不点击猜测的强制复位；需要重置只在自己的包且保持canary。验收：在业务发送前确认实际RPC主入口/包选择范围，不再把仅58字节事件文件作为工具证据。
9. 建真实合法项目，从实际应用 /cd 或选择器通过 WorkspaceManager→EngineService.cwdOverride→SessionManager.enterWorkspace，核 nonce/cwd/会话。原未预激活夹具在运行中激活，开受控诊断关联请求/响应/agent事件；不得用 session_start 预激活关旧缺口。验收：实际loop恢复、settled/restored/fixture_final，异常/中止 finally恢复样本且hash相同。
10. 在该实际 pi 主入口完成全部13工具：AST search、outline非空合理结构、replace预览不写/真实apply与恢复、symbol_search索引与project_report graph真实终态、LSP确认/TS2322/defer/suppress。导航 definition 与 documentSymbol fallback分列；6133按原blocking身份。验收：每行schema/请求/响应/isError/来源/写前后hash/终态，原wrong/no_server/五个只有错误红例保留，不降低expected。
11. 交App/扩展源码/生成资产与NOTICE分开窄补丁、最终字节、真实工具矩阵、资源原始数据、完整可复跑入口、REPORT/OPEN-ITEMS及封存。DS5统一引擎assetVersion>16；你可以用明确候选版本验证但不覆盖共享同号资产。实体平板归DS6，设备结果不由模拟器盖章，完整APK非lens许可交DS5。环境阻塞给具体错误并继续独立实现，不再仅核输入后称产品完成。
''',
 'DS3':r'''
延续已经派出的 DS3-after-lead16-R2，不重复建立另一条并发任务。若当前会话已在做则用本提示词核漏，不覆写旧封存。输出 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2/` 唯一新交付；无产品修改、无设备操作。直接前置为 DS3 R1b 及 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/REVIEW.md`。

1. 固定脚本基线 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS3/candidate-script-source.zip`，SHA256=37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd；原件只读，复制本轮D树。按R1b双补丁逐步check/apply核51后像，先复现该次leader的repro-ds3-r1b.py。验收：原37负例保留，目标门的实际错误通过须用同判据转拒绝，不用缺记录/AttributeError或任意异常计绿。
2. Case C 原三卡无终态/无图/会话绑定失败不得PASS；工具已开始后的中断、图片/参数/同toolCallId真实终态、同会话后续成功轮是硬门。旧早截断空arguments/no toolResult仅狭窄运输观察，图片/label未知不能check=true吞进总PASS。必要字段不可判定输出OPEN/BLOCKED及非通过退出码，不用新协议契约替换原场景。验收：缺卡图、错参数/工具名、每卡串FINAL-A/B/C、7张重复旧卡均在对应目标门拒绝，卡数量不被set去重掩盖。
3. 对每逻辑轮区分scenario/round/mode并持久化，保留同轮重发拒绝。修cases._next_round在sent已写而phaseIndex未推进时分配新轮的问题；跨进程恢复复用原记录。验收：D3/D8、E3/E5两轮各发送一次，断点恢复不重发、不清sends/换nonce绕过，旧轮不被新轮覆盖。
4. D/E终态与截图恢复都需连续稳定观察；D11/E7超时不得拿末快照_accept通过。C4 stable.cardHashes与_reobserve层级一致，截图审批前后/暂停恢复重核同轮卡数量/内容/图片以及nonce/APK/run/会话/逻辑轮全部身份。验收：terminalTimeouts却PASS、截图后换另一组三卡、错非空arguments均拒绝，同截图sha不能批准不同状态。
5. HOME操作前紧邻输入重核精确前台；进程查询失败/超时/空输出不标known=True，不凭任意node/libnode子串识别引擎。停止须原PID+startTime/argv/所属路径/归属实际消失，旧PID reparent到PID1仍活拒绝，同PID不同代重核完整身份。验收：D恢复后新轮与E最终轮有终态截图/暂停确认；真实CLI正反例记录零错误输入。
6. E已完成轮重启只证明已完成轮隔离；设备旧代迟到帧无实证继续UNKNOWN，不将宿主注入改称设备。faux仅加不含正文/凭据、绑定本轮的deliberateDisconnect/响应长度/hash/结束标志元数据；字段缺失/跨轮错序拒绝。原始JSONL与脱敏投影分标，仅受控自产且确认无凭据的原始夹具可回放，损坏JSON的脱敏文本不得冒充协议证据。验收：真实Node链与CLI兼容，不以手写JSON冒充整链。
7. 重做9项红→绿并核确切拒绝原因，运行37原负例、真实CLI跨进程正向/暂停续跑/新增负例。SIMULATED与真实分层，模拟人工审批不称目视；555记录应标554事件+1RPC响应。验收：全CLI与持久状态门，不只单函数局部绿。
8. baseline必要窄修与新增C/D/E分开补丁，不强求add-only保留旧漏检；交可复跑源、输入/后像/hash、原raw、更新DS6手册。512K语义开销、subagent真实status.json、实体large/取消恢复仍OPEN。设备只有DS6，脚本经leader接收前旧C/D/E继续停用；不改产品脱敏或截断语义内容。
''',
 'DS4':r'''
本轮是接收通知，不再新增DS4返工任务，不重复整轮实验或为已接收字节重建APK。原 DS4-after-lead16-R2 与 R1run2 封存保持只读。

1. 读取本包REVIEW.md、DS4-ERRATA.json：你的同字节运行增量与已测customTools/override/registry范围已被leader条件接收给DS5。完整coding-agent tsc、可分发声明、case1/2机制、动态MCP和App/设备仍UNKNOWN，九反例expected/134行owner状态不改。
2. 构建直接输入预检和恒真断言小错由leader另存候选，相关检查已随包。DS5负责复制修正入口到自己的D树和最终真实重建/回归；你无需另开R3重复封存。若后续接收问询，仅回源现有材料回答，不扩大运行结论或自批发布。
3. 保留现有清理/许可/构建证据。若已有本轮后续工作正在运行，先报告其确切阶段和新增原始证据，不为本通知清理别人目录或停止共享进程。新实质任务另行派发，本通知不授权改共享代码、设备或长期文档。
''',
 'DS5':r'''
输出自己的 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16/` 唯一新交付。你负责最终组合、真实构建和具体恢复包；当前可以准备，不能绕过未接收实现直接冻结。

1. 核 FINAL16 622文件/完整hash/ZIP安全，基线内容不再叠旧 cumulative。逐项建立“输入→leader接收范围→补丁前后像→最终源/包成员”表。验收：R3 DS1不是标准入口；DS2 R3不可运行候选不能合入；DS4 R2相同运行字节及已测SDK条件接收；DS3脚本按最新leader状态。
2. 可立即在隔离树接入 DS4 已接收 R1 run2 运行/源码窄补丁。固定运行 ZIP SHA256=ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87；源码补丁=4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c，运行补丁=631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc。耐久路径见本包 FIXED-INPUTS.json。验收：先check再apply、82成员相等链、原43schema/四本地模块与官方external规则保留，不能把测试shim当产品。
3. 用本包 build/run-safe-build-corrected.py 连同官方 build-current-runtime-bundle.mjs/official-oauth-load.ts，复制到自己的 D 构建目录后执行。leader只验证20个直接输入及8个缺失拒绝，未真实构建；仍核固定esbuild、package/依赖和实际官方输入。验收：预检在删旧bundle前失败；在一次性可重建树实际运行、后像/成员核验；不承诺传递全闭包或在共享树运行rmSync。
4. 实际产品入口 dist/bundle/cli.js，用官方归档入口真实重建；dist/core修改不能替代。核最终精确成员、旧chunks移除、43schema与4本地模块，实际CLI4/schema11/真实SDK与六包回归绑定最终字节。复用customTools探针时在自己的副本check/apply本包DS4-sdk-assertion.patch，再适配已清理的旧ROOT与原封存输出路径，不能覆盖原R2。验收：DS4原case1/2机制/完整tsc/可分发声明仍单列，不宣称全规范或全部类型通过；不改134行owner/status。
5. 等 DS1-R4/DS2-R4 必要实现及 leader 接收，逐步合并最小增量。EngineService双通道env/settings helper/lens/debug query、powerline共同写锁/RPC不能互相覆盖。验收：三方回源归并、每步check/apply/后像；DS2 malformed Dart、错根tgz或旧kernel重包不得作为输入。
6. 核npm双闭包：真CLI11.19.0、CLI2406成员与扩展独立pipocket-extensions树，六包固定版本与powerline共同锁后像保留；原总17286成员是基线，如新数量说明差异。验收：最终归档逐成员内容/权限/链接、包完整性/许可，不能把扩展树替代真正npm。
7. 最终字节跑 analyze 零问题、原逻辑完整套件、相关runtime、新host缺口及资产失败交换/恢复。完整套件给足真实总运行时间，原单项120秒不偷偷改。安装类用例调度只有合格DS1入口接收后才采用；240仅宿主候选预算、staged flush RFC不接受。验收：整套与单例分列，Windows reset1314与已接受Linux/Android逻辑范围明确，红例未覆盖不称全绿。
8. 新任务镜像在D专属树，分步同步与前台构建，显式SDK/JDK/PUB_CACHE和作用域环境，不改全局或共享Gradle。验收：exit0且Built build才取产物，核非旧包、ZIP/ABI/签名/源码、APK内pi/npm/lens/manifest及NOTICE；全APK非lens许可闭包归你。静态预检不代替真实构建。
9. 统一分配新的引擎assetVersion>16并锁最终输入；独立lens版本按其manifest单列。准备具体正式候选与实际同签名恢复APK，versionCode/assetVersion须满足既有高版本覆盖/恢复约定，未确认值标建议不冒充批准；候选→失败交换→恢复的会话/配置canary在隔离数据集验证，不读用户auth。验收：源码、包、证书、ABI、旧新版本映射和恢复步骤可审；不擅自覆盖正式设备。
10. 给DS6唯一最终SOURCE/APK/ASSETS/CERT/ABI/脚本清单及矩阵；leader接收后才开设备阶段B，避免等设备全通过才冻结的循环。包与构建产物、装机时base.apk三处hash/ZIP双读，任何换包旧证据只归旧身份。根进度与十文档当前值只交窄补丁，自己不改共享文档/覆盖表、不提交发布。
''',
 'DS6':r'''
输出 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16/` 唯一新交付。你是唯一实体设备操作者；当前仅平板条件，手机保持 UNKNOWN，不把模拟器或旧包结果代替它。

1. 阶段A先核设备可见性/归属、自己独立包状态和采集入口，不因一次ADB失败判全机离线，不重启共享ADB/他人服务。用户已允许切所需应用；切后精确前台包名相等、真实截图尺寸、每次点击前新dump。验收：实际目视截图，不用OCR/比例替代；没有图像能力停对应步骤交leader。
2. 原FINAL16阶段A APK路径与hash见FIXED-INPUTS.json，仅归旧包；核ZIP/ABI/包归属，不能覆盖不明debug/正式包。自己的新包安装后立即force-stop，再布置假provider/owner/nonce和夹具，确认无引擎业务后明确启动。验收：pm path拉base.apk与归档/镜像hash对应，APK中读pi/npm/lens/manifest，支持目录只核active marker/实际展开文件，不造tgz。
3. 恢复真实导航/composer/发送控件采集；原5节点、semanticsEnabled真但Android桥未出节点的问题不能当已修。沿App生命周期/UiAutomation/虚拟节点逐层定位，只修必要局部或交具体红例。验收：不目测坐标、不伪造dump、不降低节点门、不用VM直接业务调用绕过不可达UI、禁系统BACK。
4. 先做/probe-state新nonce本地往返，核实际自有本地faux model/provider/session/leaf、空会话与无旧草稿，再允许受控消息。目录选择或/cd必须通过真实workspace链，核cwd存在/nonce。验收：本地命令不当模型发送，真实用户配置与历史不读不改。
5. 阶段B严格等DS5新冻结与leader接收，将源码/APK/assets/版本/证书/ABI/脚本/配置期望整体切换。DS2 R3旧kernel重包、坏tgz不能用于新功能验收；DS4 SDK局部接收不能给设备盖章。验收：每个场景绑定同一冻结身份，恢复/暂停后重验实际包/会话；旧16结果仅旧身份。
6. DS1设备矩阵：真实设置页面首次保存及可见等待/错误/重试，helper冷启/共同锁预算、被杀回收、reset/再装/会话配置canary。验收：真实Future结束与UI链同时取证，不把Windows90秒或240秒预算当手机规格；失败可见，不宣称等待即成功。
7. DS2设备矩阵：实际引擎RPC与包选择、全部13工具、AST/原生路径、真实LSP确认/TS2322/defer/suppress、索引/graph终态、运行中激活及异常恢复、公开reset-canary。验收：工具层请求/响应/文件hash/终态与页面对应，不用直接shell成功、预激活或fallback冒充原请求；默认堆与六包冷启/峰值/稳态资源分测。
8. DS3设备矩阵：512000 large真实三卡各图/自己的FINAL/同toolCallId终态，无串卡；底部停止与显式停止、断流后同会话新轮、停止重启/后台恢复/真实PID启动代与旧代晚帧、subagent真实status.json及父页面。验收：只能用DS3修后经leader接收脚本，旧C/D/E仍停用；case_id/同轮防重发、启动后再取消、超时不降级、即时HOME前台、截图到确认无换卡、真实status均硬门。无真实迟到样本该行UNKNOWN。
9. 测512K语义label真实dump大小/耗时与页面，不先猜手机185秒原因、不截短产品/样本凑通过。DS4六包：powerline独立widget/queue/stash/偏好、ask四类与todo真实CRUD、websearch边界/受控联网、C4配置保存/清除/选择后重开消费；最终schema接口按DS5真实faux夹具测，不把包4213/CLI11当动态MCP全部支持。验收：帧、状态、页面同包对应，register不当功能通过。
10. 父/子进程内存/慢启动固定单位和采样，debug/正式分列；OOM/权限/系统限制保留原错，不改全局策略。正式覆盖须leader接受具体同签名高code/asset实际恢复配对与范围，当前不卸载/清数据/覆盖正式包。验收：debug不能代表正式升级恢复，手机仍缺当轮实证。
11. 测试同轮删除精确自有配置/夹具/包/转发并复读空态，若改变IME还原复读，不删他人probe或正式历史。二进制用nonce远端根+adb push并回读，禁Windows stdin二进制/forward remove-all。交原图目视、每次dump/动作、真实帧/会话/源包绑定、文件与资源数据。采集不可达停对应业务而继续独立离线工作，不只重复核哈希或放宽判据交差。
'''
}
for worker, task in tasks.items():
    body = '# '+worker+' 当前完整派发提示词（2026-11-06）\n\n'+header+'\n'+task+'\n\n'+common
    body = body.replace('@DEST@', dest.as_posix()).replace('@WORKER@',worker)
    write(worker+'.md',body)
    # Reuse the already checked scoped wrapper byte for byte.
    template=(lead/'ds12-r2-review-2026-11-06/Run-DS1.cmd').read_bytes().replace(b'DS1',worker.encode())
    (root/('Run-'+worker+'.cmd')).write_bytes(template)

shutil.copyfile(lead/'ds12-r2-review-2026-11-06/Verify-Environment.py',root/'Verify-Environment.py')
build_src = workers/'DS4-after-lead16-R2/build'
(root/'build').mkdir(exist_ok=True)
shutil.copyfile(root/'run-safe-build-corrected.py',root/'build/run-safe-build-corrected.py')
for name in ('build-current-runtime-bundle.mjs','official-oauth-load.ts'):
    shutil.copyfile(build_src/name,root/'build'/name)

write('FIXED-INPUTS.json',json.dumps({
 'source': {'path':str(lead/'direct-closeout-2026-11-06/FINAL16/candidate-source.zip'),'sha256':'7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659','bytes':427334154,'files':622},
 'baselineApk': {'path':str(lead/'direct-closeout-2026-11-06/FINAL16/pipocket-engine16-lead-debug.apk'),'sha256':'59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a','package':'com.pipocket.pipoc.lead.debug','scope':'FINAL16 phase A only, not final upgraded SKU'},
 'DS4acceptedRuntime':{'directory':str(workers/'DS4-after-lead16-R1/run2-20261106-0525'),'archive':'bundles/schema-documents-bundle-runtime.zip','sha256':'ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87','members':82},
 'receiptIdentities':json.loads((root/'INPUT-VERIFY.json').read_text(encoding='utf8')),
 'offlinePackage':False,'externalInputs':'Fixed F-drive source, SDK, sealed evidence remain read-only dependencies; this is a dispatch package, not full source/APK mirror'
},ensure_ascii=False,indent=2))
write('README.md',r'''
# 当前可派发包：六个 DS 会话的当前指令

**FACT 事实**：完整审查见 [REVIEW.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/REVIEW.md)；三个输入清单已逐项双读核验。小修候选和验证范围随包附带，均未写入共享 App。

| 接收会话 | 当前工作 | 完整提示词 |
|---|---|---|
| DS1 | 修 Job 启动/握手/最终出口与收尾；R3尚不能当标准入口 | [DS1.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS1.md) |
| DS2 | 修源码与受管目录、tgz根/NOTICE、堆双通道，再真实构建与13工具 | [DS2.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS2.md) |
| DS3 | 延续此前R2脚本验收门修正，任务未加新轮次 | [DS3.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS3.md) |
| DS4 | 本轮接收通知，无需新增返工或重复实验 | [DS4.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS4.md) |
| DS5 | 可先接 DS4 已测SDK/运行字节做准备；等必要实现接收后最终冻结/恢复配对 | [DS5.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS5.md) |
| DS6 | 可先平板阶段A采集；阶段B等最终冻结及合格脚本 | [DS6.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS6.md) |

**INFERENCE 推断｜模型建议**：以上均 DeepSeek V4.1 Flash 1017，思考开启，最高可用档；实际不可见写 UNKNOWN。DS6 须能实际看图，否则图片门交 leader。

先并行 DS1/DS2，DS5同时准备；DS6无需等待即可做阶段A。DS4本轮不再返工；DS3继续此前已派修正任务，新结果仍需审核。每次命令经本包对应 Run-DS*.cmd，先运行 Verify-Environment.py。各提示词已完整包含共用规范，不需要再复制旧版历史正文。

**FACT 事实｜包的边界**：这是可执行入口、提示词、审查和小修候选包，F盘固定源码/SDK/历史证据仍是只读依赖（完整值见 FIXED-INPUTS.json），不是离线源码/APK全集。build/修正入口只补20个直接输入预检，不是传递闭包保证；DS2两Dart补丁只有check/apply/解析证据；DS1候选只修尾部状态门。

本目录耐久只读；带输出的检查/构建脚本复制到自己的 D 盘任务根再跑，不能覆盖本包 JSON。原SDK探针的历史临时路径已失效，随包只发断言窄补丁和已测证据，不提供可覆盖封存目录的旧探针执行入口。

**UNKNOWN 未知**：当前最终 App 完整门、合格设备同包矩阵、正式升级/恢复和外部授权尚需对应证据；本包不提升这些状态。文档预览/送模型功能仍属二期。

封存清单 SHA256.json 排除自身；发布核验记录 DELIVERY.json 位于 F 盘审查目录，绑定 ZIP 和清单完整哈希，避免自包含循环。旧派发包和原交付保留，当前只使用本目录入口。
''')

sources = [prior_common_path,ds1/'DS1.md',ds1/'DS5.md',lead/'ds12-r2-review-2026-11-06/DS6.md',lead/'ds-r1-receipt-2026-11-06/DS3.md',build_src/'run-safe-build.py']
write('PROMPT-SOURCES.json',json.dumps([{'path':str(p),'sha256':sha(p)} for p in sources],indent=2))
print(json.dumps({'review':str(root/'REVIEW.md'),'prompts':list(tasks),'target':str(dest),'note':'Prepared, not yet sealed or published'},ensure_ascii=False))
