# DS3-after-lead16-R1b 交付报告：C/D/E 重复轮次、进程与截图验收门

**FACT｜结论**：本轮在已封存 DS3 direct 脚本（37aeed0d…）的隔离副本上，先复现 leader 红例（Case C 假通过、D/E 第二次 success 编号冲突、工具身份/卡片内容漏检、进程证据未知仍通过、7 卡重复仍通过），再做最小窄补丁与新增 C/D/E 补齐；修复后同一判据全部拒绝，37/37 sealed negatives 保持通过，C/D/E 真实 CLI（文件式受控 transport）正向/暂停续跑/负向契约共 54/54 通过。**本任务不操作设备**：以上都是宿主 SIMULATED 证据，不能当设备 PASS。

## 0. 模型、环境与能力

- **FACT**：会话暴露的运行模型为 `deepseek-v4.1-flash`（本会话系统提示与 Agent 卡片）；思考开关/档位 **UNKNOWN**（入口未显示档位，未虚构 high）。
- **FACT**：工具能力：shell（pwsh）、文件读写、Python 3.14 / Node v24.21.0 / git 2.55；D 盘隔离环境经 `Run-DS3.cmd` → `Use-ProjectTemp.cmd` 启动，`Verify-Environment.py` PASS（TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，workspaceRoot=D:/PiAndroidTemp/workspaces，子进程落点同）。
- **FACT**：任务根 `D:/PiAndroidTemp/workspaces/DS3-r1-20261106-050730`（本 worker 新建、独占）；未操作用户 auth.json/凭证，未真实付费，未提交/发布，未改共享 pipocket 产品/测试文件，未执行任何手机/平板命令。

## 1. 输入（FACT）

| 输入 | 证据 | 结果 |
|---|---|---|
| 37ae 封存脚本基线 `DS3/candidate-script-source.zip` | checks/patch-verification.json、baseline-37ae-manifest.json | 121,775 B、43 成员、sha256=37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd；ZIP 完整性/成员安全通过；重新解包与清单逐字节一致 |
| FINAL16 共同源码 `FINAL16/candidate-source.zip` | INPUTS.json | 427,334,154 B、622 成员、sha256=7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659；完整性通过；不使用其产品改动 |
| FINAL16 脱敏夹具（tablet/fixture-source） | checks/fixture-source-hashes.json | faux-server.mjs 0ea05fed…、probe-engine16.ts 4059744c…、image.png 3778b71d…（46,259 B）、settings.json 5e149f04…、engine_args.json 2eacd550…、probe-engine16-owner.json 19379b01…；与 tablet/FIXTURE.json 记录一致 |
| 参考 faux 源 | checks/fixture-source-hashes.json | C3-R4/final/device-fixture/faux-server.mjs = 3d37f4d9…（原 runbook 引用）；C3-R3/c1-device-fixture-slow/probe-c1-r2.ts = 1490f036…；image.png 同 3778b71d… |
| 判据来源（归档真实会话） | checks/fixture-source-hashes.json、fixtures/CONTRACT-DISCONNECT.json | success session 7ade3899…、error session 27d4a2c9…、abort/stop session b97a2c8a…、interrupt session 2034de77…（均为只读归档，未改） |
| leader 审核 | `lead/ds1-ds3-review-v2-2026-11-06/REVIEW.md`、`DS3-R1-TASK.md` | 已固定读取，未改 |
| 双仓状态 | INPUTS.json | 根仓与 pipocket 的 HEAD/dirty 计数见文件；均只读、未触碰 |

## 2. 红例先复现（FACT）——9/9 在封存脚本上错误通过/被错误拒绝

`tests/repro_reds.py` 用真实方法（真实 `CaseC.c_accept`、真实 `CaseD.d_new_round`/`CaseE.e_round_two` 的 `CaseRunner._send_mode`+`Device.send`/`send_blockers`、真实 `verify_round`）在**封存副本**（sealed/ = 37ae + 原 ADDITIONS 未改）上复现：

| 红例 | 封存版观察 | 修复后同一脚本观察 |
|---|---|---|
| R1 Case C：3 张 terminal=None、无图运行中卡 + session 绑定失败 | `c_accept()` 返回 **PASS** | BLOCKED（无本轮持久轮次记录即拒绝） |
| R2 D 第二次 success 轮 | `GateBlocked: case-id 'TAG-success' already used`（两逻辑轮无法各发一次） | 不再撞编号：进入真实发送路径（探针前被测试的 forbidden 探针拦截） |
| R2 E 第二次 success 轮 | 同上 | 同上 |
| R3 工具 ID 后缀 A/B/C 相同但 tool name/arguments.label/mode 错误 | `verify_round` PASS | BINDING_INCOMPLETE |
| R4 每卡同时含 FINAL-A/B/C | PASS | MISSING_TOOL_TERMINAL（另含内容绑定失败） |
| R7 卡片文本与其自身 toolResult 文本不一致（FINAL+图片仍在） | PASS | 内容绑定拒绝（BINDING_INCOMPLETE/MISSING_TOOL_TERMINAL） |
| R8 成功轮无任何 toolResult 消息（无完整消息证据） | PASS | BINDING_INCOMPLETE（保持 UNKNOWN，不 PASS） |
| R5 E engine cycle 进程身份未知（仅页面文案） | `e_cycle()` 返回 stopped/started | GateBlocked（进程身份不可证明 → BLOCKED） |
| R6 E 第二轮：旧 3 + 新 3 + 重复旧 A 共 7 卡 | `e_round_two()` PASS（verdict PASS, cardsNow=7） | 拒绝（DUPLICATE_CARDS） |

证据：`checks/reds-before.json`（defectsReproduced=9/9）、`checks/reds-after.json`（0/9）。

## 3. 修复内容（补丁 + 后像）

### 3.1 基线窄补丁 `patches/DS3-R1-baseline-narrow.patch`（sha256 7e7a4bca11960ebb6f3acae35f4181c7ffc89cef1a79793a7faabd117bf67a14）

只改 6 个既有文件，保留旧断言与行尾：

- `tools/ds3r1/cases.py`
  - 逻辑轮身份：`_next_round(mode)` 生成 `scenario-mode-rNN`，先持久化 `plannedRound` 再任何设备输入；`case_id=<tag>-<scenario>-<mode>-rNN`。同一轮重发仍是同一 case id，`Device.send_blockers` 与 `StateStore.record_send` 保留并继续拒绝；暂停后 resume 复用同一 planned round（不换新 ID）。
  - `_send_mode` 把记录写入 `run_state["rounds"][roundId]`，`sends` 只保留首轮 legacy 视图（**不被后轮 mode 覆盖**）；记录含 roundId/scenario/roundIndex/caseId/baselineCards。
  - `_bind(tag, record)` 精确绑定本轮；`_require_round(roundId)` 做跨进程重放核对（caseId、prepareId 旧 nonce、sends.json 持久项、会话路径）。
  - `_run_binding` 新增 apkSha256/expectedApkSha256/roundId；`_screenshot(tag, round_id)` 截图绑定轮次；`_accept` 传 baselineCards/round_info；verdict 双键（roundId + 首轮 mode legacy）。
  - `FixtureLog.require_round(..., round_id)`：只接受本轮基线之后、不比发送更旧、mode 匹配且（若服务器记录）roundId 匹配的行；拒绝项留档。
- `tools/ds3r1/expectations.py`
  - `verify_round` 新增：重复卡内容必拒（不用 set 吞掉）、总卡数=旧卡+3、旧卡内容逐哈希保留、每卡仅自己的 FINAL、成功/大轮严格按 toolResult 文本与图片存在性逐 toolCallId 绑定（tool name、arguments.label/mode、id 唯一、每 id 恰一卡）、binding error / 缺 binding → 不 PASS、binding 轮次绑定。
  - 新增 `verify_disconnect_round`（见 3.3 契约）。
- `tools/ds3r1/session_probe.py`：解析真实存在的 `role="toolResult"` 消息（text 列表、imageCount、imageBytesApprox），只存派生元数据，不存图片 base64；bind_round 返回本轮 toolResults。
- `tools/ds3r1/layout.py`：卡片 `visible_text`（去图片渲染标记）与 `image_marker_count`，用于与 toolResult 文本逐字节比较。
- `tools/ds3r1/device.py`：`approve_visual` 增加 APK/轮次/额外绑定键校验（预校验 commit=False 时对比配置 APK，提交时要求本进程新核 APK）；`send` 记录 baselineCards；`resume_check` 把本进程新拉的 APK 设为 `installed_apk_verified`（否则 resume 后不可能再发送——这是恢复发送门的必要窄修正）。
- `tools/ds3r1/fakeworld.py`（仅测试用 SIMULATED world）：进程表/`/proc` 模拟、HOME 前台切换、每轮耗时不同的卡片、`toolResult` 消息、受控 fixture 派生元数据、故障注入（ps 失败/空、引擎进程泄漏、同 pid 重启、缺图片、never_finish、元数据缺失/错误/过旧）。

### 3.2 新增补丁 `patches/DS3-R1-lifecycle-additions.patch`（sha256 ae9ccda109b032e4d49a96adb3f6d165e54907d2d4e8446b0f9e5d9a7606eeea）

新增 8 文件：`tools/ds3r1/lifecycle_extra.py`（C/D/E 重写）、`cli_lifecycle.py`、`process_identity.py`、`fixtures/faux-server-r1.mjs` 及其 patch、`fixtures/CONTRACT-DISCONNECT.json`、`fixtures/FIXTURE-TYPES.json`、`device-config-r1.sample.json`。

- **Case C（断流 + 同会话后续成功轮）**：C3 要求 fixture 派生元数据 `deliberateDisconnect=true`、`responseEndsDone=false`、正数 responseBytes、64-hex responseSha256，含 body/request/response 字段即拒绝；C4 稳定观察（连续 3 次 dump 的卡片集合/page/stop 一致），超时必须 FAILED、不把末次快照降级成 settled；C5 截图暂停（绑定 APK/run/轮次/PNG sha）；C6 审批后重观察（页面摆动即失败）+ `verify_disconnect_round`；C7-C10 同会话 success 轮使用独立轮身份，严格 toolResult 绑定，旧断流卡逐哈希保留、id 不相交，C9 再次截图暂停；C11 证据（IME、含内存/进程/round 摘要）。
- **Case D（HOME/恢复）**：D5 在唯一输入（HOME keyevent）**紧邻之前**重新断言精确前台包（`assert_foreground`，非子串）；不符则 `GateBlocked` 且零输入。D6 回前台后要求稳定连续 dump、旧卡 hash/内容逐项保留、无重复、同一会话 path+sha256 未变。D7 截图暂停；D8 审批后重核同一会话/旧卡/截图绑定；D9 第二轮独立轮身份，D10 再截图暂停，D11 审批后严格判据+旧卡保留+新旧 toolId 不相交；D12 证据。
- **Case E（引擎进程身份 + 终态截图）**：
  - `_process_snapshot` 只消费 `ps -A -o PID,PPID,NAME,ARGS`（失败回退 `ps -A`），校验 exit/timeout/空输出；App 进程要求 argv[0]==精确包名 且 `/proc/<pid>/stat` 可读；引擎进程必须是 App 子进程、name∈{libnode.so,libnode,node}、argv 路径属于 `/data/data/<pkg>/` 或 `/data/app/<pkg>-*/lib/`，并读 `/proc/<pid>/stat` 校验父 pid 与 starttime；任意 node/libnode 子串不再算身份；ps 不可读 → **BLOCKED**。
  - E4：停止后要求页面文案 + **原引擎进程从进程表消失**；启动后要求新 pid 且新 starttime（同一 pid/starttime 复用即失败）；App pid 跨周期不变。超时/文案与进程不符 → FAILED；进程表不可读 → BLOCKED。
  - E5 第二轮独立轮身份、旧卡保留、id 不相交、进程仍为新身份；E6 终态截图暂停（绑定 APK/run/轮次/PNG sha，且截图时间晚于终态观察）；E7 审批后重核稳定终态、截图绑定、进程身份未在暂停期间变化；E8 证据。
  - **范围收窄（FACT）**：本 case 只证明已完成轮重启隔离与引擎进程身份，**不自动证明设备拒绝旧代迟到帧**；该具体项保持 UNKNOWN/OPEN，不得用宿主注入冒充设备真实迟到帧。
- **受控 faux 服务端**：`fixtures/faux-server-r1.mjs` 为 FINAL16 夹具源的派生副本（响应生成字节不变，只在 requests.jsonl 行追加 `deliberateDisconnect/responseEndsDone/responseTruncated`）。真实 Node 调用验证 10/10：interrupt 行 deliberateDisconnect=true、endsDone=false，success 行 false/true，responseBytes>0、sha256 64-hex，无 body/凭据；见 `checks/faux-metadata-check.json`。

## 4. 验证（FACT）

| 检查 | 命令/入口 | 结果 |
|---|---|---|
| 封存 37 negatives（未改 expected） | `python -B -m ds3r1.cli negatives` on work | **37/37 passed、realSubprocessCalls=0**（checks/negatives-37.json） |
| 红例 before/after | tests/repro_reds.py on sealed/ 与 work/ | 9/9 → 0/9（checks/reds-before.json、checks/reds-after.json） |
| 真实 CLI C/D/E 正向 + 暂停续跑 | `python -m ds3r1.cli_lifecycle case-c/d/e --fake-world …` 跨进程 | D PASS（2 次暂停）、E PASS（1 次）、C PASS（2 次）；模型发送 D=2/E=2/C=2；resume 不重发（world sends 序列 1,2,2 / 1,2 / 1,2,2）；见 checks/cli-suite.json |
| 真实 CLI 负向契约 | 同上（故障注入） | 未审批→PAUSED(3)、旧 sha→BLOCKED(4)、APK 变更→BLOCKED(4)、元数据缺失/错误→BLOCKED(4)、稳定超时→FAILED(1)、缺图→FAILED(1)、ps 不可读→BLOCKED(4)、进程泄漏→FAILED(1)、同 pid 重启→FAILED(1)；checks/cli-suite.json |
| 进程内契约反例 | 用真实 `_require_round`/`StateStore.record_send`/`Device.approve_visual`/`CaseD.d_background` | 持久轮重放 ok；错轮/旧 case id/旧 nonce 拒绝；同轮重复 record_send 拒绝；外来轮次截图审批拒绝；缺一张卡不 PASS；session 绑定 error 不 PASS；未执行的后继轮拒绝；HOME 前前台不符 → BLOCKED 且零输入（checks/cli-suite.json contract-in-process） |
| 补丁可复现 | `git -c core.autocrlf=false apply --check` → apply on fresh 37ae extraction，两次 | 全部 exit 0；后像与 work 逐文件哈希一致；两次树哈希相同（checks/patch-verification.json） |
| 受控 faux 元数据 | Node 真实启服务 + 3 次 loopback POST | 10/10（checks/faux-metadata-check.json） |

**FACT｜失败保留**：过程中出现的判据/注入缺陷都保留在 `checks/` 与 `logs/`：如旧 `_resolve_offscreen` 参数名冲突、completion 边界、fake world 固定卡片时长导致两轮同哈希、`require_round` 误认 mode key、resume 后 `installed_apk_verified` 未赋值等；最终脚本以修复后状态重跑全绿，没有删除失败项或改 expected。

## 5. 未决与边界（UNKNOWN / OPEN）

- **UNKNOWN｜设备执行**：C/D/E 从未在任何设备运行；设备退出码/原始 XML、PNG、会话文件、引擎进程 signal/writer 关闭/后代退出均缺；由 DS6 在冻结 APK 上取得。
- **UNKNOWN｜旧代迟到帧**：E 只证明已完成轮的重启隔离+进程身份；设备真实旧代迟到帧与拒绝证据没有取得，E 场景命名与结论已收窄（报告/OPEN-ITEMS/runbook 一致）。
- **UNKNOWN｜断流卡标签/图片**：归档真实 interrupt session 的 toolCall arguments 为 `{}`、无 toolResult/assistant final，故设备上三卡 label/mode 与图片存在性无协议保证；`fixtures/CONTRACT-DISCONNECT.json` 精确定义为 protocol-UNKNOWN（若出现图片则必须三卡齐全），不据此放宽终态/元数据/绑定硬门。
- **UNKNOWN｜同会话后续轮**：C 的后续 success 轮在宿主为严格 toolResult 绑定通过；设备上引擎是否写 toolResult、轮次 id 格式是否一致仍需 DS6 证据；缺证据时脚本 FAILED/BINDING_INCOMPLETE，不 PASS。
- **UNKNOWN｜subagent status.json**：本轮未运行 pi-subagents；整体 subagent 验收保持 OPEN，不适用场景须写原因。
- **UNKNOWN｜512K 语义 label 设备开销**：只作为待测风险交 DS6（UI dump 大小/耗时/大样本时间线）；无设备证据不归因 185 秒，也不截断产品内容。
- **FACT｜原始/脱敏类型**：`fixtures/FIXTURE-TYPES.json` 区分 RAW_ARCHIVED_READ_ONLY / CONTROLLED_FIXTURE_SOURCE / CONTROLLED_FIXTURE_METADATA / SIMULATED_RUN_LOG / REDACTED_PROJECTION_NOT_REPLAYABLE；本轮未产生可回放用户原始帧，未改产品脱敏策略。

## 6. 交付与清理

- 交付目录（耐久）：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R1b/`。原 `DS3-after-lead16-R1/` 目录已存在（空目录）且按任务“若存在用新后缀、不改原交付”改用本后缀；未覆盖任何封存。
- 内容：REPORT.md、INPUTS.json、CHANGED_FILES.json、OPERATIONS.jsonl、OPEN-ITEMS.json、DS6-RUNBOOK-R1.md、patches/、tests/、fixtures/、checks/、logs/、SHA256.json（不自包含，写后双读复核）。
- **FACT｜清理**：耐久归档并双读 SHA256 后，按已确认归属的绝对路径清理本任务 D 盘临时根；结果与空间变化记录在 `checks/cleanup.json`（若路径被占用/拒绝，则记录并停止，不换壳绕过）。

**FACT｜本 worker 不自行批准交付**：以上为证据与建议；设备关闭、旧代迟到帧裁定与最终接收由 leader/DS6 决定。
