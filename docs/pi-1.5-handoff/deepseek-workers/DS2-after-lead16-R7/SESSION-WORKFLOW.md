# DS2 接手会话全过程文档（2026-11-06 23:00 → 2026-11-07 04:00）

> 记录范围：本会话从加载技能、接手 DS2 剩余工作开始，到设备矩阵/平板验证/交付 R7 为止的全部工作流与结果。
> 纪律：每条实质结论标注 **FACT / INFERENCE / ASSUMPTION / UNKNOWN**；结论可转引，证据必须回源。

---

## 0. 会话背景与目标

**FACT**：交接文档为 `F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\ds2-direct-handoff-2026-11-06.md`；要求直接修复并验证 DS2 剩余 7 项：现场记录、连接状态滞留、lens/启动停滞、恢复与停止、最终组合、设备验证、交付。
**FACT**：工作隔离目录 `D:\PiAndroidTemp\workspaces\DS2-direct-20261106-2311a`（未修改共享 `pipocket`、未覆盖已封存输入、未改动其他 worker 目录）。
**FACT**：设备为专用模拟器 `emulator-5610`（lead 的 AVD `lead_ds2_da71847042d94ba1`）与已授权平板 `02888C1205441540`。

---

## 1. 工作流总览

| 阶段 | 内容 | 结果 |
|---|---|---|
| A | 加载技能、复核输入/设备/哈希 | DONE |
| B | 连接状态（checking 滞留）根因修复 + 隔离验证 | DONE（红→绿） |
| C | 主机侧集成到 lifecycle 候选、构建 APK、四绑定校验 | DONE |
| D | 停止后孤儿进程：真实入口红例 → 修复 → 主机测试 → 设备绿例 | DONE（红→绿） |
| E | 最终组合：FINAL16 + 补丁链 + 冻结 lens v4 + 两项修复；逐字节复现；全量测试门 | DONE |
| F | 模拟器设备矩阵（13 工具/identity/前后台/六包/资源） | PASS（fixture_final 2/3 次） |
| G | spawn 竞态取证（红例、跟踪、调用链、帧映射） | OPEN（根因未修） |
| H | 平板验证（安装、资产、引擎启停） | PASS（进程 env UNKNOWN） |
| I | R7 交付封装与自校验 | DONE（55 文件） |

---

## 2. 阶段 A：现场与输入（FACT）

- 两仓：root `69ec4837…`（docs 有改动）、`pipocket` `7182ed94…`（仅未跟踪 verification）。
- 关键输入哈希复核一致：lifecycle APK `25f6b7bd…`、spawn 诊断 APK `f423b9f1…`、lens v6 APK `0a78a8e0…`、readiness v6 补丁 `07460f07…`、原矩阵夹具 `ff9b6878…`。
- 设备：模拟器与平板均在；模拟器为 lead 专用 AVD，平板已授权。

---

## 3. 阶段 B：连接状态“checking 滞留”修复（DONE）

### 3.1 根因（FACT）
`rpc()` 在真正写 stdin 前就自增 `_readinessEpoch`；当这次 `get_state` 写入失败时：
1) 仍在飞的旧探针结果因 epoch 不匹配被丢弃；
2) 失败请求本身不发布终态 ⇒ `rpcReadiness` 永久停在 `checking`。

### 3.2 修复（FACT）
- 新增 `RpcWriteFailedException extends RpcNotWrittenException`，只标记 stdin 写入失败；
- `rpc()` 的 catch 中，对 `get_state` 的写入失败 / `SocketException`：作废旧探针 → 发布 `failed` → 复用既有有界重试；
- 不改超时、“引擎未运行”拒绝、前后台语义。
- 证据补丁：`evidence-readiness-r6/readiness-write-failure-fix.patch`（sha `b651d82f…`，LF）。
- 文件前后像：`engine_service.dart` `f118543d…` → `97cdf59a…`。

### 3.3 验证（FACT）
- 红例（lead 提供）转绿；红例测试文件哈希未改（`6ac20b93…`）。
- readiness 套件 **22/22**，单独复跑 3 次均 22/22（基线 v6 为 20/2）。
- `dart analyze lib` = **No issues found!**
- 诚实记录：一次与宿主重负载并行的运行出现 3 个时序 flake（同套件单独跑 3 次全绿），记录为负载敏感。
- 证据：`evidence-readiness-r6/EVIDENCE.json`、`green-*`/`rerun-*`/`stability-*` 日志。

---

## 4. 阶段 C：主机集成与 APK（DONE）

- 将 lifecycle 源码树复制到隔离工作区，v6 补丁 `--check/--apply` 成功，再叠加写失败修复。
- 构建 `flutter build apk --debug --target-platform android-arm64 --no-pub` 成功；包名 `com.pipocket.pipoc.codexlifecycle.debug`，versionCode 253 / 1.4.4-debug。
- APK 绑定核验（FACT）：
  - 资产：pi/npm/lens v4/engine_manifest 与固定输入逐字节一致；
  - 原生库：`libast_grep.so`/`libnode.so`/`libbash.so` 与 lead lifecycle APK 一致；
  - 签名：debug 证书 `72d4578d…` 与 lead 相同；ZIP 完整；
  - kernel 与 lead 不同且含修复标记（`RpcWriteFailedException`）。

---

## 5. 阶段 D：停止后孤儿进程（DONE，红→绿）

### 5.1 红例（FACT，真实 App 入口）
- 停止前：App `4714` → 引擎 `4927` → LSP 子进程 `5201`；UI“引擎运行中”。
- 点“停止引擎”后：UI“引擎已停止”，引擎消失，但 **LSP 子进程 5201 存活且 PPID=1**，并继续派生 `5292/5293`；+2…+25s 稳定。
- 证据：`evidence-stop-orphan-lensv6.json`。

### 5.2 修复（FACT）
- 新增 `lib/engine_orphan_cleanup.dart`：读取 `/proc` 的 `ppid/session/starttime/uid`；
- `engineDescendantsToKill` 仅选择：引擎子孙 + 同 uid + **同 session** + starttime 与快照一致 + 非自身/引擎；
- `EngineService._cleanupProcess` 在引擎存活时快照、退出后清理；引擎已退出/无证据不猜；
- 后台委派安全前提（FACT，已回源）：pi-subagents 在非 Windows 使用 `backgroundProcessOptions() = {detached:true}`，自成 session，被规则排除，不误杀。
- 单元测试 4/4；`dart analyze` 0；lifecycle 33/33；readiness 22/22；run_recovery 15/15。

### 5.3 设备绿例（FACT）
同一真实 UI 停止流程：停止前 App `3360` → `3666`/`3793`/LSP `3821`；停止后 **+2s 起仅剩 App**，2–25s 稳定。
- 终版文件：`engine_service.dart` `c071f312…`、`engine_orphan_cleanup.dart` `d8ea50d8…`；orphan 补丁 `74fe1015…`（混合 EOL，可逐字节复现）。

---

## 6. 阶段 E：最终组合（DONE）

**谱系（FACT）**：
1. FINAL16 源 `7deca59b…`（`candidate-source.zip`）；
2. DS2-R6 产品补丁 6 个（`engine_runtime_deps`、`engine_service` 4bd977b5、`lens_assets`、`session_manager`、`workspace_manager`、`workspace_paths`）；
3. lifecycle 修复：FGS 确认等待 3s（`engine_service → 93ae7c46`）、会话目录链接（`owned-sessions-fix.patch` sha `e728f1b2…`）；
4. 冻结 lens v4 资产：`lens-assets.tgz 6e8572ae…`、`lens-assets-manifest.json 7ed6719d…`；pi/npm 固定输入；
5. readiness v6 补丁 `07460f07…`；
6. 写失败修复（LF 证据补丁 `b651d82f…`，CRLF 链变体 `cdc65219…`）；
7. orphan 清理补丁 `74fe1015…`。

**相对 lifecycle 基线精确增量（FACT）**：`engine_service 93ae7c46→c071f312`、`engine_page f5dc1f18→23e6bd2a`、`theme_signature f530f76a→aa3b608d`；新增 orphan 源文件与 4 个测试文件。

**可复现性（FACT）**：在独立临时 git 目录重放补丁链（含 EOL 处理），`apply` exit 0，逐字节复现候选 `engine_service c071f312` 与 `orphan d8ea50d8`。
- **EOL 事实**：候选 `engine_service.dart` 是 CRLF；证据版 writefix 补丁是 LF，字节级重放需 CRLF 变体；两版均随交付。

**未合入（FACT，交接 L17）**：held-pipe 候选、跨 isolate 锁候选（与旧代测试冲突/锁释放不可靠）。

**测试门（FACT）**：analyze 0；项目逻辑测试 64/64 文件（官方 `dart run` 逐文件方式）；readiness 22/22；lifecycle 33/33；orphan 4/4；run_recovery 15/15。

**候选 APK（FACT）**：`ad38770b…`，212,402,399 B；设备拉回 `base.apk` 哈希一致；资产/签名/kernel 绑定证据 `checks/BINDING-R6.json`。

---

## 7. 阶段 F：模拟器设备矩阵（PASS，2/3 次）

### 7.1 关键过程
- UI 自动化曾长期失败：`uiautomator` 返回 `null root node` 或被系统 Killed；改用 `android layout` 后恢复。
- **重要修复**：`android layout` 在 Windows 上输出 **GBK**，此前按 UTF-8 解码导致中文标签全乱、点不到——修正解码后全部脚本可用。
- 矩阵夹具要求工作区样例为**初始态**；曾因样例是终态导致夹具早停，恢复 `sample.initial.ts` 后正常。

### 7.2 通过证据（FACT）
- `fixture_final`：**phases=7，toolCount=13**，`sampleSha256 == expectedSha256 == d68fa688…`；
- 21 条工具结果、**13 个唯一 lens 工具**、0 错误：
  `pi_lens_activate_tools、read_symbol、read_enclosing、module_report、lsp_navigation、lens_diagnostics、effective_config、ast_grep_search、ast_grep_replace、ast_grep_outline、project_report、symbol_search、lens_diagnostic_mark`；
- `identity` 事件含真实 LSP 诊断：`typescript:6133`（文件/行/规则）；
- 7 条 `phase_end`；事件文件 sha `f21a7457…`（首跑）、`99a37d94…`（复跑 run2）；
- HOME 前后台：同一引擎 PID（如 `5403`）存活，回前台焦点正确。

### 7.3 六包（FACT，最终候选上实际安装）
- pi-web-access **0.46.0**
- @juicesharp/rpiv-ask-user-question **2.15.0**（rpiv-ask）
- @juicesharp/rpiv-todo **2.15.0**
- pi-lens **4.4.8**
- pi-powerline-footer **0.22.0**（powerline）
- pi-subagents **0.84.0**
（magpie 按交接排除）

### 7.4 资源（FACT/部分）
- MemTotal **4,013,820 kB**；MemFree 193,604 kB；MemAvailable 945,212 kB；
- App `dumpsys meminfo`：Native Heap Pss 65,565 kB 等（见 `checks/METRICS-PACKAGES.json`）；
- 同包早前运行记录引擎环境 `NODE_OPTIONS=--max-old-space-size=980`；
- **UNKNOWN**：采样轮次引擎未存活，未取到引擎 RSS/HWM 的同一时刻数据。

---

## 8. 阶段 G：spawn 竞态取证（OPEN，根因未修）

### 8.1 红例（FACT，最终候选）
- 一次矩阵在 13 个工具结果后卡住：引擎 `5403` `wchan=pipe_read`；子进程 `5689`（`libnode.so pi`）`wchan=futex_wait_queue` 永不返回。
- 证据：`checks/SPAWN-STALL-EVIDENCE.json`、`checks/trace2-stall.jsonl`（sha `3ad9cc13…`）。

### 8.2 v2 侦察与函数名跟踪（FACT）
- v2 跟踪（派生 preload，仅测试用）记录：未返回调用 `6272-83`：`spawn`、`direct`、**argc=4**、`binary=<other>`、6 帧全部 `managed`；
- 函数名跟踪定位调用链：`ownProcessStart → readProcessStart → queryProcessIdentities → queryProcessTable → spawnCollectStdoutResult → spawn`；
- 安装 managed lens 核验：sha `686c2aa9…`、158,058 行，与候选逐字节一致；
- **帧行列不可映射**：4 份候选（v4 `686c2aa9`、v6 `c0978a19`、bundled `59e40189`、源 v2 `49a69d87`）均无法承载记录的行列（与 WIP 记录一致）。

### 8.3 间歇性（FACT）
- 后续干净重跑未复现（Round 4 6 分钟跟踪持续增长、无 open call；矩阵复跑 run2 完成 `fixture_final`）；
- 结论：**间歇竞态**；矩阵 `fixture_final` 目前 2/3 次干净运行通过，不能宣称 3/3。

### 8.4 未完成
- 未实现产品侧根因修复（冻结 lens v4 不允许改字节；需产品侧最小修复 + 多次矩阵复现）。

---

## 9. 阶段 H：平板验证（PASS，进程级 UNKNOWN）

### 9.1 过程（FACT）
1. 初始 `adb install` 被 MIUI 拦截：`INSTALL_FAILED_USER_RESTRICTED: Install canceled by user`（未安装、未动用户数据）；
2. 用户开启 MIUI「USB 安装」并确认提示后，安装 **Success**；拉回 `base.apk` sha = `ad38770b…`；
3. 首次 UI 流程弹窗：工作区选择（取消）→ 引擎页“未就绪”→ 安装引擎资产成功；
4. 通知权限弹窗（允许，`granted=true`）；项目扩展提示（“是我放的，继续”）；
5. **引擎两次成功启动/停止**：日志 `03:25:42` 启动、`03:38:12` 用户停止（code=143）；`03:38:45` 启动、`03:42:51` 用户停止；UI 显示“引擎运行中，最近一次连接正常”；面板 `pi 1.5.0 / assetVersion 16 / Node 26.4.0 / arm64-v8a`；
6. **UNKNOWN**：MIUI 隐藏进程信息，平板上的引擎 `cmdline/environ` 不可读，进程级环境采样缺失。

### 9.2 清理
- 测试包按用户要求**保持安装未卸载**；App 前台、引擎已停止。

---

## 10. 阶段 I：交付 R7（DONE）

- 目录：`F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R7`
- **55 个文件，55/55 与自排除 SHA256 清单逐字节一致**，combined SHA256 `2c294b97…`（后续如有新增文件清单会再更新）
- 内容：
  - `REPORT.md`、`INPUTS.json`、`CHANGED_FILES.json`、`OPERATIONS.jsonl`、`OPEN-ITEMS.json`、`DELIVERY.json`
  - `checks/`：readiness 修复、orphan 红/绿、矩阵事件与最终结果、复跑证据、spawn 卡点与跟踪、六包与资源、平板安装/权限/引擎证据与截图
  - `patches/`：写失败修复（LF + CRLF 变体）、orphan 清理补丁
  - `after-images/`：最终源码与测试文件
  - `artifacts/pipocket-ds2r6-r7-integrated-debug.apk` = `ad38770b…`

---

## 11. 错误与修正记录（本会话）

| 问题 | 表现 | 修正 |
|---|---|---|
| uiautomator 失效 | `null root node` / 进程被杀 | 改用 `android layout`（UI 树）并每 15s 重试 |
| `android layout` 编码 | 中文标签乱码、点击匹配失败 | 按 **GBK** 解码（UTF-8 失败回退） |
| 矩阵夹具早停 | 样例终态导致 step 失败 | 恢复 `sample.initial.ts` 初始态后重跑 |
| 逻辑测试方式错 | `flutter test test/logic` 加载失败 | 官方方式是 `dart run` 逐文件（64/64 通过） |
| PowerShell heredoc/引号 | 内联 Python 解析失败 | 改为脚本文件 + 参数/环境变量 |
| `$PID` 保留变量 | 命令报“只读变量” | 改用其他变量名 |
| CRLF/LF 差异 | 补丁字节不匹配 | 明确 EOL 事实并生成 CRLF 变体补丁 |
| MIUI 安装拦截 | `INSTALL_FAILED_USER_RESTRICTED` | 用户在平板开启 USB 安装并确认 |
| MIUI 隐藏进程 | 平板引擎 cmdline 不可读 | 记录为 UNKNOWN，用 UI + 引擎日志作为证据 |
| AVD 关机窗口 | `emu kill` 后 ~20s 仍有 qemu/`-kill` 辅助进程 | 等待后复查，确认无残留 |
| 等待纪律 | 用户要求不以长阻塞空转 | 所有等待改为 **每 15s 轮询** |

---

## 12. 当前状态与开放项

**已完成（FACT）**：连接状态修复；停止孤儿清理；最终组合与候选 APK；模拟器矩阵（2/3 clean runs）；平板安装+引擎启停；R7 交付（55 文件校验）。

**开放项（FACT/UNKNOWN）**：
1. `SPAWN-RACE`（OPEN）：managed pi-lens 进程身份路径的间歇 spawn 卡点；需根因修复 + 多次矩阵。
2. `MATRIX-INTERMITTENCY`（OPEN）：`fixture_final` 2/3 次干净通过，未达 3/3。
3. 平板进程级环境（NODE_OPTIONS/RSS）不可读（MIUI）。
4. 正式覆盖升级/恢复、手机设备、完整许可闭包未验证（不宣称完成）。
5. 平板测试包仍安装（按用户要求）。

**设备状态（FACT）**：`emulator-5610` 已关闭；平板 `02888C1205441540` 在线，测试包已安装、引擎已停止。

**安全边界（FACT）**：未修改共享 `pipocket`、已封存输入、其他 worker 目录；未读取/输出凭据；未进行付费模型请求；未使用系统 BACK/盲点坐标。

---

## 13. 关键证据索引

| 证据 | 路径 |
|---|---|
| readiness 修复证据 | `evidence-readiness-r6/EVIDENCE.json` |
| orphan 红例/绿例 | `evidence-stop-orphan-lensv6.json`、`evidence-stop-orphan-codexlifecycle.json` |
| 组合谱系 | `evidence-composition/COMPOSITION-R6.json` |
| APK 绑定 | `evidence-integration-build/BINDING-R6.json` |
| 矩阵通过 | `device-matrix/MATRIX-FINAL.json`、`MATRIX-FINAL-DETAIL.json`、`events-matrix-20261107-021132.jsonl` |
| 矩阵复跑 | `device-matrix/MATRIX-REPEAT.json`、`events-repeat-*.jsonl` |
| spawn 卡点 | `device-matrix/STALL-EVIDENCE.json`、`trace2-spawn-6272-*.jsonl`、`TRACE-INJECTION-2/3.json` |
| 六包/资源 | `device-matrix/METRICS-PACKAGES.json` |
| 平板 | `device-tablet/TABLET-STEP4..7.json`、`TABLET-DIAG2.json`、`tablet-engine*.png` |
| 交付 | `F:\...\deepseek-workers\DS2-after-lead16-R7`（SHA256.json） |
