# DS2-R9 工作汇报（2026-11-07 ~ 2026-11-08）

> 汇报对象：leader。输入 = `docs/pi-1.5-handoff/lead/r8-recheck-2026-11-07/DS2-HANDOFF-2026-11-07.md`（52 行，已完整执行/尝试）。
> 交付目录：`docs/pi-1.5-handoff/deepseek-workers/DS2-R9/`（93 文件 / 235.9 MB，含完整证据与 SHA256 清单）。
> 设备：实体平板 `02888C1205441540`；本轮曾用 AVD `lead_r8_7f3a9b`（已按用户要求关闭）。未启动新模拟器。

## 1. 结论摘要

1. **FACT**：定位并修复了一个与平板失败 A **错误串逐字相同**的停止时序缺陷（受控红例可复现、修复后转绿），并在平板完成同包验证。
2. **FACT**：平板 R9 包在**矩阵活跃 + 真实 LSP 子进程（libnode.so）存活**时停止成功两轮（0.727 s / 0.712 s），子进程与前台服务全部回收；另两轮基础循环 0.99 s / 0.90 s 同样干净。
3. **UNKNOWN**：平板原始两次「清理超时」的直接根因**仍未复现**（平板 12+ 次、AVD 7+ 次、含负载与首次安装路径）；修复只证明同签名缺陷被消除，不等于原始失败已复证关闭。
4. **UNKNOWN**：六扩展仅 `pi-lens` 已实测，其余五个未安装验证。

## 2. 输入核验（FACT）

| 输入 | SHA256 | 结论 |
|---|---|---|
| R8 原始 APK `DS2-after-lead16-R8/artifacts/pipocket-ds2r8-integrated-debug.apk` | `a262bcbe6f44f26353f655b3f0c560920a924abd2b4d83ea804944100b3291f5` | 与交接一致（192,912,945 B） |
| 非诊断候选 APK `r8-recheck-.../artifacts/pipocket-leadrecheck-debug.apk` | `d9c529d1f8b6f5abc2b5e0e1b45cae78a293e779d8ab55c4003997a2832dc866` | 与交接一致（192,913,557 B） |
| 诊断 APK（trace-build 构建物） | `a63af252c8f72822bfdeb32ca8ae5375758fdd3fa7839e511588aadc05a376ef` | 与交接/平板在装一致（192,914,625 B） |
| 复核补丁 `R8-cleanup-fix-final.patch` | `d494f5d381d2766021f8d11937ab6d06cbed81dd9f3e1a1583b208a0b22ad314` | 与交接一致 |
| 复核后像 `after-images/engine_service.dart` | `317c5bdbac3b09acdf6e4af37de182104978108c6561a47aa06963178cdca381` | 与交接一致；构建基线源码树 `build-run/app` 同哈希，5 个引擎资产与 `build-run/INPUTS.json` 全一致 |

`trace-build/` 已归档到 `evidence/trace-build/`（12 产物 + 11 脚本），逐文件哈希 `ALL_EQUAL=true`（`ARCHIVE-MANIFEST.json`）。
上一 worker 的原始 `trace-build` 目录**未删除**（归属他人，按交接保留）。

## 3. 设备状态复原与复现尝试

### 3.1 复原（FACT）
- 接手时前台 `com.miui.home`、自动旋转 `accelerometer_rotation=1`、Gboard 子类型 `-1097284911`（Alphabet）。
- 已把 Gboard 复原为**简体中文拼音**（`selected_input_method_subtype=617035939`，经"打开更多键盘选项"新鲜节点点击并复读界面节点）。
- 测试期间临时锁竖屏取节点，收尾 `cmd window user-rotation free` 并复读 `accelerometer_rotation=1`。
- 收尾复核：四包在装（release `com.pipocket.pipoc` 1.4.4、`…leadrecheck.debug`、`…codexlifecycle.debug`、当时另有 `…pipoc.debug`）；无 pi 进程/FGS。（中途按用户要求卸载两个冗余调试包。）

### 3.2 复现尝试（FACT，均未复现目标签名）
- 平板（诊断 APK `a63af252`）：7 轮延迟 0–2.5 s 停止 + 1 轮 3 s，全部成功。
- 平板清数据→首次装资产→首次启动→首次停止：成功；过程中捕获到首次运行的 POST_NOTIFICATIONS 系统弹窗与 App"检测到项目扩展"信任弹窗（已存图）。
- 设备侧 `ProcEngineProcessTree.snapshot()` 实测 4 次：13.4–21.4 ms，无秒级扫描。
- AVD（基线 `D9C529`，即平板失败同一候选包）：矩阵活跃 + LSP 子进程 + 主机 12 进程负载下停止 0.96–2.20 s，全部 `cleanupError=null`；未复现两种失败签名。
- **未复现的两种原始签名**：`UNKNOWN：保活停止尚未确认…`（失败 A）与 `清理未完成：等待超时`（失败 B，且事后 pi 仍存活）。

## 4. 根因定位与修复（FACT）

### 4.1 红例（受控、可重复）
新增 `after-images/test/runtime/r9_stop_budget_test.dart`：让 `stopForeground` 在平台侧延迟 1.2 s 后正常完成。
- 基线 `317c5bdb…`：**直接复现出与平板失败 A 逐字相同的错误串**
  `清理未完成：UNKNOWN：保活停止尚未确认，原 FGS 调用可能仍在执行；请等待后复位或重启 App。清理未完成：等待超时`
  （`evidence/host/r9-test-red.log`）；
- 修复后：转绿（`evidence/host/r9-test-green.log`）。

### 4.2 根因（INFERENCE，依据代码+红例）
1. `stop()/restart()/forceReset()` 原在**点击瞬间**取 3 s deadline，再排入串行 lane：若前面有 start 尾段或其他动作，排队时间被计入清理预算，清理一开始预算可能已耗尽 ⇒ 立即 `等待超时`，根进程尚未 kill（对应失败 B"仍有 pi 进程"）。
2. 补偿副作用（marker 删除、`stopForeground`）继承被吃掉的 deadline，单步上限 `_minBudget` ≤1 s；而 Android `FgsCompletion` 的完成契约是 **2000 ms**（`FgsCompletion.kt:15`）⇒ Dart 侧先超时报 UNKNOWN（对应失败 A）。

### 4.3 修复（2 处，最小改动）
补丁 `patches/R9-stop-budget.patch`（5,472 B，sha `d7d75c5b692d97ef769e18e198821775017cd5fd20283a1c0a6b151fe7ef68a4`），
基线 `317c5bdb…` → 后像 `6fbca24543a10187d5900fd787ee2b15369e0fae661007d5bd9a6918e46cfb79`（check/apply=0，逐字节一致）：
1. **deadline 移入 lane 内取时**（`stop`/`restart`/`forceReset`）——排队等待不再消耗清理预算；
2. **副作用独立固定预算**：marker 删除 1 s；`stopForeground` 3 s（覆盖 2 s 完成契约 + 余量）。
未放宽终止流程的 3 s 上限；未改低任何红例判据；未改 Android/Kotlin 侧。

## 5. 验证（FACT）

| 项目 | 结果 | 证据 |
|---|---|---|
| `dart analyze lib` | No issues found | `evidence/host/r9-analyze-lib.log` |
| 红例 | 基线失败 → 修复后通过 | `r9-test-red.log` / `r9-test-green.log` |
| 相关运行测试（6 文件） | **69/69 通过** | `evidence/host/r9-regression.log` |
| 项目原逻辑套件 | **64/64 通过**（exit 0） | `evidence/host/r9-logic-suite.log` |
| 构建 | APK `5e01c5016ef9b0849c8a349cc01a569f6f652561b58d2a5063a3e1c6c56d3d76`，192,914,113 B，ZIP 完整，5 资产一致 | `checks/BUILD-RESULT-R9.json` |
| 三方哈希 | 构建物 = 归档物 = 平板拉回 `base.apk` | `checks/INSTALL-VALIDATION.json` |
| 平板基础循环 ×2 | stop 0.99 s / 0.90 s；pi PID 3381/3848 出现后消失，FGS 消失 | `evidence/tablet/tablet-vm-*.jsonl` |
| 平板矩阵 + LSP ×2 | tools=21、`libnode.so` 6695/6957 存活时停止 0.727 s / 0.712 s，`cleanupError=null`，子进程与 FGS 全清 | `evidence/tablet/tablet-lsp-stop-*.jsonl` + 截图 |

平板矩阵部署（可复跑）：夹具 `ds2-probe-r9matrix.ts`（sha `a3237280…`，与 R8 harness 同文件）、`engine_args.json`（extension + `DS6_PROJECT_ROOT`）、
`sample.ts`（sha `d68fa688…`）、`workspace.current` = App 私有目录 `/data/user/0/<pkg>/files/r9probe`；引擎启动后 `session_start` 自动选 faux 模型并跑矩阵。

## 6. AVD 侧记录（FACT，已关闭）

- 复用既有 AVD `lead_r8_7f3a9b`（API36 / x86_64 / 4GB / 端口 5610，`-no-window -no-snapshot`），未新建；测试结束后 `adb -s emulator-5610 emu kill` 关闭，当前 ADB 只剩实体平板。
- 基线 `D9C529` 在 AVD 实测：矩阵+LSP 活跃停止 0.96–2.20 s 全清；LEADTRACE 阶段：TERM→退出 167–784 ms、marker 2.8–644 ms、abort 327–450 ms。
- start 后 0.5 s 内 stop（start 仍在准备）→ `清理超时或失败：准备未完成…`（与平板两种失败非同一签名）。
- **未定级异常**：主机负载下有一次 stop 60 s 未收敛且无 cleanupError、无 LEADTRACE 标记（状态仍 running）——见 `evidence/avd/emu-repro-load-*.jsonl` 第 3 次，待查。

## 7. UNKNOWN / 开放项

1. **平板原始两次超时的直接根因未复现**；两种签名（`UNKNOWN：保活停止尚未确认…` / `清理未完成：等待超时`）在平板与 AVD 均未再出现。修复只关闭同签名缺陷。
2. **六扩展**：仅 `pi-lens@4.4.8` 已登记并实测（矩阵/LSP）；其余五个未安装验证。
3. **手机侧、正式包同签名覆盖升级与恢复、二期文档预览与送模型**：未涉及。
4. **AVD 上的"stop 未生效"异常**（60 s 未收敛、无错误、状态仍 running）：未定级，可能与本轮人为并发 start/stop 的排队有关。
5. **行为变化（已评估）**：异常场景下停止最多多等约 2 s（固定 FGS 预算 3 s）；原有 `fgs_timeout_keeps_running_but_blocks_unsafe_replacement` 等用例仍通过。
6. **设备状态**：当前 IME 子类型读数为 `-1`（曾复原为拼音 617035939；用户带机外出后回读为 -1，未再改动）；R9 测试包 `…leadrecheck.debug` 保留在装（含矩阵夹具/工作区配置）；正式包与用户数据未触碰。

## 8. 交付清单

- `patches/R9-stop-budget.patch` — 产品补丁；`after-images/lib/engine_service.dart` — 后像
- `after-images/test/runtime/r9_stop_budget_test.dart` — 新增受控红绿用例
- `artifacts/pipocket-r9-debug.apk` — 绑定修复的独立调试包（`5e01c501…`）
- `checks/BUILD-RESULT-R9.json`、`INSTALL-VALIDATION.json`、`SHA256.json`
- `evidence/device/`（首轮平板证据）、`evidence/tablet/`（本轮平板矩阵/LSP/安装）、`evidence/avd/`（模拟器）、`evidence/host/`（红绿/回归/analyze/logic）、`evidence/trace-build/`（归档）
- `README.md`（含 §9 AVD、§10 平板 R9 复验细节）

## 9. 下一步建议

1. 用平板矩阵夹具复跑多轮（例如 10 轮）做稳定性抽样，覆盖"矩阵活跃 + LSP 子进程"下的停止/重启。
2. 补装其余五个扩展，逐包验证加载与主功能（同包、同轮身份）。
3. 若能恢复原始失败现场（失败设备的完整会话/日志/资产状态），按同判据做对照复现；否则该根因维持 UNKNOWN。
4. 查 AVD 上"stop 未生效"异常（建议在干净 AVD 上重复 20 次 start→立即 stop，记录 `_stopping`/`_lane` 状态）。
5. 手机与正式升级/恢复仍按原计划另轮处理。
