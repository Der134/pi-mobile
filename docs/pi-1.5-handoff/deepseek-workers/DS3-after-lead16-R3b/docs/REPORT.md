# DS3-after-lead16-R3 交付报告：真实两请求合同、恢复/进展门与响应验收门

**FACT｜结论**：本轮按 leader 对 DS3-R2 的复审（`D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/REVIEW.md`）
只修测试工具与证据门，不重做产品功能、不操作设备、不另派 worker。核心修复：① 受控 faux 的
逐 HTTP 请求序号与真实服务一致，工具请求与 follow-up 是两次不同请求，验证器按现有 roundId/
caseId/sentAtMs、首行 index+serial 与**会话真实 toolCallIds** 绑定，不再要求两行 serial 相等；
② K3 在现有有界等待内等本轮 follow-up 真正到达，缺失即超时非通过；③ CLI 恢复测试断言
driver/resume 的指定持久化边界与 PAUSED 状态，并补“sends 已持久化、round 未保存”的更早
领养断点；④ faux 元数据/等价检查改为以**客户端实际收到的字节**为准，并带显式故障门。
全门在**新 D 任务根从封存输入重建**后通过（8/8 门 exit0，语义门全真）：37/37 负例、
14/14 R1b 红例（6 defect 复现）、20/20 R3 目标门、CLI **78/78**（原 41/41 历史检查全保留 +
37/37 新检查）、faux 元数据 **46/46**、等价 **17/17**（10 对客户端字节对）、真实 Node 两请求
合同 **10 组 / 18 条断言**（9 条客户端收到断言 + 9 条红/绿/负期望）。**产品字节 0 改动；
本 worker 不改 assetVersion；这不是设备 PASS。**

**R3b 修订（2026-11-06，窄范围）**：按 leader 复审的 P3 建议只改证据机制/覆盖/计数口径，
不改任何测试判据、不重做产品/设备：P3-01 归档 runB 树摘要与封存后记录并如实标注 runA 为
staging 快照；P3-05 seal 门缺失 manifest 时改为 `manifestMissing=true/pass=false`，仅
`--allow-unsealed` 的显式 staging 运行可继续；P3-06 增加 driver 故障/foreign-tag 失败模式
负例与旧弱门/新字节门同样本对照；P3-02/P3-03/P3-04 修正计数与摘要口径、r1b 摘要方法与清理
记录指向。详见第 8 节。

## 0. 模型、环境与能力

- **FACT**：实际执行环境经 `Run-DS3.cmd`→官方 `Use-ProjectTemp.cmd` 进入；
  `Verify-Environment.py` PASS：TEMP/TMP/TMPDIR=`D:/PiAndroidTemp/temp`、
  `PI_ANDROID_WORKSPACE_ROOT=D:/PiAndroidTemp/workspaces`，Python/Node/PowerShell 子进程
  临时落点一致；任务根 `D:/PiAndroidTemp/workspaces/DS3-r3-20261106-1244-05269849`（唯一）。
  工具版本：Python 3.14.7、Node 24.21.0、git 2.55.0。
- **UNKNOWN**：会话入口未显示运行模型 id 与思考档位，故模型/档位记 UNKNOWN，不虚构 high；
  具备本地文件、终端与子进程能力（本轮实际使用），无设备操作。
- **FACT**：未读用户 auth.json/真实凭证、未付费、未提交/发布、未写共享 App；全部为宿主
  SIMULATED/受控证据。

## 1. 输入与身份（FACT）

| 输入 | 证据 | 结果 |
|---|---|---|
| 37ae 封存脚本基线 | `checks/input-rebuild-setup.json`；run A `inputs.zip37` | `candidate-script-source.zip` sha256=`37aeed0d…`、43 成员、CRC/成员安全通过 |
| R2 交付（397 列明文件） | `checks/input-rebuild-setup.json` | 清单 sha256=`17b33133…`、397 列明成员逐哈希匹配、清单自身不自含（实际 398 文件） |
| R2 双补丁 | 同上 | `DS3-R2-baseline-narrow.patch`=`9b5ab0e2…`；`DS3-R2-lifecycle-additions.patch`=`a167672a…`；check/apply 全 0 |
| R2 精确后像 | run A `inputs.r2PostImageTree` | 51 文件、treeSha256=`778abdd6…`；新解包+双补丁逐文件一致 |
| leader 目录小修 | dispatch `CORRECTION.json`/`DS3-repro-owned-directory.patch` | 补丁 sha=`e3ce813a…`；apply 后 `repro_r2.py`= `a35a7f5b…`（后像匹配） |
| R1b 红侧树 | run A `inputs.r1bTree`；`checks/r1b-rebuild.json` | 37ae+两 R1b 补丁 → 51 文件、treeSha256=`69ffb03a…` |
| FINAL16 脱敏夹具 | `checks/fixture-source-hashes.json` | faux-server `0ea05fed…`、probe `4059744c…`、image `3778b71d…`(46,259B)、settings/engine_args/owner 逐哈希 |
| R3 工具补丁 | `checks/post-image-r3.json` | `patches/DS3-R3-request-contract.patch` sha=`198e4a00…`；4 个原工具文件；check/apply 后 51 文件、treeSha256=`c46e7190…` |

**FACT｜链**：封存 37ae →R2 两补丁→ R2 后像 →R3 工具补丁→ R3 后像；R1b 链单独重建用于
红例。**没有**复用/覆盖任何封存或 R2 交付字节。

## 2. 本轮修复

### 2.1 P1：真实逐请求序号 + 本轮 toolCallIds 合同（原工具代码修复，单列补丁）

`patches/DS3-R3-request-contract.patch`（基线=R2 后像；只改 4 个文件）：

- **`tools/ds3r1/expectations.py`**（`verify_tool_started_truncation`）：followup 绑定改为
  **两次不同请求**：`tool_request.serial == bound.serial`、`followup.serial == bound.serial + 1`、
  index 紧邻；新增 `request-row-modes`、`request-row-order`（tool 行 followup=false /
  followup 行 true）、`followup-after-tool-request`（append 次序 + 相对 sentAtMs 的时间边界）、
  `followup-toolIds-match-round`（followup 行 toolIds 必须等于该 round 会话真实三 toolCallId）。
  不再允许同 serial，也不放松为任意后续行；缺 follow-up 仍是明确拒绝。
- **`tools/ds3r1/lifecycle_extra.py`**：新增 `_await_round_fixture_rows`（有界等待，默认
  `fixtureFollowupSeconds=120s`，每轮做一次真实观测），K3 用它等 follow-up 行；超时给出
  “missing follow-up is a timeout, never a pass”的 BLOCKED；K3 增核两请求 serial 连续、index
  紧邻、时间次序、toolIds 三唯一 ID，并把等待历史/序号写入 `run_state.fixtureWait`。
- **`tools/ds3r1/fakeworld.py`**：请求序号改为**逐请求递增**（`request_serial`），首请求与
  follow-up 拿相邻 serial；follow-up 行在工具结果出现后经**有界延迟**（默认 40ms，可配）才追加，
  并携带真实 `toolIds`/`messageCount`/`at`；不再复用同 serial 掩盖冲突。附测试用显式故障注入：
  `omit_followup_row`、`followup_serial_skip`、`late_old_row`、`hold_send_effect`。
- **`tools/ds3r1/cases.py`**：新增 `_persisted_send_session`，`_resume_verify` 在 run-state
  无 session 时使用**本轮唯一未完成 persisted send（sends.json）绑定的会话**做恢复身份检查；
  这样“Device.send 已持久化 sends.json、round 记录/phase 未提交”的更早断点能真正进入领养分支
  （`gate=adopted-from-persisted-send`），而不是被空会话门拦死或重发。

### 2.2 P2：恢复与进展门

- **`tests/phase_crash_driver.py`**：两种具名边界——`committed`（完整 send phase 返回后退出）与
  `held`（`Device.send` 已写 sends.json，但 send-effect 窗口内未确认，`_send_mode` 在 round
  记录/phase 提交前退出）。driver 必须输出 `DRIVER-STOPPED-AFTER-SEND` + roundId/caseId/
  phaseIndex/sendsPersisted/roundsPersisted 身份一致；不一致 driver 自身非 0。
- **`tests/run_cli_suite_r2.py`**：resume 必须到达**指定** `PAUSED_FOR_VISUAL_REVIEW`（exit 3、
  phaseIndex=6、pendingVisual.tag=`D-resumed-terminal`、绑定 round=`case-d-success-r01`），
  且 round 恢复 gate 分别等于 `allowed` / `adopted-from-persisted-send`；之后逐次批准到最终
  PASS；每个边界恢复的 r01 只发送一次。旧 4 项历史检查原样保留。FakeWorld 的 `held` 故障注入
  让 UI 在窗口内保持 idle（composer 清空、无 stop、无运行卡），resume 仍可重新核验。
- **`tests/repro_r2.py` 同阶段用例**：不再吞任意 `execute()` 异常后只凭发送数报绿；必须
  `caught is None`、sends 恰 1、rounds 仅 r01、status=PAUSED/exit3、phaseIndex=6、
  pending tag/round 精确匹配。真实观测结果见 run A `checks/repro-r3.json`。

### 2.3 响应/meta/等价门

- **`tests/faux-metadata-check.mjs`**：5 次真实 loopback 请求，逐请求按**客户端收到的
  `arrayBuffer`** 断言 status=200、实际字节长度、实际 SHA256、实际 SSE `[DONE]`/截断状态，并与
  服务端行逐行对应（serial 逐请求 +1、mode/followup 一致）；保留“仅派生元数据/无正文/无凭证”。
  显式故障门：HTTP500、错字节长度、错 SHA、错结束标志、错序、缺行各必须被同一验证器拒绝。
  服务端在发送**前**写日志，因此日志本身从不被当作客户端已收到证据。
- **`tests/faux-equivalence-check.mjs`**：FINAL16 原服务端（D 副本，哈希核验）与派生服务端各跑
  **两轮**真实 loopback；10 对（5 模式×followup）以客户端实际字节比较：两边都 200、长度/SHA/
  结束标志一致；耐久 JSON 逐对记录 status/bytes/SHA256/结束标志，不落正文。故障门：两边同 500、
  单侧错正文/hash、缺一对均被拒绝。
- **`tests/real_request_contract.py`**（新）：起真实 Node faux 服务端，发工具请求 + follow-up
  两次真实 HTTP 请求，取服务端派生元数据喂入**真实**验证器：R2 后像树错误拒绝真样本且把旧
  同 serial 形状当 PASS（缺陷复现），R3 树 PASS 真样本并拒绝旧同 serial/错轮/迟到旧行/反序/
  缺 follow-up/错 toolIds。
- **`tests/build_fixtures.py`**：在 D 副本内从固定输入生成 `work/fixtures`（派生服务端 + 原件
  字节副本），并加静态不变量：日志行之前只有 mode 正则与 interrupt-tools 截断注入两处差异，
  原五模式响应生成代码不变（动态字节一致由等价检查证明）。

### 2.4 保留的 leader 目录小修

`tests/repro_r2.py` 保持 leader 后像（显式路径 + 原子唯一 `TemporaryDirectory`，只清理自有
子目录，旧硬编码根完全移除）。本轮隔离核验见 `checks/repro-isolation-check.json`：源码对旧根
路径 0 引用、旧根不存在、相邻哨兵字节前后一致、运行后无残留 `same-phase-*` 子目录、输出父目录
在本轮 workspace 下。

## 3. 红→绿记录（FACT，全部为宿主/受控状态调用）

| 目标门 | 旧观察（R2/旧测试） | R3 观察（同一判据） |
|---|---|---|
| 真实 Node 两请求元数据 → `verify_tool_started_truncation` | R2 验证器拒绝真样本（唯一失败 `followup-row-bound-to-round`，serial 3/4≠相等）；旧同 serial(3/3) 形状被 PASS | R3 PASS 真样本；同 serial 旧形状/错轮/迟到旧行/反序/缺 followup/错 toolIds → `DISCONNECT_INCOMPLETE` 等拒绝 |
| K3 发送后立即读两行 | FakeWorld 同 serial 两行即刻存在，掩盖真实时序 | FakeWorld 逐请求 serial + 有界延迟；K3 有界等待（实测 waitedPolls≥1、到达差 ≥200ms），缺行/错 serial/迟到旧行 → BLOCKED |
| CLI 恢复 | 只断言发送数/轮 ID，任意错误后 sends=1 仍算绿；只覆盖完整 send phase 返回后的边界 | 两种边界（round 已持久化 / sends 已持久化-round 未保存）均到指定 PAUSED(phase6,tag) 且最终 PASS；round gate 分别为 `allowed`/`adopted-from-persisted-send`；r01 恰一次发送 |
| 同阶段恢复反例 | 捕获任意 execute 异常后凭 sends 判绿 | 指定 PAUSED 状态/phase/pending 绑定；异常或无进展即失败 |
| faux 元数据 | 5 次 status 均 200 但未断言客户端 status/hash/结束标志；只比较服务端预写 flags 与 hash 形状 | **46/46**：逐请求客户端 status/字节/SHA/结束标志与行一致；6 个显式故障全部被拒；另 1 项旧弱门/新门同样本对照 |
| faux 等价 | 只比较两边 status/text；两边同 500 也满足；耐久 JSON 仅 10 布尔 | **17/17**：两边 200 + 客户端字节一致 + 10 对耐久记录；同 500/单侧错正文/错结束/缺对全部被拒；另 1 项旧弱门（两边同 500）被新门拒绝的同样本对照 |
| 错误放反例 | （R2 误接受同 serial 样本） | 保留为 `TOOL-STARTED-OLD-SAME-SERIAL-MISPLACED` 反例，同一判据下被拒；真实注入与显式故障分标，异常不算通过 |

**FACT｜异常≠通过**：新增门均区分“目标状态拒绝”与“任意异常”；`repro_r2.py` 的
`_verdict_test` 明确把异常记为不满足；Node 检查的负数门是显式故障注入并记录失败检查名。

## 4. 完整重跑与数量（FACT）

**重跑入口**：`python -B tests/run_all_r3.py`（在交付目录执行；写入新的唯一 D 任务根）。
它先校验交付自身 `SHA256.json`，再重建 R3/R2-pristine/R1b 三棵树、跑全门、按语义聚合一个
退出码。可用 `--base <新的 D workspace 子目录>` 指定根。

| 门 | 入口 | R3 结果 |
|---|---|---|
| 重建三树 | `run_all_r3.py`（37ae→R2→R3；37ae→R1b） | 三树逐文件哈希匹配；后像 R3=`c46e7190…`、R2=`778abdd6…`、R1b=`69ffb03a…` |
| R1b 红例 | `tests/repro_r2.py --kind r1b` | **14/14**，6 defect 复现（历史一致） |
| R3 目标门 | `tests/repro_r2.py --kind r2` | **20/20**，0 defect（R2 历史 16 + 4 个请求合同反例） |
| 封存 37 负例 | `tests/run_negatives.py` | **37/37**、realSubprocessCalls=0（历史数量不变） |
| 跨进程 CLI | `tests/run_cli_suite_r2.py` | **78/78** = 原 **41/41** + 新增 **37/37**（含 driver 故障/foreign-tag 失败模式负例） |
| 真实两请求合同 | `tests/real_request_contract.py` | 10 组 / 18 条断言全真 |
| faux 元数据 | `node tests/faux-metadata-check.mjs <新目录>` | **46/46**（原 9 项语义被更强客户端检查涵盖，6 显式故障门 + 1 旧弱门/新门同样本对照） |
| faux 等价 | `node tests/faux-equivalence-check.mjs <新目录>` | **17/17**、10 对客户端字节对、两轮一致（原 10 对保留；含 4 故障门 + 1 旧弱门同样本对照） |
| 目录隔离 | `checks/repro-isolation-check.json` | 哨兵不变、无残留子目录、旧根 0 引用 |

**FACT｜原数量不改**：37 负例、41 CLI、9 元数据、10 等价对的历史数字在
`checks/FINAL-CHECKS.json.historicalR2Counts` 单列且全部维持；新门新增数量另列
（`newR3Counts`）。**未跑项单列**：设备层、真实人工目视、真实进程被杀、真实旧代晚帧、
512K 语义 label、subagent status.json、Android 模拟器 host transport——见
`checks/FINAL-CHECKS.json.notRun`，不并入绿例。

**FACT｜本次最终重跑**：run A 从交付目录执行，base
`D:/PiAndroidTemp/workspaces/DS3-r3-replay-20261106-130836-7e7f34a2`，8/8 门 exit0、
语义门全真（`allPassed=true`）；其证据已复制进本交付 `checks/`、`logs/` 与
`OPERATIONS.jsonl`。交付 `SHA256.json` 生成后另做封存后重跑（见
`checks/SEAL-VERIFY-FINAL.json`）。

## 5. C 阶段范围与命名（如实，不改原 expected）

- **FACT**：`case-c-tools` 的 `interrupt-tools` 只是“三个工具成功结束（FINAL+图）之后，
  follow-up 响应被截断”的**已完成工具子场景**；它不能关闭 early、也不能证明“工具运行中取消”
  或“旧代晚帧已通过”。
- **FACT**：`case-c`（early）按原判据**永不 PASS**，只返回 `OPEN_EARLY_TRUNCATION`；原
  `tool_started`/`image_kept`/`cancel_recovery` 三项保持 **OPEN**。
- **FACT**：设备层、真实人工目视、真实进程被杀/晚帧均未取得，保持 UNKNOWN；不得用本轮
  host 绿例替代。runbook 中 host 模拟 transport 一律标 **SIMULATED**；将来若真实 Android
  模拟器实测另列“Android 模拟器”，不把全部一律称 SIMULATED 或冒充实体设备。
- **FACT**：ABC 唯一卡/图/参数/toolResult/终态、后续轮旧卡保留与 id 不相交等原硬门全部保留；
  R3 只新增请求合同/等待/恢复进展/响应字节门，未改 expected 语义。

## 6. 未决（UNKNOWN / OPEN，不自行关闭）

- **UNKNOWN｜设备 C/D/E 两阶段**：无任何设备命令；真实退出码、XML、PNG、会话、进程证据仍缺。
- **OPEN｜early 阶段的 tool_started/image_kept/cancel_recovery**：维持 OPEN，等待设备真实采集或
  leader 裁定。
- **UNKNOWN｜真实设备 follow-up 时序**：本轮的等待上界与延迟是受控模拟；真实设备上工具执行
  1.2/1.6/2.0s 后才发 follow-up 的形态未在本轮实测（旧 C3 夹具源有 1.2/1.6/2.0s 记录，但不在
  本轮设备证据内）。
- **UNKNOWN｜真实进程被杀**：两种边界均为“构造的跨进程边界模拟”，不是真实 kill。
- **UNKNOWN｜真实人工目视**：host `--approve-visual` 是协议模拟；真实目视由 DS6。
- **UNKNOWN｜512K 语义 label、subagent status.json、旧代晚帧**：交 DS6/leader。
- **ASSUMPTION**：宿主机 loopback/子进程时序在本轮机器上稳定（已用有界等待＋超时非通过处理，
  被证伪只会使相应门 BLOCKED，不会误 PASS）。

## 7. 交付、边界与清理

- 交付目录（新，R3b 窄修订）：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3b/`；
  前身 `DS3-after-lead16-R3/` 已封存且**未覆盖**。
- 产品字节：**FACT｜0 改动**；无 `app/lib`、无 APK/assetVersion 变更；未提交/发布；未写共享
  App。DS5 可继续不依赖本脚本的源集成；DS6 仍需等脚本与最终包经 leader 接收；设备层、真实
  目视、512K、subagent status.json 仍 UNKNOWN。
- 清理：证据复制进交付并双读后，按精确解析路径删除本轮 D 任务根与 replay base；记录在
  **`checks/SEAL-VERIFY-FINAL.json` 的 `cleanup` 字段**（该文件为 manifest 排除的封存后记录；
  原 `checks/cleanup.json` 已在封存后合并进该字段以保持 manifest 闭合）。被自动审批拒绝即停，
  不改壳/改名绕过。
- **UNKNOWN**：最终全门设备验收与正式发布仍待对应证据；本 worker 不自行批准交付。

**INFERENCE｜复盘（供 leader，不改长期记忆）**：① 模拟数据必须与真实服务采用同一请求身份
语义（逐请求 serial），否则测试会在“同 serial”上自洽而掩盖真实拒真；② 测试成功必须验证
出口与进展（指定 PAUSED/phase/身份），不能只看副作用没增加；③ 响应验收必须取客户端实际
字节，服务端预写日志不能证明客户端收到。对应规则可由 leader 决定是否升级到 AGENTS。

## 8. R3b 窄修订逐项（对应 leader P3 建议）

**FACT｜范围**：只改证据机制/覆盖/计数口径与文档；未改任何目标门判据、未改 expected 语义、
未改产品字节。新交付目录 `DS3-after-lead16-R3b/`，封面 R3 保持封存不变。

| 建议 | 处理 | 证据位置 | 关闭判据 |
|---|---|---|---|
| P3-01 runA 哈希不可复算闭环 | ① `checks/FINAL-CHECKS.json` 显式标注为 runA staging 快照：`delivery.seal.mode="staging"`、`manifestMissing=true`、`patchRegeneratedAfterRunA=true`，并附 runA 步骤时间戳与补丁 mtime 时间线（补丁重生成晚于 runA 最后一步）；② 封存后重跑记录写入 `checks/SEAL-VERIFY-FINAL.json`：`runBSealed.testsTreeSha256`/`patchesTreeSha256`（由最终交付测试/补丁树复算）与完整门结果；③ 不“凑”任何哈希 | `checks/FINAL-CHECKS.json`、`checks/SEAL-VERIFY-FINAL.json`（manifest 排除） | 最终补丁复算的 `patchesTreeSha256` 出现在封存后记录中，且 runA 标注 + runB 记录同时存在 |
| P3-05 seal 门语义 | `run_all_r3.py`：缺 manifest → `manifestMissing=true`、`pass=false`；仅显式 `--allow-unsealed` 的 staging 运行可继续，semantic 键改名 `delivery-seal-present-or-staging`；`delivery.sealPolicy` 记录策略；无 flag 缺清单运行直接非 0 退出 | `tests/run_all_r3.py`、`checks/FINAL-CHECKS-STAGING-UNSEALED.json`、`checks/SEAL-VERIFY-FINAL.json.sealPolicyProbe` | 缺清单运行在 FINAL-CHECKS 中显示 `pass=false`/`manifestMissing=true` 且有显式 staging 标记；无 flag 时硬拒 |
| P3-06 失败模式负例 | ① driver 增测试专用故障 `wrong_marker`/`early_exit`；新增 `neg-gate-driver-failure-modes`：断言 `driver-marker`/`driver-exit-zero` 门失败且该 phase-crash 门整体不可 PASS；② 新增 `neg-gate-resume-foreign-tag`：复放 leader 原 FOREIGN-RUN 反例并归档为 `checks/leader-foreign-run-sample.json`（旧四项检查全过 vs 新 PAUSED 门拒绝）；③ 元数据/等价各加“旧弱门 PASS、新客户端字节门拒绝”的同样本对照（`weakGateComparison`） | `checks/cli-suite-r3.json`、`checks/leader-foreign-run-sample.json`、`checks/metadata/run1/metadata-check.json`、`checks/equivalence/run1/equivalence.json` | 负例落盘且如预期失败；旧门/新门在同一 JSON 中分列 |
| P3-02 真实合同计数口径 | `run_all_r3.py` 改记 `realRequestChecks={groups:10, assertions:18}`；REPORT/TESTS-README 同步为“10 组 / 18 条断言（9 客户端 + 9 红/绿/负）” | `FINAL-CHECKS.json.newR3Counts.realRequestChecks`、本文第 0 节、docs/TESTS-README.md | 计数为组/断言结构，不再单写一个易误读的 18/18 |
| P3-03 r1b 摘要方法 | `INPUTS.json.r1bDelivery` 分列 `reportedTreeSha256=0629addad…`（R1b 交付自述方法）与 `recomputedTreeSha256=69ffb03a…`（本交付 `tree_digest` 方法：per-file sha dict 的 json 排序后 sha256），并给方法标签；不再用两个无方法标签的“同一树摘要” | `INPUTS.json`、`checks/FINAL-CHECKS.json.inputs.r1bTree.method` | 同一树摘要必带方法；两值分列且可复算 |
| P3-04 清理记录指向 | REPORT 清理条目改指 `checks/SEAL-VERIFY-FINAL.json` 的 `cleanup` 字段（原 loose `checks/cleanup.json` 已在 R3 封存后合并；R3b 直接在 seal 记录中写） | `docs/REPORT.md`、`checks/SEAL-VERIFY-FINAL.json.cleanup` | 不再指向不存在的 `checks/cleanup.json` |

**FACT｜重跑**：R3b 先以 `--allow-unsealed` 跑一次 staging 全量（产出 staging 证据和
P3-05 的 `pass=false/manifestMissing=true` 记录），随后封存并做一次封存后全量重跑；两次均
8/8 门 exit0、语义门全真，`cli-suite` 因新增负例从 71 增至 **78** 项（原 41 历史检查不变，
新增 37，其中 7 项为 driver/foreign-tag 失败模式负例检查）。
旧弱门对照样本的旧/new 结果分别在 `weakGateComparison.oldWeakGate`/`newClientGate`。

