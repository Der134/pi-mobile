# DS3-R1 交付报告：设备脚本返工（测试自动化与验收判据）

**Worker**：DS3（DeepSeek 执行 worker）。本会话只做本 worker 职责：不改 App、不操作设备、不派发其他 worker、不替 leader 批准。
**交付目录**：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-R1/`；旧 DS3 交付原样保留（见 §8）。
**思考/模型记录**：显示名 deepseek-v4.1-flash；上游认证版本与思考档位无法从执行环境确认（**UNKNOWN**），不把显示名写成官方版本。

## 结论（先看这里）

- **FACT**：leader 的 4 个无设备反例在本 worker 处**逐字复现**（旧脚本哈希与审核记录一致；零设备动作）：旧 JSON+2 次 CLI 失败+focus 成功 ⇒ `gateResult=allowed`；A 缺 assistant 终稿 ⇒ `PASS/exit0`；B 仍运行 ⇒ `PASS/exit0` 且 `B10=STILL_RUNNING`；归档 UI 解析丢 content-desc 的 FINAL。证据：`checks/LEADER-PROBES-REPLAY.json`。
- **FACT**：新脚本 `tools/ds3r1/` 重写后，同样的失败门已由 **18/18** 确定性无设备负例截住（正控 A/B 也通过），全程 **真实子进程调用 0**（`checks/NEGATIVES.json.realSubprocessCalls=0`）。
- **FACT**：**无产品补丁**；本轮未改 App/截断/延时/功能，也未新增或修改 App 测试文件（无测试补丁可交）。
- **FACT**：旧交付未改动：重哈希旧树只发现 1 处历史清单不符（`checks/SHA256-VERIFY.json`，同 110 字节不同哈希），其余 1073 行全部匹配、无新增/缺失文件、两个历史 pyc 未变。来源与因果见 §8 与 `checks/OLD-DELIVERY-VERIFICATION.json`、`checks/EXPLAIN-SHA256-VERIFY-MISMATCH.json`。
- **FACT**：独立镜像上新脚本负例退出 0；固定源码检查记录：`dart analyze` exit 0 且文本 `No issues found!`、受影响 runtime exit 0（70/70）、完整 logic runner 结果见 §7（如实记录，不凑绿）。
- **UNKNOWN**：真机 A/B、平板、诊断 APK、185.17 秒归因仍未关闭；DS6 只能在本脚本经 leader 审查后执行，脚本通过不能替代截图/帧/进程证据。

## 1. 先复跑 leader 无设备反例（步骤 2）

**FACT**：把 `lead/deepseek-review-2026-11-05/DS3-script-probes.py` 复制到本 worker 的 TEMP 后只改 PROJECT/OUT 路径，对被审旧脚本（sha 与 leader 记录一致）原样运行，`python -B`、`sys.dont_write_bytecode`，结果：

| 反例 | 旧脚本实际 | 审核记录 |
|---|---|---|
| 旧 layout JSON + 两次 CLI exit=1 + focus 成功 | `gateResult=allowed`，最后命令是 focus/exit0，CLI 失败 2 次 | 一致 |
| A：三卡 FINAL 但无 assistant 终稿 | `exit=0, status=PASS, classification=COMPLETE_OFFSCREEN` | 一致 |
| B：large 仍运行 | `exit=0, status=PASS, B10-large=STILL_RUNNING, finals=[]`，取消阶段 `imageHints=0` 也算 PASS | 一致 |
| 归档 `sequence-error-final.json` 的 snapshot | desc 有 FINAL 而 `texts` 没有、`modelLabel=null` | 一致 |

**FACT**：这些反例只作拒绝证据，不是 Android 新通过；没有对任何设备发送输入（脚本内 `deviceActions=0`，本 worker 也未运行 adb 设备命令）。

## 2. R3-1 修复：失败锁存 + 每轮新输出 + 发送门绑定（步骤 3/4）

**FACT（实现）**：
- 每次 layout 写到 `layout-<tag>-<prepareId>.json` 唯一路径；成功必须同时满足“本次命令 exit=0 + 文件由本次调用新建（mtime 晚于本次开始）+ envelope 是窗口列表 + 至少一个 APPLICATION 窗口 + 归档 UI 锚点（EditText/发送/≥2 导航）”；只允许一次归属明确的 `--no-idle` 重试（记录 ownedBy），不会并发起两个 dump。
- 两次失败即 `latch_fail` 并抛 `LatchFailed`；`preparation-latch.json` 与命令日志分离，后续 focus/dumpsys 成功**不能**清除；只有 `prepare(recovery=True)` 的**完整新准备链**成功才 `latch_clear`。
- 发送门同时绑定：当前准备链 id/快照 sha、输入框精确文本、App session JSONL 的 provider+model、serial/包名/已装 APK（pull+hash，跨进程持久化）、前台包名、唯一 case-id、无未完成 session、发送按钮可点；点击后必须观察到“输入框清空 + 出现停止按钮或新工具卡”，否则 `SendNotObserved` 且该 case 失败。
- 发送门在阻断时不产生任何 `input tap`（负例逐个断言 tap 计数）。

**FACT（负例）**：`stale-layout-then-focus-success`（两次 CLI 失败→恰好 2 次 layout、零发送；focus 成功后再发仍被锁存；一次完整恢复准备链后发送成功且	extbf{仅 1 次}发送 tap）、`preparation-unfinished-session`（未完成 session_id 阻塞，零发送）、`exact-text-mismatch`、`model-provider-mismatch`、`old-apk`、`accept-request-not-observed`（夹具请求日志无本轮请求 ⇒ 失败非 0）。

## 3. R3-2 修复：禁止假绿（步骤 7/8）

**FACT（实现）**：`expectations.verify_round` 先判 `stop_visible` ⇒ `STILL_RUNNING`；新卡必须恰好 3 张且 label/mode 与本轮一致（baseline 差集 + session tool id 双关联）；每张卡必须有权威终态（执行成功/失败）；成功/大输/取消卡必须有图；取消卡必须保留 `partial-<label>-3` 且无 FINAL；success/large 每卡自己的 FINAL；error 模式 A/C FINAL、B 失败且无 FINAL-B；assistant 终稿精确 `C1 final <mode>`。任何一项不满足 ⇒ 非 PASS 且 case exit 非 0。**不存在** `COMPLETE_OFFSCREEN` 状态：屏外必须显式滚到底并找到目标，找不到保持 `UNKNOWN/MISSING_*` 且非 0。

**FACT（负例）**：`accept-still-running`（exit=1）、`accept-missing-assistant-final`（exit=1，滚到底仍找不到 ⇒ FAILED，无 COMPLETE_OFFSCREEN）、`accept-zero-images`（MISSING_IMAGE）、`accept-old-cards-only`（baseline 同卡重复 ⇒ OLD_CARDS_ONLY）、`accept-error-b-with-final`（B 出现 FINAL-B ⇒ error-b check false）、`accept-abort-zero-image`（MISSING_IMAGE）。

## 4. R3-3 修复：解析/选择器/尺寸以真机归档为准（步骤 5/6）

**FACT**：新增 `tools/ds3r1/archived_probe.py`，直接读取归档真机 AndroidCLI JSON（`fixtures/` 为字节副本，`fixtures/FIXTURES.json` 记录源路径与 sha256），断言 9 项全部通过（`checks/ARCHIVED-UI-SHAPES.json`）：工具卡在 `content-desc`（含 label/mode/执行成功|失败/耗时/FINAL/partial/[Image]）、assistant 正文在 `text`、provider 按钮 desc=`probe-c1-r2`、`聊天` 与 `会话` 同时存在、可滚动节点是 `android.widget.ScrollView`、引擎页有 `停止引擎`。
**FACT**：模型/provider 不再从空会话的“引擎已就绪”提示推断，而是经 `adb exec-out run-as <pkg> cat <session.jsonl>` 读 App 自己的 `model_change`（provider + modelId），并用同一 session 的 user 消息与 `toolCall.id` 做本轮关联；读不到就阻断（fail-closed），不猜。
**FACT**：导航只接受 `聊天`（`NAV_LABELS` 白名单 + 精确唯一匹配），负例 `nav-chat-not-sessions`：两导航并存时只点一次 `聊天`；只剩 `会话` 时报 `DeviceError` 且零 tap（不回退）。
**FACT**：截图尺寸来自 config：手机 `[[1440,3168],[3168,1440]]`、平板 `[[3200,2136],[2136,3200]]`；尺寸不符即 `DeviceError`。截图后写 `pending-visual.json` 并暂停（exit 3），人工看完 PNG 后带 sha 批准才继续（happy A approvals=1；happy B approvals=2），无 OCR 替代。
**ASSUMPTION**：平板 3200×2136 来自归档记录（`C3-R4/final-v2/tablet-recovery-and-cases/launched-screen.json`）；实际方向/配置由 DS6 现场复核，不符则按新实际更新 config 后再跑（判据仍是“实际截图尺寸 == config”）。

## 5. R3-4 修复：B 条件与视觉闸门（步骤 9/11）

**FACT**：B 序列 = 取消 → App 内正常停/启引擎 → success → error → 6 次上翻 → large；large 之前**不再**搜索 `FINAL large`。两个独立变体：
- `direct`：6 次上翻后**直接**发送 large（不回底），发送前要求 `回到底部（恢复自动跟随）` 可见以证明仍在屏外状态，并记录 `preSendFinalSearched=false`；
- `bottom`：同样 6 次上翻后先回到底部（点 `回到底部`，缺失时显式下滚并记录次数），再发送 large。
每次上翻都记录内容是否变化、`回到底部` 是否出现、键盘状态（`dumpsys input_method` 的 `mInputShown`；读不到记 known=false 不阻断）。收尾核对 IME 未变。
**FACT（主包/诊断包分开）**：主包 APK `c4e7e968…88cc6`（asset13）与旧安全诊断 APK `db5ff80a…d36d` 是不同 SKU，历史诊断生命周期证据不能写给主包；本轮**没有新诊断 APK**，因此诊断侧生命周期仍 UNKNOWN（不继承旧包结果）。
**FACT**：生命周期/帧→Reducer→Flutter 不塞进 A/B 的页面结论，单列在 `LIFECYCLE-CONTRACTS.json`（5 条合同：signal/writer-close、忽略 SIGTERM、后代、旧代晚帧、帧→Reducer→Flutter），全部 UNKNOWN/PARTIAL，**不关闭 coding-agent-030**。

## 6. 确定性负例总表（步骤 10）

**FACT**：`checks/NEGATIVES.json` **18/18 通过**、`realSubprocessCalls=0`；每个负例都调用原 `Device` 与 `CaseA/CaseB` 主链路，transport 为 `ScriptedTransport`，同时把 `ds3r1.transport.subprocess.run` 打成“一旦调用即 AssertionError”，因此“零真实设备动作”是被证明的，而不是只测纯 Gate。

| # | 负例 | 期望结果 |
|---|---|---|
| 1 | archived-shape-authority | 归档节点解析断言全真 |
| 2 | stale-layout-then-focus-success | 锁存失败、零发送、恢复后仅 1 次发送 |
| 3 | preparation-unfinished-session | 阻断，零发送 |
| 4 | exact-text-mismatch | 阻断，零发送 |
| 5 | model-provider-mismatch | 模型/provider 任一不符即阻断 |
| 6 | old-apk | 已装 APK sha 不符即阻断 |
| 7 | nav-chat-not-sessions | 只点 `聊天`；无 `聊天` 时零 tap |
| 8 | two-device-sizes | 手机配置拒平板尺寸；平板配置收平板尺寸并暂停目视 |
| 9 | accept-still-running | FAILED / exit 1 |
| 10 | accept-missing-assistant-final | FAILED / exit 1，无 COMPLETE_OFFSCREEN |
| 11 | accept-zero-images | FAILED，MISSING_IMAGE |
| 12 | accept-old-cards-only | FAILED，OLD_CARDS_ONLY |
| 13 | accept-error-b-with-final | FAILED，error-b check=false |
| 14 | accept-abort-zero-image | FAILED，MISSING_IMAGE |
| 15 | accept-request-not-observed | FAILED（夹具请求日志无本轮） |
| 16 | happy-a-passes | PASS / exit 0 / approvals=1 |
| 17 | happy-b-direct-passes | PASS / exit 0 / approvals=2 |
| 18 | happy-b-bottom-passes | PASS / exit 0 / 回到底部证据 |

## 7. 固定源码检查记录（步骤 13）

**FACT**：本轮	extbf{没有}改 App 代码或 App 测试；以下是在新解包副本（600 成员与 `source-before.json` 逐字节匹配，见 `checks/SOURCE-VERIFICATION.json`）上的记录性运行：

| 检查 | 退出 | 结果 | 证据 |
|---|---|---|---|
| 49 项派发主输入 | PASS | `{"dispatch":"PASS","primaryInputs":49,...}` | `checks/DISPATCH-VERIFY.json` |
| 源码解包核验 | 0 | 600/600 匹配 | `checks/SOURCE-VERIFICATION.json` |
| `pub get --offline --enforce-lockfile` | 0 | — | `checks/logs/pub-get.stdout.log` |
| `dart analyze` | 0 | 文本 `No issues found!` | `checks/logs/analyze.stdout.log` |
| 受影响 runtime（7 文件） | 0 | `All tests passed!`（70/70） | `checks/logs/runtime.stdout.log` |
| 完整 logic runner | 0 | `逻辑测试：63/63 全部通过`（本次运行约 700 s） | `checks/logs/logic.stdout.log` |

**FACT（完整 logic runner）**：`powershell -NoProfile -File <src>/tools/run-logic-tests.ps1`（cwd=app，PUB_CACHE 显式）本次退出 0，摘要 `逻辑测试：63/63 全部通过`；43 个测试文件的 63 项全部通过。退出码来自脚本语义（摘要行只在 `failed==0` 分支打印，见该脚本第 29–35 行）；日志为 Windows PowerShell 重定向（脚本自身行按控制台代码页落盘、dart 子进程行 UTF-8），字节级解析见 `checks/CHECKS.json`。
**FACT（不与旧轮凑数）**：上一轮（DS3）在同一 Windows 机器的 61/63 只属于那一次运行，其 2 个资产测试慢/停仅作 **INFERENCE**（多 worker 同时解包/回滚大量小文件）；本 round 不把两次结果混合成“全绿”，也不声称两个资产测试在任何环境都稳定。本轮 63/63 是本次实际输出，仍不等于 Android 设备证据。
**INFERENCE（耗时）**：本轮 logic 从 19:42:21 启动到 19:54 之后的轮询发现完成，约 700–720 s，与历史“9–14 分钟”一致；未单独采集精确退出时间（detached 重定向没有包装器计时）。

## 8. 旧交付 `checks/SHA256-VERIFY.json` 与清单不符的实际来源（步骤 1）

**FACT（观测）**：旧 `SHA256.json` 有 1074 行；重哈希旧树后**唯一**不符是 `checks/SHA256-VERIFY.json`：清单登记 `2ad63400…`，实际 `7a9b6848…`，两者字节数同为 110；无缺失、无未登记文件；两个历史 pyc 与清单一致。详见 `checks/OLD-DELIVERY-VERIFICATION.json`。

**FACT（因果，来自旧 finalize.py 的代码顺序与时间戳）**：旧 `finalize.py` 的顺序是
1. `rows = collect_manifest_rows()` —— 此时读到的是**上一次**运行留下的 VERIFY 内容（110 字节、行数较少的版本）；
2. `double_read(rows)` —— 用本次结果**覆盖**写 `checks/SHA256-VERIFY.json`（同为 110 字节但内容不同）；
3. `write_manifest(rows)` —— 用第 1 步的快照写 `SHA256.json`。

因此清单记录的是“覆盖前”的 VERIFY 哈希，而磁盘上是“覆盖后”的版本；文件 mtime 也显示 VERIFY 先写、清单后写（16:10:31.017 vs .021），与顺序一致。**这是自检写入顺序缺陷，不是改了 expected**；旧交付按原样保留，不改哈希、不覆盖。

**FACT（新规则）**：新 `tools/finalize.py` 改为：先写出最终 VERIFY → 再追加 finalize 的 OPERATIONS 条目 → **之后**才收集清单行 → 最后写 `SHA256.json`；清单之后不再改动任何被登记文件（只有 `SHA256.json` 自排除）。自洽结果见 `checks/SHA256-VERIFY.json` 与 `SHA256.json`。

## 9. 旧脚本停用与新唯一入口（步骤 14）

**FACT**：`OLD-SCRIPTS-DEPRECATED.json` 明确旧 `ds3_case_a.py / ds3_case_b.py / ds3_device.py / device_gate.py` 不得再执行（原因逐条对应 R3-1..R3-4）。新唯一入口：`tools/run-ds3r1-cases.ps1`（DS6 用）。DS6 顺序：`-Action negatives` → `-Action archived-probe` → 填 `device-config.json` → `-Action case-a` → 截图暂停后人工看图并 `-Resume -ApproveVisual <sha>` → `-Action case-b -Variant direct`（再跑 `bottom` 对照）。

## 10. 四行与产品改动（步骤 13）

**FACT**：`EVIDENCE-MAPPING.json` 保持原编号/owner/状态（四行仍 FACT_PARTIAL），本 worker 不关闭任何行。**无产品补丁**、**无 App 测试改动**、**无 App 代码改动**；所有改动只在 DS3-R1 的脚本/证据/文档内。

## 11. 清理与越界（步骤 14/§18）

详见 `CLEANUP.json`、`WORK-ROOT.json`、`OPERATIONS.jsonl`：只写本交付目录与自有 TEMP；共享 `pipocket/`、旧 handoff、其他 worker 副本、构建镜像只读；不改 `pi-agent-feature-book.md`、不删 `_scratch`、不改根文档十文件；未读取用户凭证、未跑计费调用、未操作设备。

## 12. 复跑

1. `cd docs/pi-1.5-handoff/deepseek-workers/DS3-R1/tools`；
2. `python -B -m ds3r1.cli negatives --out ../checks/NEGATIVES.json`（预期 18/18、realSubprocessCalls=0）；
3. `python -B -m ds3r1.cli archived-probe --out ../checks/ARCHIVED-UI-SHAPES.json`（预期 9 项断言通过）；
4. 设备：复制 `device-config.sample.json` → `device-config.json` 并填 DS5 冻结 APK sha（以及夹具请求日志路径），按 `run-ds3r1-cases.ps1` 运行；截图暂停必须人工看图后用 sha 批准。