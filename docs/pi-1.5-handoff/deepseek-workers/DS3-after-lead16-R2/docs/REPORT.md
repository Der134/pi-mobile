# DS3-after-lead16-R2 交付报告：截断阶段、同阶段恢复、超时/进程/截图门返工

**FACT｜结论**：本轮按 leader 对 R1b 的接收审查（ds-r1-receipt-2026-11-06/REVIEW.md）返工：先重建 R1b 的 51 文件精确后像并运行 leader 的 repro-ds3-r1b.py，复现“断流未知仍 PASS”和“旧 PID 已非 App 子进程仍 stopped/started”两个红例；另从 REVIEW 列出的源码漏洞补齐同阶段恢复重发、超时后接受、C4/_reobserve 层级、E7 只核 PID 四项反例。修复后同一目标门全部拒绝，37/37 sealed negatives、41/41 跨进程 CLI 检查、9/9 faux 元数据与 10/10 原/派生响应字节一致性通过。**本任务不操作设备**：全部为宿主 SIMULATED 证据，不能当设备 PASS；原 running/binding 与重复卡旧例确已拒绝，未误报为仍假通过。

## 0. 模型、环境与能力

- **FACT**：会话暴露运行模型 `deepseek-v4.1-flash`；思考开关/档位 **UNKNOWN**（入口无档位显示，未虚构 high）。
- **FACT**：入口 `D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/Run-DS3.cmd`（内部 Use-ProjectTemp.cmd）；Verify-Environment.py PASS（TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，workspaceRoot=D:/PiAndroidTemp/workspaces，Python/Node/PowerShell 子进程落点一致）；任务根 `D:/PiAndroidTemp/workspaces/DS3-r2-20261106-1055`（本轮新建独占）。未读用户凭证、未付费、未提交/发布、未操作设备。

## 1. 输入与基线（FACT）

| 输入 | 证据 | 结果 |
|---|---|---|
| 37ae 封存脚本基线 | checks/rebuild-r1b.json、checks/patch-verification.json | 43 成员、sha256=37aeed0d…；全新解包与封存清单逐字节一致 |
| R1b 交付双补丁后像 | checks/rebuild-r1b.json | 51/51 文件、每步 check/apply/hash、与 R1b post-image.json 全部匹配（treeSha256=69ffb03a…） |
| leader repro | checks/leader-repro-r1b.log | 在 R1b 上复现 `DISCONNECT_UNKNOWN_TO_PASS` 与 `E_CYCLE_OLD_PID_STILL_ALIVE`（旧 PID 200 已 ppid=1，仍返回 stopped/started） |
| FINAL16 脱敏夹具 | checks/fixture-source-hashes.json | faux-server 0ea05fed…、probe 4059744c…、image 3778b71d…（46,259 B）、settings 5e149f04…、engine_args 2eacd550…、owner 19379b01… |
| 双仓状态 | INPUTS.json | 根仓/pipocket HEAD 与 dirty 数见文件；只读未触碰 |

## 2. 本轮判据修复（补丁 + 后像）

### 2.1 基线窄补丁 `patches/DS3-R2-baseline-narrow.patch`（6 个既有文件）

- **`cases.py`**
  - `_send_mode`：把逻辑轮绑定到 phase 并写 `phaseRounds[phaseIndex]` **先于任何设备输入**；恢复时先查本阶段既有 round 记录，再查 `sends.json` 持久项并“领养”它（`_round_row_from_persisted`），**绝不再分配 r03/重发**；同一轮防重放、prepare nonce、会话绑定、APK、run 身份全部保留。
  - `_terminal`：超时**必抛异常**，不再把末次快照交给 `_accept`；错误信息附带只作诊断的 `verify_round` 状态（如 OLD_CARDS_ONLY），旧负例的目标原因仍可核，但任何诊断状态都不能通过。
  - `_screenshot(tag, round_id, extra_binding)` + `_pre_approve_check(pending)` 钩子：截图绑定卡片哈希/数量/图片数；提交审批前重新快照当前页面，页面/卡片集合变化即 BLOCKED。
  - `FixtureLog.require_round` 支持 followup 过滤与 interrupt-tools 模式。
- **`device.py`**：审批额外键中，页面状态键由用例钩子对活页面复核（run 身份键仍严格比较）；安装 APK 仅在提交阶段要求本进程新核。
- **`expectations.py`**：拆成两个阶段验证器：
  - `verify_early_truncation`：**永不 PASS**，返回 `OPEN_EARLY_TRUNCATION`；缺 label/图片/空 arguments 只记 OPEN；错非空 arguments 直接拒绝；缺图在该目标门即失败；tool-started/image-kept/cancel-recovery 明确列为 OPEN。
  - `verify_tool_started_truncation`：唯一可 PASS 的断流阶段。要求三卡 label ABC、mode interrupt-tools、权威 success 终态、各自 FINAL、三卡均有图、无 assistant final；每个 toolCallId 恰一卡、参数 label/mode 精确、三条 toolResult 文本/图片精确绑定；follow-up 行 deliberateDisconnect=true/responseEndsDone=false 且工具请求行 responseEndsDone=true、两行按序绑定本轮；稳定连续观测；旧卡保留、重复卡拒绝。
- **`session_probe.py` / `layout.py`**：保留上一轮 toolResult/可见文本能力。
- **`fakeworld.py`（测试用 SIMULATED world）**：新增 interrupt-tools 阶段（工具请求完成→卡片 FINAL+图；follow-up 截断→无 assistant final；fixture 两行元数据）、显式 watch PID 的 ps/proc 模拟、行尾与卡片轮次差异。

### 2.2 新增补丁 `patches/DS3-R2-lifecycle-additions.patch`（8 个新文件）

- **CaseC（early，阶段一）**：仅采集窄运输截断观察；C3 绑定单行元数据并拒绝 follow-up 行/正文；C4 连续稳定；C5 截图暂停（绑定卡片状态）；C6 审批后重观察 + `verify_early_truncation`，**返回 OPEN_EARLY_TRUNCATION 非通过 exit(1)**，证据列出 openItems。
- **CaseCTools（tool_started，阶段二）**：K3 绑定工具请求行+follow-up 行（派生元数据、无正文）；K4 稳定终态；K5 截图暂停；K6 审批后重观察 + `verify_tool_started_truncation`（完整原 expected，可 PASS）；K7-K10 同会话后续 success 轮：独立轮身份、严格 toolResult 绑定、旧断流卡逐哈希保留、id 不相交、K9 再次截图暂停；K11 证据。
- **CaseD**：D7/D10 截图改绑卡片状态；D8/D11 审批后连续稳定观测并核对旧卡/会话/截图绑定；D9 新轮仍在同阶段恢复语义下复用；D11 不再单快照接受。
- **CaseE**：停止以旧 PID 的显式 `ps+/proc` 查询判定（reparented 到 PID1 仍活 → FAILED；ps 不可读 → BLOCKED）；重启要求 pid+startTime 新身份；E7 审批后连续稳定观测并比较 **pid+startTime+argv0**（同 PID 但 startTime/argv 变化 = 不同进程 → 拒绝），App pid 跨暂停不变。
- **process_identity.py**：保留完整 ps 表（行数/sha256/pid,pid,ppid,name，候选与 watch 行保留 argv），watch_pids 逐个查 ps 行与 `/proc/<pid>/stat`、`cmdline`；不再只按“App 子进程”过滤后宣布停止。
- **受控 faux 服务端** `fixtures/faux-server-r2.mjs`：FINAL16 夹具源派生（原五模式响应字节 10/10 与原件一致），新增 interrupt-tools 阶段元数据：工具请求行正常结束，follow-up 行 deliberateDisconnect=true/endsDone=false。

## 3. 红→绿记录（FACT）

| 目标门 | R1b 观察（复现） | R2 观察（拒绝原因） |
|---|---|---|
| 断流未知转 PASS（leader） | 无 label/图、错 arguments、空 toolResults → PASS | DISCONNECT_BINDING（参数/内容/绑定），非通过 |
| 空 arguments/无图断流 | PASS（旧判据允许 UNKNOWN） | OPEN_EARLY_TRUNCATION + 缺图/OPEN 记录，非通过 exit1 |
| 旧 PID reparent 到 PID1 仍活（leader） | e_cycle 返回 stopped/started | DeviceError：old engine PID 仍 alive（reparented=True） |
| 同阶段“sent 后、phaseIndex 未推进”恢复 | 分配新轮 r02 并再发一次（2 sends） | 领养 persisted send，总发送=1，rounds 仅 r01 |
| _terminal 超时后接受 | terminalTimeouts 存在仍经 _resolve/_accept 通过 | 超时即抛错，末次快照永不接受 |
| C4 stable.cardHashes 与 _reobserve 层级不一致 | 暂停后换另一组三卡仍被接受 | 统一读取层级 + 卡片哈希/数量/图片数比较，拒绝 |
| E7 同 PID 但 startTime/argv 变化 | 只比 PID → 通过 | 全身份（pid+startTime+argv0）比较 → 拒绝 |
| 截图后换卡、同 sha 批准不同状态 | 可继续 | pre-approve 活页面复核 → BLOCKED，无进度 |
| 缺图在断流目标门 | 由后续成功轮缺图失败冒充 | tool-started 目标门直接 MISSING_IMAGE；early 门也记缺图失败 |

证据：checks/leader-repro-r1b.log、checks/reds-before-r2.json（R1b：6 项 defect 复现，14/14 命中期望；另 6 项旧判据以目标状态拒绝，无任意异常）、checks/reds-after-r2.json（R2：16/16，0 defect）。

## 4. 验证（FACT）

| 检查 | 入口 | 结果 |
|---|---|---|
| sealed 37 negatives（未改 expected） | `python -B -m ds3r1.cli negatives` on work | **37/37、realSubprocessCalls=0**（checks/negatives-37.json） |
| 真实 CLI 跨进程正向/暂停续跑/负向 | `python -B tests/run_cli_suite_r2.py` | **41/41**：case-c early 非通过 OPEN、case-c-tools PASS（2 暂停）、case-d PASS（2 暂停，sends 1→2→2）、case-e PASS（1 暂停，旧 PID 死、新身份、E7 后身份不变）、swap-sha BLOCKED、E7 同 PID 换 startTime→FAILED、缺图→FAILED、元数据缺失→BLOCKED、阶段崩溃恢复 1 次发送（checks/cli-suite-r2.json） |
| 受控 faux 元数据（真实 Node 链） | `node tests/faux-metadata-check.mjs` | 9/9：early/tool-started 两阶段元数据正确、无正文/凭据（checks/faux-metadata-check.json） |
| 原/派生响应字节一致性 | `node tests/faux-equivalence-check.mjs` | 10/10 请求（5 模式 × followup）字节一致（checks/faux-equivalence/equivalence.json） |
| 补丁可复现 | fresh 37ae 解包 → check/apply 两补丁，两次 | exit 全 0；后像与 work 逐文件一致；两次树哈希相同（checks/patch-verification.json） |
| 后像 | checks/post-image-r2.json | 51 文件逐哈希 + treeSha256 |

**FACT｜人工目视边界**：宿主测试中的 `--approve-visual` 是**协议模拟**（按 PNG sha 走流程），不声称真实人工目视；真实目视仍由 DS6 按 runbook 执行并保留原图与哈希。

## 5. 未决（UNKNOWN / OPEN，不自行关闭）

- **UNKNOWN｜设备 C/D/E 两阶段**：从未在设备运行；设备退出码、原始 XML、PNG、会话、进程证据均缺，由 DS6 在冻结 debug 包上取得。
- **OPEN｜early 断流阶段的 tool_started/image_kept/cancel_recovery**：leader 已裁定不得由新契约自设 UNKNOWN 关闭；本脚本对该阶段**只输出非通过 OPEN 结果**，三项保持 OPEN，等待设备真实采集或 leader 裁定。
- **UNKNOWN｜tool-started 阶段的设备形态**：设备上工具请求/跟随请求、卡片顺序、终态与图片是否与受控夹具一致未证；脚本缺任一必要字段即 FAILED/BLOCKED，不 PASS。
- **UNKNOWN｜旧代迟到帧**：CaseE 仍只证已完成轮重启隔离与进程身份；设备真实旧代晚帧与拒绝证据未取得，保持 UNKNOWN。
- **UNKNOWN｜512K 语义 label、subagent status.json**：交 DS6；无设备证据不归因 185 秒，不截断产品内容；真实 status.json 仍为 subagent 终态来源，整体验收 OPEN。
- **FACT｜原始/脱敏类型**：fixtures/FIXTURE-TYPES.json 分 RAW_ARCHIVED_READ_ONLY / CONTROLLED_FIXTURE_SOURCE / CONTROLLED_FIXTURE_METADATA / SIMULATED_RUN_LOG / REDACTED_PROJECTION_NOT_REPLAYABLE；本轮未收集可回放用户原始帧，未改产品脱敏策略。

## 6. 交付与清理

- 交付目录：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2/`（新目录，不改 R1b 与任何封存）。
- 内容：REPORT.md、INPUTS.json、CHANGED_FILES.json、OPERATIONS.jsonl、OPEN-ITEMS.json、DS6-RUNBOOK-R2.md、patches/、tests/、fixtures/、checks/、logs/、SHA256.json（不自包含，双读复核）。
- **FACT｜清理**：耐久归档并双读后，按精确解析路径删除本任务 D 盘根；结果与空间变化见 checks/cleanup.json。
- **FACT｜不自行批准交付**：设备关闭、early 阶段 OPEN 项裁定与最终接收由 leader/DS6 决定。
