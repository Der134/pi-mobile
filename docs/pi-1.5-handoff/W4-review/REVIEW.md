# W4 独立复核（回源审核）

日期：2026-11-05（Asia/Singapore）。复核人：w4-review（fresh 上下文，未参与 W4 实现；本会话仅新增本目录与系统临时目录，未修改被审对象）。
被审对象 = 以下哈希版本的 W4 交接（复核时字节）：

- W4-PROTOCOL.md：29,210 B / sha256 `84c41c60c5b7ff4f427439d790230738b26652c9eddc7227afd945f407663225`（复核中该文件于 23:51 更新过一次，本报告引用当前版；旧版差异见 §2）
- W4-PACKAGES.md：39,268 B / sha256 `0c0f4890854784bd18066f5c6d20777563da13a18a62ff0fd329b3f45baeb0ae`
- proposals-for-app.md：17,194 B / sha256 `d8f8cb50fc7cc32e8293906ecbec47580342d9e79f58086f06185d007e0fd72c`
- app-proto.patch：68,958 B / sha256 `dfbd73d2392908052f676183ed6f18db622064b88db4c4e55ba602419d273e0c`
- W4-E3.md：30,206 B / sha256 `6b7ccdb8ce990c1ab6c3961b9bdd70c80e778b8f589679b493f8c8d042c2275b`
- 其余输入/证据清单哈希见 [evidence/verification.json](evidence/verification.json) 与 [evidence/review-bindings.json](evidence/review-bindings.json)；W4/protocol/evidence 无 SHA256 清单（见 MINOR-11）。

复核方法：回源读 W0-F/W1/W3/派发 v3 与 W4 全部交接；把 pipocket HEAD 的 app+tools 跟踪文件与 `.dart_tool/package_config.json` 复制到系统临时目录，`git apply --check` → `git apply` 后逐 hunk 审阅，独立重跑 `dart analyze` 与 `tools/run-logic-tests.ps1`；从 W3 candidate pi.tgz 解压 rpc-mode.js/jsonl.js 与 1.3.0 旧资产同文件做哈希/行为回源；抽查 W0-F 探针（P-R/P-S/P-E/P-H/P-A/P-C/P-F/P-D/P-M 及 P-Q/P-B）原始 JSON 与报告数字；核对六包证据 manifest 与真实 run 目录；核对 Android E3 证据文件与产物。所有结论按 AGENTS §5.7 标注。

## 1. 结论

**FACT**：W4 三份交接齐备（W4-PROTOCOL、W4-PACKAGES+proposals、W4-E3 于复核期间 00:08 生成），补丁可应用、静态分析零问题、逻辑测试 62/62，我独立复跑一致。

**INFERENCE（结论）**：**W4 可作为 W6-A 一期的输入**，但**不是“无缺陷通过”**：补丁中 1 项 App 侧降级提示功能实际不生效（MAJOR-1）、1 项 App 侧命令语义与包源码/W4 自家另一份交接矛盾（MAJOR-2）、1 项用户桌面配置作用域证据互相矛盾且未闭环（MAJOR-3，不排除非 W4 写入）；其余为文档数字/引用/覆盖清单类 MINOR。上述问题不阻塞 W6-A 合并（补丁可 apply、行为主体已由 E3 设备实测支撑），但 W6-A 必须在合并后修掉/记录 MAJOR-1/2，并由 lead 对 MAJOR-3 对账后才能声称“未写用户配置”。

**FACT**：无 BLOCKER。依据：补丁对 pipocket HEAD `7182ed9` `git apply --check` 退出 0（我另做了 worktree + index-only 两种检查）；隔离副本 `dart analyze` = No issues found!（退出 0）；`tools/run-logic-tests.ps1` = 62/62 文件通过（退出 0）；17 个改动文件与 files/SHA256.json 在 LF 归一后逐一匹配；本机无物理设备，W4 全部设备证据均为模拟器且报告已明示“模拟器≠真机、debug≠release”。

## 2. 绑定核对（FACT，全部回源实测）

| 项 | 期望（派发/任务） | 复核实测 | 判定 |
|---|---|---|---|
| 根仓库 HEAD | 记录用 | `69ec483749f2139a548b6e2de4df968ca04e81b9` | 与 W4 开工记录一致 |
| 根 tracked 修改 | — | 14 条（CHANGELOG/TODO + _scratch 12） | 与 W4-E3 开工快照 `evidence/start-root-status.txt` 逐条一致；非 W4 所写 |
| pipocket HEAD | `7182ed947b97…` | 同 | MATCH |
| pipocket tracked 修改 | 0 | 0（untracked 128） | MATCH；复核前后未变 |
| W0-F 修订审计 | `3f8c932c…d56205ee` | 同 | MATCH |
| W1-EXTENSIONS.md | `7e8eda7e…bd66a9b` | 同 | MATCH |
| W3-ENGINE.md | `0a57a249…95bedee` | 同 | MATCH（任务提示里的 797c… 为补正前旧值，W4 三份 INPUTS 均记录 drift 并解释；**不记不符**） |
| W3 candidate pi.tgz | `65fb4a06…f7baf8b8c` | 同（15,340,586 B） | MATCH |
| W3-text.patch | `663b13d1…def1fad` | 同（3,490 B） | MATCH |
| 派发 v3 | 当前值 | `8c0754d5…a53a34`（22,528 B） | MATCH（INPUTS 记录 6ed0c2fc… 为派发时旧值，已被 lead 并发更新；**不记不符**） |
| app-proto.patch | `dfbd73d2…273e0c` | 同（68,958 B） | MATCH |

**FACT（不符记录）**：唯一“不符”是 W3-ENGINE/派发 v3 的输入漂移，W4 三份 INPUTS 都已按“记录旧值/实测值/原因、正文用当前值”的派发要求处理，lead 的 W4-kickoff 也确认 0a57/8c07 为当前权威值；复核未发现未解释的哈希不符。另：W4-PROTOCOL.md 在复核过程中（23:51）被 w4-proto 更新（旧版 §7/§8 引用不存在的 `evidence/tests/logic-tests-final*.{stdout,exit,stderr}`，当前版已改为 `logic-tests.stdout/exit/stderr` 并补充断言数 46/15/8/10/7）；本报告引用当前版，旧版问题已消解，不复列。

## 3. 缺陷清单

### BLOCKER
无。

### MAJOR（W6-A 合并前必须修复或由 lead 正式接受）

**MAJOR-1（FACT）：web-access Android 降级提示在目标引擎上永不触发（新代码死路）**
- 位置：`patches/app-proto/files/app/lib/chat_page.dart:1001-1013`（`commandPath: hitCmd['path'] as String?`，line 1010）；`files/app/lib/local_commands.dart:112-124`（要求 commandPath 含 `pi-web-access`）。
- 回源依据（FACT）：pi 1.5.0 candidate `dist/modes/rpc/rpc-mode.js` 的 `get_commands` 返回 `{name, description, source, sourceInfo}`，**没有顶层 `path`**；路径在 `sourceInfo.path`。W4 自家证据 `W4/packages/evidence/logs/p0-load-raw.json:177+` 的真实 get_commands 条目即为 `sourceInfo.path=…/pi-web-access/dist/index.js` 且无顶层 path。App 缓存的正是原始条目（`app/lib/engine_service.dart:397-411`），且仓库已有正确读法先例（`app/lib/resource_catalog.dart:80-88` 读 `sourceInfo.path`）。
- 后果：`hitCmd['path']` 恒为 null ⇒ `webAccessAndroidHint()` 恒返回 null ⇒ W4-PROTOCOL:155/161 所称“现补丁只有 /websearch、/curator 提示后照常转发”**实际一条提示都不会出现**；Android 上 /websearch 无任何降级提示即转发。测试 `files/app/test/logic/local_commands_test.dart:21` 用自造顶层 `path` 的 map 直接喂纯函数，属“非真实 get_commands 形状”的恒真式夹具，因此 62/62 未暴露。
- 建议：改读 `(hitCmd['sourceInfo'] as Map?)?['path']`；用一条真实 get_commands 条目（可从 `p0-load-raw.json` 复制）做契约测试；并明确 P2 范围（proposals §F 要求的“本地拦截不发送”未实现，W4-PROTOCOL:161 已披露未实现，但 W6-A 不能把提示当作已完成能力）。

**MAJOR-2（FACT）：`/curator` 语义在 W1、W4-PACKAGES 与 W4-PROTOCOL/补丁之间矛盾；实现与测试取了错的一方**
- 回源结论（FACT）：pi-web-access 0.46.0 的 `/curator` 实现（`…/pi-web-access/index.ts:2573-2613`）只做 workflow 配置读写（`saveConfig` + `pi.sendMessage`），**不打开浏览器、无 TUI/自定义 UI 依赖**，因此可用；打开搜索 curator 浏览器页面的是 `/websearch`（及 web_search 工具流程），不是 `/curator`。W4-PACKAGES:56、192 与 proposals:108 的判定正确（另有我独立源码复核）。
- 矛盾链：W1:108 把 `/curator` 一并列为“不能依赖 xdg-open”（对命令而言是过度外推）；W4-PACKAGES 已纠正；但补丁 `local_commands.dart:110,120`、`chat_page.dart` 注释（补丁 line 122-124）与 `local_commands_test.dart:31` 仍把 `/curator` 写成“浏览器界面在 App 内不可用”的降级项；W4-PROTOCOL:155/161 沿用该口径。
- 后果：MAJOR-1 修复后，用户对可用的 `/curator` 会收到错误降级提示；测试把错误语义固化为通过项；三份 W4/上游交接对同一命令给出相反结论。
- 建议：提示只保留 `/websearch`（可选 `/google-account`，若按 proposals §F 做拦截）；修正 W4-PROTOCOL:155/161、proposals/测试注释；在 W4-PACKAGES 与 W4-PROTOCOL 之间补一句“/curator 与 web_search 的 curator 浏览器视图不是同一路径”。

**MAJOR-3（FACT + UNKNOWN）：用户桌面配置（`.pi/agent/models.json`）作用域证据自相矛盾且未闭环**
- FACT：W4-PACKAGES:236-237 记录 `C:/Users/12648/.pi/agent/models.json` mtime `22:48:57`（91,214 B，会话窗口内）并把归属标 UNKNOWN；同目录 `evidence/npm-install-incident.txt` 末尾“作用域复核（23:35）”却写 `.pi（用户 agent 配置）最近 120 分钟内被修改文件数（排除 sessions）= 0`——若 22:48:57 成立，23:35 的 120 分钟窗口必然包含它，两处不能同真。
- FACT（我的独立复核，00:09）：W1 的 10 个 guard 文件（`settings.json`、`npm/package.json`、`package-lock.json`、`magpie.ts` 与六包 package.json）哈希逐一对 W1 `ENVIRONMENT.json` 仍 MATCH；但 `models.json` 当前 mtime 已是 `23:48:59`（比 W4 报告的 22:48:57 又晚 1 小时，大小仍 91,214 B）。
- 影响：**不能**据此声称“W4 未写任何用户配置”；也不能归因给 W4（可能是并行 worker/lead/用户桌面 pi）。W4 自身已把 INC-4 标 UNKNOWN 是正确的，但“=0”的结论与自家记录冲突，属于需要 lead 对账的纪律项。
- 建议：lead 对 `models.json` 的两次修改做对账（进程/时间/内容，勿展开凭证）；在 W4-PACKAGES/incident 中改为“guard 文件未变；models.json 有窗口内变更，归属 UNKNOWN”；后续 worker 统一以 `PI_CODING_AGENT_DIR` 隔离并避免任何桌面 pi 并发。

### MINOR（建议 W6-A 合并时顺手修/记录）

1. **FACT（数字错）**：W4-PROTOCOL:75 写 `get_messages 3 条`；证据 `p-h.json` 与 `raw/p-h-session-run.json`（transcript 第 10 条）均为 **2 条**（W3-review 也记 2 条）。改 3→2。
2. **FACT（数字错）**：W4-PACKAGES:85 与 :133 写 `ast_grep_outline（2 符号）`；证据 `p4b-lens-summary.json` 的 content 列出 3 项（alpha/Beta/r）、details `items:3`。改 2 符号→3 项。
3. **FACT（表述夸大）**：W4-PACKAGES:85 写 `lens_diagnostics（mode=full，1022B，无问题 + usage）`；content 长度 1022 正确，但原文是 “No files diagnosed yet… LSP sweep 0 confirmed / 1 unconfirmed… **NOT the same as 0 diagnostics**… Absence of their findings is NOT a clean verdict”。应写“调用成功、无诊断结论（非 clean verdict）”，否则 W6-A 会误读为 lens 诊断可用。
4. **FACT（引用错文件）**：W4-PACKAGES:77 与 proposals:77 写 `async_runs.dart:2108` 匹配 `pi-subagents-` 前缀；实际在 `app/lib/chat_page.dart:2108`（`app/lib/async_runs.dart` 仅 ~376 行）。
5. **FACT（交叉引用错）**：W4-PACKAGES:38、93 的 lens 逐工具矩阵写成“见 §4.4”，实际矩阵在 §4.2（§4.4 是 rpiv-ask 交互矩阵）；:215 的 powerline 配置协调引用 §4.5（信息等价表），实际在 §3.5。
6. **FACT（口径不精确）**：W4-PROTOCOL:8 “六包加载成功、注册 56 条命令（44 条 extension-source）”：56 是会话全部命令（44 extension + 6 prompt + 6 skill），其中六包为 42 条（另 2 条 llama/mcp 为内置扩展），§4 P-E 展开正确。建议改为“会话命令表 56（六包 42/44 extension）”。
7. **FACT（探针覆盖缺口，未标 UNKNOWN）**：W0-F P-A 要求 “部分结果→abort→end/message_end/settled、两种末帧顺序与中断、双版各 5 次”；W4 P-A 只做 1.5.0 单次 90KiB 完成 + 500KiB 超时，未做 abort/中断与 1.3 成对；W4-PROTOCOL:79-82/§8-4 未列 abort 为 UNKNOWN。补记即可。
8. **FACT（探针覆盖缺口）**：W0-F P-E 要求“先宿主 pi extension loader，再独立 Node SDK 导入”；W4 P-E 只做了宿主 loader 路径（W4-PROTOCOL:64），未声明“独立 SDK 导入”未做。
9. **FACT（P-C 覆盖缺口）**：W0-F P-C 还含 direct/deferred/hidden/codemode 与工具覆盖、OAuth auto/dcr 与既有 client、恶意 file:/custom URL、配置写回不丢 url/env/header、codemode 3 任务/中文搜索；W4-PROTOCOL:87-90 只做 stdio 连接/BOM/非法 file URL/项目未信任四例，标题标 “FACT（引擎侧）” 但未逐项列 UNKNOWN，易被误读为 P-C 已覆盖。
10. **FACT（P-F 覆盖缺口）**：W0-F P-F 的“保存不信任项目”“离线 -e 固定版本包”未做成对验证；W4-PROTOCOL:92-95 未把这两项列入 UNKNOWN。
11. **FACT（可复现性缺口）**：W4/protocol 的探针脚本（`probes/p-r.mjs`、p-s/p-e/p-h/p-c/p-f 等）只在 `%TEMP%/w4-proto-d930a096`，未随交接归档；`W4/protocol/commands.jsonl` 只给了脚本名。对照 W1 R1“保存可复现输入与原始帧”的要求与 W4-packages 已归档 `evidence/repro/*.mjs` 的做法，protocol 这一侧不完整；protocol evidence 也没有 SHA256 清单（packages/android 都有）。建议补归档（脚本小，可后补）+ SHA256.json。
12. **FACT（处理后的证据失真）**：`W4/protocol/evidence/probes/p-e.json` 的 startupFrames 只有 10 帧且 `pi-lens-lsp` 记 `ansiPresent:false`；原始 `raw/p-e-load.json` 有 11 帧、`statusText:"\u001b[39m\u001b[2mLSP Inactive\u001b[22;39m"`（ANSI=true），且少 1 个 subagent-async 帧。报告正文未依赖该项，但处理后证据不应改写原始事实（建议保留原始值并另列“检测口径”）。
13. **INFERENCE（潜在误判）**：`files/app/lib/async_runs.dart:295-352` 仅在 failed/error/timed_out/queued/pending/starting/running 时用 status.json；若 status 为 `completed` 而 log/terminal 缺失，会落到 :329 `运行中`；`cancelled` 走日志判据可能显示 `已完成`。0.84 当前样本未出现，但建议对 status 四态（queued/running/failed/completed）显式映射并补 status-only 测试。
14. **INFERENCE（并发+超时竞态）**：`files/app/lib/extension_ui_host.dart:274` 只在 `ModalRoute.isCurrent` 时 pop。两个并发对话框叠加时，底层对话框超时到期（或 cancelAll）不会关闭，要等用户点击（此时 `_settle` 为 false、不回执）才消失。真实六包少见并发弹层，列为边缘缺陷；建议按 route 记录并定向 `removeRoute`，补跟踪器测试。
15. **FACT（非行为修复）**：`settings_merge.dart:18` 的 mergeSettingsPatch 与旧 `writeSettings` 的 `cur.addAll(patch)` 语义等价（`settings_manager.dart:34-45` 旧代码本就是读-改-写）；W4-PROTOCOL:123 已如实称“语义等价”，但 :153 “⇒ App 写入保留 powerline 等未知键”易读成修复。建议措辞改为“固化既有读-改-写语义 + 回归测试”；如需真正回归，测试应经 SettingsManager/ConfigStore 写一遍真实 JSON。
16. **FACT（哈希口径）**：`patches/app-proto/files/SHA256.json` 是 LF 归一后的哈希；我在 `core.autocrlf=true` 的临时工作树 apply 后得到 CRLF 文件，直接 `Get-FileHash` 会“不匹配”，LF 归一后 17/17 匹配。W6-A 核对时需按内容（或记录 EOL 策略），避免误判补丁被篡改。
17. **FACT（Android E3 证据引用缺口，均不影响其结论）**：
    - `W4-E3.md:87` 把 pi-subagents EACCES 证据指向 `evidence/packages/engine-log-packages.log`，该文件 184 B 不含错误；实际文本在 `engine-log-monitor2/3/4.log` 与 host/engine-ops 日志。
    - `W4-E3.md:132` 的“恢复 settings.json = c76a38e…（342 B）”在任何归档文件中都找不到（归档 `engine/settings-baseline.json` 是 344 B / 1e32f03…）；只能证明 settings-baseline 快照，不能离线复核“恢复后逐字节等于测试前基线”。
    - `W4-E3.md:28` “adb devices 空（开工/收尾）”：归档 `avd/adb-devices.txt` 显示的是测试中 `emulator-5580`，没有起止空的原始文件；“全程只操作 emulator-5580、无物理设备”可由其它证据成立，但该句缺归档。
    - `W4-E3.md:74` “设备端逐包 package.json 版本核对”：证据目录内无任何文件出现 `0.84.0` 等设备侧版本回读输出。
    - `W4-E3.md:64-65` 的 `.engine-assets-active.json` 原文未归档；`W4-E3.md:109` 的 apply 成功证据 `evidence/build/app-proto-apply-check.log` 为 0 字节。
18. **FACT（Android E3 记忆数值）**：`W4-E3.md:86` “修后加载峰值 RSS 约 1.27GB，稳定后约 512MB” 在归档证据中无来源；`engine/ps-*.txt` 显示 app 峰值 703,932 KB、运行后 app 423,340 KB + node 361,028 KB（合计≈766MB）。建议补测量命令或改为归档可证数值。
19. **FACT（Android E3 产物哈希不可复核但已披露）**：基线/补丁 APK 已按“APK 本体未入库”删除，`W4-E3.md:52` 的 APK sha256、唯一 ABI、aapt2 结论无法从交接复核；W6-A 需重建并记录（E3 已写“构建可复现”的前提：HEAD+`W3-text.patch`+`app-proto.patch`+两条构建夹具）。
20. **FACT（排版）**：`files/app/lib/ui/engine_page.dart:899-902` 有两段重复的 W4 注释；`W4/protocol/INPUTS.json` 的 `generatedAt` 为字面 `2026-11-04T23:5x+08:00`。不影响功能。

## 4. 已独立验证项（FACT，均为我本次回源/重跑）

### 4.1 补丁可应用性与静态检查
- pipocket HEAD `7182ed9`、tracked 修改 0；`git -C pipocket apply --check --verbose` 退出 0；`GIT_INDEX_FILE + read-tree HEAD + apply --cached --check` 退出 0；复核前后 pipocket tracked 修改仍 0。
- 临时副本（`git archive HEAD app tools` 265 文件 + `app/.dart_tool/package_config.json`）apply 一次成功（17 文件 cleanly）；补丁改动清单里的 17 个文件全部与 `files/SHA256.json` 匹配：2 个（chat_page.dart、settings_manager.dart）字节完全一致，15 个在 `core.autocrlf=true` 工作树里只有行尾差异（CRLF），LF 归一后 17/17 哈希一致（异常见 MINOR-16）。
- 隔离副本 `dart analyze` → `No issues found!` 退出 0；`tools/run-logic-tests.ps1` → 62/62 文件通过，退出 0（日志见 [evidence/logic-tests.out](evidence/logic-tests.out)）；新增/更新测试断言数实测 = 46/15/8/10/7，与当前 W4-PROTOCOL:167 一致。
- 纯逻辑文件无 Flutter import：`extension_ui.dart`（dart:async）、`extension_ui_dialogs.dart`（无）、`settings_merge.dart`（无）、`local_commands.dart`（无）、`async_runs.dart`（dart:convert）；`extension_ui_host.dart` 才依赖 Flutter（符合分层）。
- 补丁只改 W4 列出的 17 个文件；未见无关重构、未见凭证/用户配置写入代码；除 MAJOR-3 的桌面 `models.json` 外部变化外，未发现 W4 写用户配置的证据。

### 4.2 协议断言回源（W3 candidate pi.tgz 解压 + F:/Pi 对照 + W4 原始帧）
- 1.3.0（pipocket 现资产）与 1.5.0（W3 candidate）四份 RPC 文件哈希逐一相同：rpc-mode.js `631697cd…`、jsonl.js `049a9f8c…`、rpc-client.js `6cbb7d18…`、rpc-types.js `bda23900…`（candidate 与 F:/Pi 1.5.0 亦相同）⇒ “RPC 帧格式未变”成立。
- `setWidget`（rpc-mode.js:123-136）：仅 `content===undefined || Array.isArray(content)` 发帧，帧含 `widgetKey/widgetLines/widgetPlacement`；工厂函数不发帧；undefined=清帧。与 W4-PROTOCOL:118、W4-PACKAGES 的 clear 语义一致。
- `setFooter/setHeader/setEditorComponent` 处无 output（:137-142、:197-199），`custom()` 返回 undefined（:152-155）⇒ W4 的 no-op/“工厂丢弃”断言成立，且“不能凭 clear 帧推断工厂”正确。
- `createDialogPromise`（:47-79）：帧透传 `timeout`；timeout 触发 `cleanup()`（删引擎 pending）+ resolve 缺省；`editor`（:174-193）无 timeout。`extension_ui_response` 迟到处理（:612-624）查不到 pending 即静默返回 ⇒ P-E 的 auto-resolve/迟到忽略断言成立（raw p-e-timeout.json 含 `lateReplyTo` 记录；raw p-e.json 显示 412ms、倒序并发等）。
- `get_commands` 返回字段见 MAJOR-1（无顶层 path）；这既验证 W4 的 P-E 命令/工具计数基础，也直接证明 MAJOR-1。
- P-S：目标嵌套 `@earendil-works/pi-ai@1.5.0` 的 `dist/utils/validation.js` 用 `@earendil-works/pi-schema compile(parse,{formats,coerce:true,unresolvedRefs:"reject"})`，与 W4-PROTOCOL:56 一致（注意 F:/Pi 顶层 pi-ai 为 1.1.0，引擎用嵌套 1.5.0——W4 用 candidate 树是正确的）；`p-s.json` 9 用例 3 同 6 异、错误句式与报告一致。
- P-R：`raw/p-r-case1/2/3/3b/4` 与报告一致（1/7/4096 切分+交错各 1 response；U+2028/2029 在字符串内 success；无 pending 的 extension_ui_response 被忽略；EOF 无换行仍 1 response 且 exit 0；杀进程后新一代 success）；探针脚本 `p-r.mjs` 在临时目录存在，写法与命令 jsonl 一致。
- P-C/P-F/P-M：`p-c.json`（stdio initialize/tools/list、BOM、非法 file URL 不崩、项目未信任不启动）、`p-f.json`（BOM+未知键 190→190、项目 settings 不生效、缺包启动成功 2 命令 stderr 0、`pi install --offline` 真实报错 exit 1）、`p-m.json`（0 模型/无效 set_model/thinking off）逐项与报告数字一致。
- P-A：`p-a.json` 90KiB（90,000 B、args len 90,000、无 partialJson、73,659ms、start/end 各 1）、500KiB 120s 未 settled/9,159 message_update ⇒ 报告如实标“部分 FACT/UNKNOWN”。
- P-H：`raw/p-h-session-run.json` 支持 switch_session/get_entries 4/get_tree/get_session_stats/export_html 289,797B/fork/clone/rename；源夹具 hash 前后不变、副本变化（thinking_level_change）成立。**唯一数字不符 = get_messages 2 vs 报告 3（MINOR-1）**。
- P-D：在 W1 六包源码复核到 `before_provider_headers`（pi-subagents 0.84 onRuntimeEvent，src+runtime bundle）、`StringEnum`（rpiv-todo/tool/types.ts）、declarations 符号（subagents）、`clampThinkingLevel`（web-access）⇒ W4 §5.4 的消费者判定成立；动态头部断言仍为 UNKNOWN。
- P-B：无消费者判定沿用 W1 搜索范围（W4-PROTOCOL:104-106），标不适用 + SDK UNKNOWN，符合 W0-F 的判定口径。

### 4.3 六包证据与“五格”判定
- 包证据 80 个文件全部与 `W4/packages/evidence/SHA256.json` 哈希匹配；命令日志 `commands.jsonl` 18 步含 exit 0、含 INC-1 的真实中断记录。
- 基线：34 工具（六包 24 + 内建 8 + codemode/tool_search）、57 命令（45 extension = 六包 42 + llama/mcp 2 + 探针 1）与 p0-registry 一致。
- 逐包抽查均与报告数字一致：web-access（fetch_content 133B/5259ms/标题+marker、localhost SSRF 拒绝、web_search 无凭证错误、web-activity 本轮无帧）；rpiv-ask（3 题 select/input/custom + canceled + timeout 2500→2510ms + 并发倒序）；rpiv-todo（create/update/list、entry_appended、overlay 仅 clear 帧）；pi-lens（13 工具/9 命令、project_report 冷缓存重试 447B、symbol_search 208B、effective_config 1169 chars、activation 下一轮生效、ast-grep napi/cli 无 android、widget 被 supportsTuiWidget 门禁抑制、认证范围 `>=0.86.1 <1.5.0` 见包内 docs/release-qa-baseline.md:174）；powerline（9 命令、7 个 clear key、全局/项目 settings 写入保留未知键、`writePowerlineSetting` 源码 618-642 与证据一致）；subagents（前台 faux 委派成功 cost 0、后台真实 spawn 但子模型 not found、async 快照 19 帧 queued→running→failed、node 回退源码、asyncByDefault 默认真）。
- **真实夹具核验**：补丁内 3 个 `subagents084` 夹具与 `%TEMP%/w4-pack-224340-4939/tmp/pi-subagents-user-12648/async-subagent-runs/c8b83287-…/` 的真实产物逐字节（LF 归一）一致；测试“旧判据=已完成→新判据=异常”在我重跑中 PASS，误判结论有真实 run 支撑。该结论只样本 1 个失败 run，报告“0.84 失败 run 仍写 exitCode=0”应写成“本样本如此”，未见反例但不宜普遍化。
- **五格结论**：六包每包五格在总表有值、§3 每包给出 `evidence/logs/*` 路径；未发现“加载/降级/模拟”被写成主功能 PASS——powerline 明确“不算可见 footer 可用”，lens 明确“部分 PASS + Android 不可用/UNKNOWN”，subagents 前台 PASS 明确标 faux 且后台失败如实写，web-access 真实联网 UNKNOWN。总表“证据”列用 p0/p1 等简写，需回 §3/§10 才能落到文件路径（建议 W6-A 用完整路径矩阵，属 MINOR 范畴，不影响本次接收）。
- lens 路线 A、powerline 路线 A 的证据与决策一致（逐工具矩阵、信息等价表、D1–D5 决策均能回源到 §3/§4/evidence）。

### 4.4 Android E3（W4-E3.md 于复核期间 00:08 生成，已纳入复核）
- 边界声明正确且充分：**模拟器**（AVD w4_e3_20261104，API36 google_apis x86_64，ARM64 libnode 经 ndk_translation；config.ini 实测 ramSize 3072/heap 512M/1080x2400），**非真机**；**debug 包** `com.pipocket.pipoc.debug`（dumpsys versionName=1.0-debug/versionCode=1/DEBUGGABLE/primaryCpuAbi=arm64-v8a），**非正式包**；受控模型为本地 faux provider + `--offline`，无真实计费（并如实声明“未做全进程网络观测”）。
- 设备事实可复核：前台断言文件 `mCurrentFocus=…com.pipocket.pipoc.debug/.MainActivity`；`wm size 1080x2400`；引擎子进程 `ndk_translation_program_runner_binfmt_misc_arm64` PPID=app PID（4940→6271）；FGS `isForeground=true/foregroundId=1001/types=0x40000000`；引擎页/资源页 XML 可见 pi 1.5.0/assetVersion 13、`扩展命令 ×44`、`技能 ×6`、命令表 56（资源页刷新）。
- 宿主补丁设备实测（与日志/UI dump 对齐）：同 placement 两 widgetKey 并存且分别显示（`ui-h-engine-page.xml` 含 probe-alpha/probe-beta 与 `组件 …（aboveEditor）`）；单 key clear 后 beta 消失 alpha 保留（`ui-h-after-clearbeta.xml`）；ANSI 显示清理为 `RED-STATUS plain-status` 且原始帧 `\u001b[31m…` 仍在 EngineLog（`host-probe-engine3.log`）；editorText 实时接收/空串清空有帧与 UI；并发 confirm/select 倒序回执；timeout=3000 的 select 在 3s 后引擎 auto-resolve，日志无该 id 的 `[ext-ui reply]`，`ui-h2-final.xml` 无残留弹层。
- 真实错误保留：2G AVD 下 node OOM（`engine-log-monitor3.log` 有 FATAL ERROR/mark-compacts，code=-6）、pi-subagents TMPDIR EACCES（`engine-log-monitor2/3/4`）、Flutter launcher .home 失败、key.properties null cast、首次宿主并发 select 以 cancelled 回执的未定位异常——均保留并标 UNKNOWN/处置，没有写成通过。
- 清理与 UNKNOWN：settings 恢复/删除 npm/扩展/临时目录/卸载/emu kill 均有报告与部分证据（见 MINOR-17 的缺口）；明确列出未覆盖项（延迟挂载 editorText、cancelAll 关闭旧弹层、timeout 后主动点击、真机/正式包/真实 provider/全进程网络）⇒ 无“模拟器当设备验收”的夸大。
- E3 设备宿主实测与 W4-proto 桌面逻辑/补丁互相印证：我在桌面读补丁 + E3 设备日志两者一致（widgetKey/ANSI/editorText/timeout 行为）。

### 4.5 其他回源核验
- W3 candidate 内嵌 `engine_manifest.json` = `{"assetVersion":13,"piVersion":"1.5.0"}`（sha `d66d2491…`）；W3-ENGINE 声称的 6418 文件、56 命令/34 工具与 P-E/注册证据一致。
- W1 桌面 10 个 guard 文件当前哈希与 W1 ENVIRONMENT 一致（FACT）；F:/Pi 顶层 pi-ai=1.1.0、引擎嵌套 1.5.0（W1 已记录，复核一致）。
- W4 三份 INPUTS 的仓库/输入绑定与实测一致；W4 未修改根仓库跟踪文件（14 条为开工既有）、未修改 pipocket 跟踪文件。
- W4 证据产物完整性：packages 80/80、Android 188/189（第 189 条是 manifest 对自身，属预期不可自证）哈希匹配；protocol 无 manifest（MINOR-11）。
- 安全：W4 文档/补丁/证据未发现真实凭证输出（仅有 build-only 假 key.properties 与假 key 说明）；未发起真实模型/真实搜索请求（faux + 127.0.0.1 受控端点，已声明限制）。

## 5. UNKNOWN 与设备未验证边界（W4 交接中保持 UNKNOWN 的部分，复核认同）

1. **FACT**：本机无物理设备（adb devices 空；W4-E3 全部设备证据来自模拟器 emulator-5580）。手机/平板真机的主功能、性能、内存、覆盖安装/升级/回滚、正式包签名/ABI 全部 **UNVERIFIED**，由 W6-A 执行。
2. **FACT**：Android 真机上六包完整主功能未验证：web-access 真实联网/provider/凭证、powerline 可见 footer/信息等价的设备路径、lens Android 原生 ast-grep/LSP、subagents 真实 provider 前后台/取消/重启/re-adoption、ask 其余对话框（confirm/input/editor 真实往返）、todo 面板派生/compact 回放——W4-PACKAGES §8、W4-E3 §9 已列。
3. **FACT**：引擎/宿主未验证：P-Q/P-Q-C/P-Q-S（无真实授权会话/模型/响应夹具）、P-I（图片/视觉）、P-A 的 500KiB/abort/双版×5、P-C 的 OAuth/codemode 子项、P-F 的离线显式安装（`--offline` 选项不存在，真实错误）、session_start 弹对话框死锁（源码推断 + 探针绕开）、独立 Node SDK 导入路径、P-S2/P-X/P-H2/P-T/P-O（不在 task-1 清单）。
4. **FACT**：桌面—设备路径差异未验证：`/powerline` 与 App 并发写同一 settings.json（设备 `PI_CODING_AGENT_DIR` 与 SettingsManager 指向是否一致）、widget 行为在真机 OEM ndk_translation 之外的表现、E3 用的 `NODE_OPTIONS=1400`/`TMPDIR`/`PI_SUBAGENTS_TEMP_ROOT` 是否应进正式包（E3 §10 已转 W6-A/产品决策）。
5. **UNKNOWN**：`C:/Users/12648/.pi/agent/models.json` 22:48:57 与 23:48:59 两次变更的归属（不排除并行 worker/lead/用户桌面 pi）；需 lead 对账（MAJOR-3）。
6. **UNKNOWN**：真实 OAuth/凭证、真实搜索/模型计费链路、整进程树网络观测（W4 已明确“零计费依据是 faux+offline，不是强网络隔离”）。

## 6. 给 W6-A 的合并/回归建议（按优先级）

1. 先按 W4-PROTOCOL:188 的流程核对 HEAD/跟踪修改=0 → `git apply --check` → apply；合并后重跑 `dart analyze` 与 `tools/run-logic-tests.ps1`（预期 62/62）——**FACT：本复核已独立复跑通过**。
2. **修 MAJOR-1**（`chat_page.dart:1010` 改用 `sourceInfo.path`；用真实 get_commands 条目补契约测试）并**修 MAJOR-2**（`/curator` 降级提示/测试/RFC 口径统一；若保留 P2 则明确“本地拦截未实现”）。
3. 对 MAJOR-3 由 lead 完成用户配置对账；W6-A 不得在文档中声称“未写用户配置”，只写 W1 guard 文件未变 + models.json UNKNOWN。
4. 合并前补/修 MINOR-1..5 的数字与引用（尤其 get_messages 2、outline 3 项、lens_diagnostics 非 clean verdict、async_runs 引用、交叉引用 §4.2/§3.5）。
5. 把 MINOR-7..10 的探针缺口按 W0-F 原规格补录 UNKNOWN 或执行；protocol 脚本与 SHA256 清单（MINOR-11）入交接。
6. 设备侧：按 W4-PACKAGES §9 + W4-E3 §10 执行；E3 的延迟挂载 editorText、cancelAll 关闭旧弹层、timeout 后主动点击三项必须在真机/可控 Flutter 集成测试补；E3 的 settings 基线恢复、APK 哈希等缺失证据（MINOR-17..19）在 W6-A 重建时补。
7. 可选加固：MINOR-13（status 四态映射）、MINOR-14（并发弹层 route 定向关闭）、MINOR-16（EOL 哈希口径）在合并补丁时一并处理更稳。

## 7. 证据索引

- 本复核证据（独立重跑/判据）：[evidence/verification.json](evidence/verification.json)、[evidence/dart-analyze.out](evidence/dart-analyze.out)、[evidence/logic-tests.out](evidence/logic-tests.out)、[evidence/review-bindings.json](evidence/review-bindings.json)。
- 被审对象：`docs/pi-1.5-handoff/W4/protocol/`、`W4/packages/`、`W4/patches/app-proto/`、`W4/android/`。
- 临时副本（未入库，含 apply 后的源码与解析产物）：`%TEMP%/w4-review-20261104`（`app/`、`engine/pi-apk/dist/modes/rpc/`、`engine130/pi-apk/dist/modes/rpc/`）。被审对象未修改；除本目录外未写任何仓库文件。

**FACT（复核收尾）**：本报告所有“我实测”项均有上列证据或可复现命令；未把推断写成事实；未运行真实模型/计费请求、未操作物理设备、未修改两个仓库跟踪文件、未覆盖 W4/ 下任何文件。
