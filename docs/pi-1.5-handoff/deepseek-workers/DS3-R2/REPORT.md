# DS3-R2 交付报告：运行身份、暂停恢复与当前会话绑定

**Worker**：DS3-R2（DeepSeek 执行 worker）。本会话只做脚本可靠性；不操作设备、不改 App 产品、不关闭四行、不接受自己的交付。
**交付目录**：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-R2/`；原 DS3-R1 与共享 App 保持只读未改。
**模型口径**：显示名 deepseek-v4.1-flash；本会话运行中平台先后报告过模型切换，具体上游认证版本/思考强度档无法从执行环境确认（**UNKNOWN**），不把显示名写成官方版本。

## 结论（先看这里）

**FACT**：leader 审核的三个红例已在**封存只读 DS3-R1 代码**上独立复现（零真实子进程、零设备动作）：完成态跨 serial/APK/tag 复用 PASS=True，视觉暂停后换已装 APK 仍继续 PASS=True，可见 provider 不同仍发送=True。证据：`checks/PRE-PATCH-RED-R2.json`。

**FACT**：修复后重跑 **37/37** 确定性无设备负例通过（原 18 项 + 新增 19 项），`realSubprocessCalls=0`、退出 0。证据：`checks/NEGATIVES-R2.json`。

**FACT**：归档形状 **9/9** 断言通过；真实整数毫秒时间戳 bind_round 红→绿（red=True, green=True）；精确 mCurrentFocus 解析用真实归档 dumpsys 样本验证（realSampleOk=True）。

**FACT**：完整 CLI 入口以真实跨进程方式验证：PASS(0)/FAILED(1)/PAUSED(3)/BLOCKED(4)/USAGE(2) 五条退出路径、相对 config 从约定根解析（两个不同 cwd 结果一致）、封存输出保护、显式 fresh/--resume 区分均通过；PowerShell wrapper **实际执行成功**（无执行策略绕过）：exit=0，输出 `{"tests": 37, "passed": 37, "realSubprocessCalls": 0, "failed": []}`。证据：`checks/CLI-ENTRY-R2.json`、`checks/RESULT-EXIT-CODES-R2.json`。

**FACT**：本轮实现并验证的状态合同：
- 运行身份绑定 case 类型/variant/tag、serial/package、期望候选 APK、配置指纹、夹具基线、状态目录与传输种类；新运行不加载旧 state；--resume 只续同一未结束身份；全部拒绝发生在任何设备命令之前（transport calls=0）。
- resume 先重核 serial/package/当前已装 APK（fresh pull+sha256，磁盘 installed-apk.json 只作审计）与已绑定 session，再处理截图/phase；APK 被换、缓存伪造、前台包名冲突、session 被外部改写均 BLOCKED 且零 App 输入。
- 截图 approval 重新计算 PNG 实际摘要、尺寸，并核对 run identity/tag/phase/serial/package/transport；改图、错 sha、错 phase、别 run 均拒绝。
- 当前会话绑定不使用 `ls -t`：以发送前全量 session 文件内容快照 + 发送后唯一变化文件（新增或纯追加）、active branch（文件最后 entry 的 parent 链）上的 provider/model/用户消息/tool id 绑定；后续发送与 bind_round 只读同一路径/分支。
- mCurrentFocus 解析为精确 package/activity 组件，禁止子串匹配；前缀/后缀碰撞、锁屏、null、多行、不可解析均零输入拒绝。

**FACT（无产品补丁）**：本轮没有可复现产品红例，未改 App 代码、App 测试、截断、超时、功能开关；`CHANGED_FILES.json.productPatches=[]`。patch 仅脚本/测试：`patches/DS3-R2-on-R1-plus-leader.patch`。

**FACT（前置）**：封存 DS3-R1 输入 496 成员逐一重哈希全部匹配（manifest self sha `b351fba63d247acaf34c9e29dd23dbc41f2a22abbf85ccbbcf1351a7bfbdb584`）；leader 窄补丁 check/apply=0 且 4 文件后像逐字节相符。

**UNKNOWN**：真实手机/平板 A/B、诊断包生命周期、185.17s 归因、四行设备项仍未关闭；本 worker 不关闭也不接受自己的交付。

**BLOCKED（本条为开放性缺口，详见 OPEN-ITEMS）**：`get_state.sessionFile` 只存在于 App 自己持有的 RPC 通道，磁盘上没有可 run-as 读取的“当前会话指针”（App 的 currentSessionFile 是运行期字段，shared_prefs 不持久化）；`ls -t` 已被明令禁止。因此**发送前**无法证明“当前会话 path”；本轮用发送时内容寻址绑定替代（唯一变化文件 + 分支解析），并交付最小只读接口需求给 leader（OPEN-1）。

## 一、输入与基线

| 项 | 值 | 来源 |
|---|---|---|
| 封存 R1 manifest | `b351fba63d247acaf34c9e29dd23dbc41f2a22abbf85ccbbcf1351a7bfbdb584`，496 成员 | checks/INPUT-VERIFICATION-R2.json |
| leader 窄补丁 | `f76ebc7f2565d6142451979a55803255431f645bd92a17aae4be5a2add842edd` | INPUTS.json |
| 本轮增量 patch | `3a9ff1e5c8551c7e6ad5e8a03ed1f80db07b7e55a5c9334b90a8a839c511e9b7`（235152 B） | checks/PATCH-REPLAY-R2.json |
| 根仓库 baseline | HEAD `69ec4837…`（开工时 status 已记录） | OPERATIONS/INPUTS |
| pipocket baseline | HEAD `7182ed94…` | INPUTS.repoBaselines |
| 真实 session 样本 | `2034de776191206946f9730aee5d3506472d328fd106a1a922a7fe0ec6456958` | fixtures/archived-session-interrupt.jsonl |
| 真实 focus 样本 | `eb16ab5dc665948d4d9859d01d7ad52df6bc2c76dc59f12ffca0e4ac7cb6f858` | fixtures/archived-initial-focus.txt |

## 二、逐项验证（任务步骤 1–9）

### 步骤 1：核输入与复现基线
- **FACT**：R1 496 成员重哈希全匹配；TEMP 中重建 R1 副本后 `git apply --check/apply` leader 补丁 exit 0，4 文件 before/after 哈希与 `small-fixes/VERIFICATION.json` 完全一致。证据：`checks/INPUT-VERIFICATION-R2.json`、`checks/PATCH-REPLAY-R2.json`。
- **FACT**：全程未发生真实设备/付费调用；所有测试 transport 为 ScriptedTransport/FileWorldTransport，负例套件把 `transport.subprocess.run` 打成一旦调用即失败（realSubprocessCalls=0）。

### 步骤 2：复现 leader 三个红例
- **FACT**：用封存 R1 原代码、显式模拟 transport 复现：
  - 完成态跨身份复用：first=PASS, new=PASS, newTransportCalls=0, 新 tag 被保留为旧 tag；
  - 视觉暂停后换包：paused=PAUSED, resumed=PASS, 新命令中 APK pull=0；
  - 可见 provider 不符：configured=probe-c1-r2, visible=probe-other-provider, sentCount=1, sendObserved=true。
  - 证据：`checks/PRE-PATCH-RED-R2.json`（sealed 模块 6 个文件的 sha256 也一并记录）。

### 步骤 3：运行身份与状态合同
- **FACT**：新增 `tools/ds3r1/identity.py` 与 CaseRunner 启动期校验；所有拒绝发生在 Device 命令前。
  - `state-completed-cross-identity-blocked`：PASS — 观察 {"first": "PASS", "second": "BLOCKED"}
  - `state-case-variant-swap-blocked`：PASS — 观察 {}
  - `state-config-fixture-change-blocked`：PASS — 观察 {"configChange": "BLOCKED", "fixtureResume": "BLOCKED"}
  - `state-terminal-failed-reuse-blocked`：PASS — 观察 {"failedStatus": "FAILED"}
  - `state-unfinished-new-run-blocked`：PASS — 观察 {"paused": "PAUSED_FOR_VISUAL_REVIEW", "fresh": "BLOCKED"}
  - `resume-no-state-blocked`：PASS — 观察 {"status": "BLOCKED"}
- **FACT**：正控 `resume-same-run-positive` 通过：暂停→新进程 resume→PASS，totalSendTaps=1、worldSends=1，未重复发送。

### 步骤 4：暂停恢复与截图 approval
- **FACT**：`resume-identity-diff-blocked` = PASS；全部 BLOCKED 且 after-pause App input=0。
- **FACT**：`resume-apk-replaced-blocked` = PASS；全部 BLOCKED 且 after-pause App input=0。
- **FACT**：`resume-apk-cache-not-trusted` = PASS；全部 BLOCKED 且 after-pause App input=0。
- **FACT**：`resume-foreground-package-blocked` = PASS；全部 BLOCKED 且 after-pause App input=0。
- **FACT**：`visual-approval-tampered-blocked` = PASS；全部 BLOCKED 且 after-pause App input=0。
- **FACT**：`session-resume-recheck-blocked` = PASS；全部 BLOCKED 且 after-pause App input=0。
- **FACT**：`installed-apk.json` 只写审计；resume 一律 fresh `pm path`+`pull`+sha256；缓存伪造仍 BLOCKED。

### 步骤 5：当前会话 / 分支绑定
- **FACT**：`session_probe.py` 重写：禁止 latest；`snapshot()` 内容寻址全量 session 文件；`bind_send` 要求恰好 1 个变化文件、纯追加前缀校验、唯一新 user 消息（精确文本+整数毫秒时间戳）、active branch provider/model 精确等于配置；`bind_round` 只读记录 path/分支。
- **FACT**：`session-visible-provider-mismatch-blocked` = PASS；关键观察：{"status": "BLOCKED"}
- **FACT**：`session-newest-decoy-not-used` = PASS；关键观察：{"status": "PASS", "boundPath": "files/pihome/sessions/--data-data-com.pipocket.pipoc.debug-files--/2026-11-05T04-46-59-161Z_01a1aa08-1658-723f-adf4-a83910207250.jsonl", "currentSessionPath": "files/pihome/sessions/--dat
- **FACT**：`session-concurrent-write-blocked` = PASS；关键观察：{"status": "FAILED"}
- **FACT**：`session-branch-model-change` = PASS；关键观察：{"activeBranchModelUsed": ["probe-c1-r2", "c1-r2"], "fileOrderLastModelChange": ["probe-other-provider", "other-model"], "blocked": true}
- **FACT**：`session-snapshot-fallback` = PASS；关键观察：{"status": "PASS", "snapshotMethod": "cat-fallback", "boundPath": "files/pihome/sessions/--data-data-com.pipocket.pipoc.debug-files--/2026-11-05T04-46-59-161Z_01a1aa08-1658-723f-adf4-a83910207250.jsonl"}
- **FACT**：`happy-a-passes` 中断言绑定 path 属于当前 session 文件、userEntryId 唯一、本轮 3 个 tool id（A/B/C）、userCount=1、send tap=1。
- **BLOCKED**：发送前 current-session identity 无真实只读入口，详见 OPEN-1；本轮未猜路径、未改 App 架构，未退回宽松门。

### 步骤 6：精确 mCurrentFocus 与既有纪律
- **FACT**：`layout.parse_current_focus` 用组件正则精确解析；真实归档 `mCurrentFocus=Window{38dbb86 u0 com.pipocket.pipoc/…MainActivity}` 解析正确；同前缀/同后缀/锁屏/null/多行/不可解析全部拒绝且零输入。证据：`checks/FOCUS-PARSER-R2.json`、`NEGATIVES-R2.json#focus-exact-and-collisions`。
- **FACT**：R1 既有准备链纪律保留：每轮新 dump 文件 + exit0 + 本轮新建 + APPLICATION/锚点；禁止 BACK（静态检查 `system-back-key-forbidden`=true）；IME 记录/复读保留；截图尺寸/每次点击前新 dump 未退化（原 18 负例全通过）。

### 步骤 7：CLI / wrapper
- **FACT**：CLI 显式 fresh/--resume；`--approve-visual` 无 `--resume`=USAGE；case-a 带 `--variant`=USAGE；fresh case-b 缺 variant=USAGE；relative config 从 delivery root 解析（cwd1/cwd2 结果一致）；`--out` 必须新路径且在交付树与封存 R1 之外。跨进程证据见 `checks/CLI-ENTRY-R2.json`。
- **FACT**：wrapper AST errorCount=0；实际执行 negatives exit=0，输出 37/37（无 ExecutionPolicy 绕过）。

### 步骤 8：重跑与退出码
- **FACT**：原 18 负例 18/18；新增 19 项 19/19；归档 9 断言全通过；timestamp 红绿通过；新增三组状态红绿通过（见上）。
- **FACT**：退出码矩阵（真实 CLI 子进程）：
  - PASS: expected=0 observed=0
  - FAILED: expected=1 observed=1
  - PAUSED_FOR_VISUAL_REVIEW: expected=3 observed=3
  - BLOCKED: expected=4 observed=4
  - USAGE: expected=2 observed=2

### 步骤 9：交付
- **FACT**：交付 108 路径；增量 patch 可在“封存 R1 + leader 补丁”上 check/apply=0，且 replay 后整树与交付后像逐字节一致（mismatches=0）。
- **FACT**：SHA256.json 双读一致由 `checks/DELIVERY-VERIFY.json`（清单前双读）与交付后 `verify-delivery.py` 复核共同证明。

## 三、阻断门核对

- 旧 state 跨身份直接 PASS：**不存在**（state-* 组全 BLOCKED/零调用）。
- 缓存 APK 替代当前身份：**不存在**（fresh pull；cache-not-trusted 负例）。
- 最新 session 冒充当前会话：**不存在**（内容寻址唯一变化文件 + 分支解析；decoy 负例）。
- UI/provider 不符仍发送：**不存在**（精确 chip 标签门；红例 3 已修）。
- 修改 expected / 假造设备证据：**不存在**（无设备数据；所有 SIMULATED 记录带 evidenceClass）。
- 目视 approval 只凭旧记录：**不存在**（实际 PNG 字节+尺寸+run/phase 绑定）。

## 四、开放项与所有权

- **BLOCKED OPEN-1** pre-send current-session identity cannot be proven from any existing read-only App interface —— minimal read-only interface for the current session identity before a send, e.g. a read-only device-visible status file (run-as readable) containing get_state.sessionFile/sessionId/model provider+id, or a read-only debug RPC that returns the same fields.（owner: leader / DS5 to decide the minimal interface; DS3-R2 cannot add App architecture.）
- **UNKNOWN OPEN-2** device execution of the R2 scripts —— leader review, then DS6 phone-first/tablet-second run with the frozen APK（owner: leader review -> DS6）
- **UNKNOWN OPEN-3** device A/B results and visual approvals —— real phone/tablet case-a/case-b runs with human screenshot approval（owner: DS6）
- **UNKNOWN OPEN-4** tablet breakpoint chip label —— tablet run evidence (screenshot + layout) to confirm the chip label form（owner: DS6）
- **FACT OPEN-5** wrapper actually executed in this session —— none for the no-device action; device action not attempted（owner: DS6）
- **FACT OPEN-6** no product patch —— none; no reproducible product red case in this round（owner: reopen only if real device evidence exposes a product defect）
- **FACT OPEN-7** four-row device items not closed —— this worker does not close or accept any of the four device rows（owner: leader/DS6）

## 五、复跑与清理

1. `cd <delivery>`；2. `python -B -m ds3r1.cli negatives --out <own-temp>/NEG.json`（37/37, realSubprocessCalls=0）；
3. `python -B -m ds3r1.cli archived-probe --out <own-temp>/ARCH.json`（9 断言）；
4. 一键：`powershell -NoProfile -File tools/run-ds3r2-checks.ps1 -OutDir <own-existing-temp-dir>`（写交付树外）。
5. 设备执行：填 `device-config.sample.json`→`device-config.json`（DS6 用冻结候选 APK），`tools/run-ds3r1-cases.ps1 -Action case-a -Tag …`；截图暂停后人工看图并 `-Resume -ApproveVisual <sha>`；`case-b` 分别跑 direct/bottom。

**FACT（清理）**：本轮唯一持久产物为本交付目录；自有 TEMP（`ds3r2-20261105-5514` 及其测试子目录）在交付复核后按路径核验并删除，未触碰他人 TEMP、封存 R1、共享 pipocket 与构建镜像。

**FACT（实际清理结果）**：按上述规则共匹配 **949** 个自有 TEMP 目录，删除 **949** 个，残留 **0**；无 policy 拒绝、无需保留。逐前缀计数与规则见 CLEANUP.json。

## 六、结论口径

- **FACT**：脚本侧三项 P1 红例已修复并由无设备确定性反例/正控证明；未关闭四行、未接受自己交付。
- **INFERENCE**：按任务要求，DS6 只能在 leader 复核本交付后用同一最终 APK 先手机后平板执行；脚本通过不能替代截图/帧/进程证据。
- **ASSUMPTION**：平板宽布局的模型 chip 文案为 `provider · model`（由 App 源码 `_modelChipLabel` 推得），网关同时接受 phone 短标签与 wide 标签两种精确形式；真实平板渲染仍待 DS6 证据。
- **UNKNOWN**：真实设备行为、收到帧/页面终态、模型计费调用均未在本轮发生或验证。

## 七、交付后复核（sealed delivery 自证）

**FACT**：从**已封存**的交付树调用 tools/run-ds3r2-checks.ps1 -OutDir <外部TEMP>，7 个无设备步骤全部 exit 0（negatives 37/37、archived 9 断言、pre-patch 三红、timestamp 红绿、focus 真实样本、static safety、CLI entry sealed-mode），RERUN-SUMMARY.json 见 checks/RERUN-SEALED-R2.json；输出只写调用者 TEMP，未写交付树。

**FACT**：交付的 PowerShell wrapper 在两台已安装引擎下分别实测：
- Windows PowerShell 5.1：执行策略拒绝未签名脚本，exit=1、未创建输出；记录拒绝，未做 ExecutionPolicy 绕过。
- pwsh 7：以 -NoProfile -File tools/run-ds3r1-cases.ps1 -Action negatives -OutPath <own-temp> 运行，exit=0，输出 {"tests": 37, "passed": 37, "realSubprocessCalls": 0}，输出文件已创建。
- 证据：checks/WRAPPER-SHELL-R2.json。

**FACT**：完整入口正控是真实跨进程调用（python -B -m ds3r1.cli 子进程 + 文件后端 fake transport），不是只调用单个函数；PASS/FAILED/PAUSED/BLOCKED/USAGE 五条退出路径矩阵见 checks/RESULT-EXIT-CODES-R2.json。

**FACT**：交付后 SHA256.json 双读复核通过；封存 DS3-R1 496 成员复读仍全匹配，共享根仓库与 pipocket 仓库的 HEAD/status 与开工基线逐行一致（无本 worker 改动）。
