# DS2-R9：平板停止/清理超时——证据、修复与平板复验（2026-11-07）

> 交接输入：`docs/pi-1.5-handoff/lead/r8-recheck-2026-11-07/DS2-HANDOFF-2026-11-07.md`（52 行，已完整阅读）。
> 本目录是本轮唯一新交付；未改动 R8 交付、未改交接文档、未提交共享仓库文档。
> 设备：实体平板 `02888C1205441540`；本轮未启动模拟器。

## 1. 输入逐字节核验（FACT）

| 输入 | SHA256 | 结果 |
|---|---|---|
| R8 原始 APK `docs/.../DS2-after-lead16-R8/artifacts/pipocket-ds2r8-integrated-debug.apk` | `a262bcbe6f44f26353f655b3f0c560920a924abd2b4d83ea804944100b3291f5` | 与交接一致（192,912,945 B） |
| 非诊断候选 APK `r8-recheck.../artifacts/pipocket-leadrecheck-debug.apk` | `d9c529d1f8b6f5abc2b5e0e1b45cae78a293e779d8ab55c4003997a2832dc866` | 与交接一致（192,913,557 B） |
| 清理补丁 `R8-cleanup-fix-final.patch` | `d494f5d381d2766021f8d11937ab6d06cbed81dd9f3e1a1583b208a0b22ad314` | 与交接一致 |
| 补丁后像 `after-images/engine_service.dart` | `317c5bdbac3b09acdf6e4af37de182104978108c6561a47aa06963178cdca381` | 与交接一致 |
| 平板在装诊断 APK（设备 `base.apk` 现场哈希） | `a63af252c8f72822bfdeb32ca8ae5375758fdd3fa7839e511588aadc05a376ef` | 与交接第 15 行一致 |

**FACT**：R8 交付的 `patches/R8-product-and-tests.patch` 不直接适用于当前 `pipocket` 仓库工作树
（补丁基像为 R8 工作像）；本轮构建基线采用已核验的候选源码树（`build-run/app`，其
`lib/engine_service.dart` = `317c5bdb…`，`assets/engine/*` 五个哈希与 `build-run/INPUTS.json` 一致）。

**FACT**：`trace-build/` 指定证据已归档到 `evidence/trace-build/`（12 个产物 + 11 个脚本），
逐文件复制哈希写入 `evidence/trace-build/ARCHIVE-MANIFEST.json`，`ALL_EQUAL=true`。
原 `D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b\trace-build` **未删除**（归属上一 worker，按交接第 8 步保留）。

## 2. 接手时状态与设备复原（FACT）

- 接手时前台 `com.miui.home`（用户未占用），旋转 `accelerometer_rotation=1 / user_rotation=0`、物理屏 2136×3200，
  系统处于 `ROTATION_90`（横屏）。Gboard 默认输入法未换，子类型为 `-1097284911`（Alphabet/QWERTY）。
- 无 pi 进程、无前台服务；四个包在装：`com.pipocket.pipoc`（release 1.4.4）、`…leadrecheck.debug`、
  `…codexlifecycle.debug`、`…pipoc.debug`。
- **Gboard 复原**：通过"打开更多键盘选项"的**新鲜界面节点**点选 `简体中文 (拼音)`，复读
  `settings get secure selected_input_method_subtype = 617035939`，键盘工具节点文字变回中文（`拼`）。
- 操作期间为取得可用的 uiautomator/AndroidCLI 节点，临时 `cmd window user-rotation lock 0`（竖屏）；
  收尾执行 `cmd window user-rotation free`，复读 `accelerometer_rotation=1`。
- 收尾复读（FACT）：前台 `com.miui.home`；无 `pi` 子进程、无 `ServiceRecord`；未卸载任何包。
- 测试包 `…leadrecheck.debug` 保留在装（本轮安装新独立包；含本轮授予的 POST_NOTIFICATIONS 权限与"扩展信任"），
  正式包 `com.pipocket.pipoc` 与用户数据**未触碰**；未新增任何用户可见 probe 配置。
- **FACT（收尾复核）**：17:28 复验结束时已复读 `accelerometer_rotation=1`；17:47 收尾复核发现被改为 0
  （来源未确认，可能是用户手势/系统旋转建议），已重新执行 `cmd window user-rotation free` 并复读 **1**；
  若用户此前手动锁过旋转，可自行再锁回，不影响任何交付物。

## 3. 复现尝试（FACT，均未复现）

| 尝试 | 载体 | 结果 |
|---|---|---|
| 7 轮 start→(0/0.15/0.4/0.8/1.2/1.8/2.5 s)→stop | 诊断 APK `a63af252…`（在装） | 7/7 停止成功，`cleanupError=null` |
| 1 轮 3 s 延迟 | 同上 | 成功（0.34 s 级） |
| 清数据后**首次装资产→首次启动→首次停止** | 同上 | 资产安装 `assetsReady=true`（约 27 s），首次停止成功 |
| 设备侧 `ProcEngineProcessTree.snapshot()` 实测 4 次（VM service invoke） | 同上 | 13.4–21.4 ms（热态），未见秒级扫描 |

复现过程中捕获到两条**首次运行**系统交互（已存图/树）：
1. `PermissionController GrantPermissionsActivity` 的 `POST_NOTIFICATIONS` 弹窗（首次启动引擎后出现，焦点离开 App）。
2. App 自身"检测到项目扩展（builtin:llama.cpp / builtin:mcp）"信任弹窗（清数据后首次启动引擎出现）。

**INFERENCE**：这两处首次运行弹窗会夺焦并推迟同窗口内的点击/副作用完成，是原两次失败的可疑环境因素；
但本轮把两次首次运行路径走通后**未复现** `清理超时`，故原两次失败的**直接根因仍为 UNKNOWN**。

## 4. 已定位并可复现的时序缺陷（FACT，主机红绿）

原两次平板失败的**界面原文**（`checks/tablet-stop-timeout{,-2}.xml`，只读引用）：
- 失败 A：`清理超时或失败：UNKNOWN：保活停止尚未确认，原 FGS 调用可能仍在执行…清理未完成：等待超时`
- 失败 B：`清理超时或失败：清理未完成：等待超时`（且事后仍有 pi PID 与前台服务，直到强制复位）

本轮在候选源码上新增受控红例 `after-images/test/runtime/r9_stop_budget_test.dart`：
让 `stopForeground` 在平台侧延迟 1200 ms 后正常完成。**基线 `317c5bdb…` 直接复现出与平板失败 A 逐字相同的错误串**
（见 `evidence/host/r9-test-red.log`）；修复后用例转绿（`evidence/host/r9-test-green.log`）。

根因（INFERENCE，依据代码与红例）：
1. `stop()/restart()/forceReset()` 原在**点击瞬间**建 3 s deadline，再排入串行 lane；若前面有 start 尾段
   或其他 lane 动作，排队时间被计入清理预算 ⇒ 清理开始时剩余预算可能已接近 0，`_bounded` 立即
   `清理未完成：等待超时`，根进程尚未收到 kill（与失败 B 的"仍有 pi 进程"一致）。
2. 补偿副作用（marker 删除、`stopForeground`）继承被吃掉后的 deadline，且单步上限 `_minBudget` ≤ 1 s；
   Android `FgsCompletion` 的**完成契约是 2000 ms**（`FgsCompletion.kt:15`），Dart 侧 1 s 等待可先超时 ⇒
   进程已停止、FGS 稍后才真正停止，却报 `UNKNOWN：保活停止尚未确认`（与失败 A 一致）。

## 5. 修复（最小改动，1 个文件 + 1 个新测试）

补丁：`patches/R9-stop-budget.patch`（对 R8 后像 `317c5bdb…` 基线，`check/apply` 均 0，
后像 `6fbca24543a10187d5900fd787ee2b15369e0fae661007d5bd9a6918e46cfb79`）。

1. **deadline 改为在 lane 内取时**：`stop()`、`restart()`、`forceReset()` 的 3 s 预算从
   "入队时刻"改为"真正执行时刻"，排队等待不再消耗清理预算（根进程 kill 仍有 3 s 预算）。
2. **副作用独立预算**：marker 删除固定 1 s；`stopForeground` 固定 3 s（覆盖 `FgsCompletion` 的 2 s 完成契约 + 余量）。

**未做**：未放宽终止流程本身的 3 s；未改红例判据；未改 `FgsCompletion` 或 Android 侧代码。

## 6. 验证（FACT）

- `dart analyze lib`：**No issues found**（`evidence/host/r9-analyze-lib.log`）。
- 红例：基线失败、修复后通过（两份日志见上）。
- 相关运行测试：`flutter test` 6 个文件 **69 项全部通过**
  （`r8_recheck_cleanup_test`、`orphan_review_test`、`orphan_cleanup_strict_test`、
  `engine_lifecycle_test`、`engine_readiness_test`、`r9_stop_budget_test`；`evidence/host/r9-regression.log`）。
- 项目原逻辑套件 `tools/run-logic-tests.ps1`：**64/64 全部通过**（`evidence/host/r9-logic-suite.log` 结尾
  `逻辑测试：64/64 全部通过`，exit 0）。
- 构建：`flutter build apk --debug --target-platform android-arm64 --no-pub` 成功；
  APK 192,914,113 B / `5e01c5016ef9b0849c8a349cc01a569f6f652561b58d2a5063a3e1c6c56d3d76`；
  ZIP 完整；5 个引擎资产哈希与 `INPUTS.json` 完全一致（`checks/BUILD-RESULT-R9.json`）。
- 安装与设备同包验证：`adb install -r` 成功；设备 `base.apk` 哈希 = 构建物 = 归档物（三者相同）。
- 平板复验（2 轮独立代际，`evidence/device/verify-20261107-172823.jsonl` + 截图）：
  - 启动后：`status=running`、子进程 `pi`（PPID=App PID）、`EngineForegroundService` 存在；
  - 停止后：`status=stopped`、`cleanupError=null`、pi 子进程消失、`ServiceRecord` 消失；
  - 两轮分别出现 `pi` PID 32305 / 32449（独立代际），均干净停止。

## 7. UNKNOWN / 开放项（不得当作已关闭）

- **UNKNOWN**：平板原始两次 `清理超时` 的直接根因。本轮 12 次以上启动/停止（含首次装资产、首次运行弹窗路径）
  均未复现；修复只证明"与失败 A 逐字同签名"的时序缺陷在受控红例中被消除，**不等于原始两次失败已被设备复证关闭**。
- **UNKNOWN**：六个 pi 扩展逐包主功能。测试包当前 `扩展 ×0`（未登记任何扩展），本轮未构造扩展夹具，
  故无同包证据；pi-lens/LSP 子进程出现与停止后父子身份同样未验证。
- **UNKNOWN**：手机侧、正式包同签名覆盖升级与恢复（未安装正式包、未动正式包与用户数据）。
- **UNKNOWN**：二期文档预览与送模型链路（本轮未涉及）。
- **行为变化（已评估）**：在"副作用通道被挂起"的异常场景，停止最多多等 2 秒（固定 3 s FGS 预算）；
  原有 `fgs_timeout_keeps_running_but_blocks_unsafe_replacement` 等用例仍通过。
- **残留**：上一 worker 的 `trace-build` 目录未清理（证据已归档，归属他人）；本任务根 `D:\PiAndroidTemp\workspaces\DS2-r9-20261107-11f606` 证据齐全，未删除。

## 8. 交付清单

- `patches/R9-stop-budget.patch` — 产品补丁（engine_service.dart）
- `after-images/lib/engine_service.dart` — 后像（`6fbca245…`）
- `after-images/test/runtime/r9_stop_budget_test.dart` — 新增受控红绿用例
- `artifacts/pipocket-r9-debug.apk` — 绑定本修复的非诊断独立调试包（`5e01c501…`）
- `checks/BUILD-RESULT-R9.json`、`checks/INSTALL-VALIDATION.json`、`checks/SHA256.json`
- `evidence/device/` — 设备证据（弹窗、verify jsonl/截图、复查日志）
- `evidence/host/` — 红/绿/回归/analyze/build/logic 日志
- `evidence/trace-build/` — 上一轮 trace-build 归档（含逐文件哈希清单）

## 9. AVD 续测（2026-11-07 18:00–18:35，模拟器）

**FACT**：复用既有 AVD `lead_r8_7f3a9b`（API 36 / x86_64 / 4GB RAM / 端口 5610，`-no-window -no-snapshot`），
未新建模拟器；设备为 `emulator-5610`，屏幕 1080×2400；平板已由用户带离（ADB 只剩模拟器）。

**FACT**：AVD 持久数据中已有 `npm:pi-lens@4.4.8`、矩阵夹具 `lead-r8-matrix.ts`、`run-id/nonce` 与
`sample.ts`，引擎启动后 `session_start` 自动执行矩阵（13 工具、LSP Active）。开始测试时在装 APK 为
**`D9C529D1…`（即平板两次失败的同一候选包）**，随后安装诊断包 `A63AF252…` 用于阶段计时。

**FACT（基线 D9C529 实测，VM service 驱动、不依赖 UI）**：
- 矩阵活跃且 LSP 子进程存在时停止：停止耗时 **0.96 / 1.27 / 1.33 / 1.69 / 1.94 / 2.13 / 2.20 s**，
  全部 `cleanupError=null`，pi 子进程与 `EngineForegroundService` 均消失。
- 主机 12 进程 CPU 负载下：1.94 s 成功；另有一次 stop 在 60 s 内**未收敛且无 cleanupError**
  （状态仍 running、无 `stop_clicked` LEADTRACE 标记）——**未定级异常**，见 `evidence/avd/emu-repro-load-*.jsonl` 第 3 次。
- 诊断包 LEADTRACE 阶段耗时（`evidence/avd/emu-repro-load-181744.jsonl`）：TERM→退出 **167–784 ms**、
  reap **3.5–247 ms**、marker **2.8–644 ms**、abort 等待 **327–450 ms**，均低于各自预算。
- start 后 0.5 s 内 stop（start 仍在准备）：`清理超时或失败：准备未完成：底层准备操作仍在执行…`
  ——与平板两次失败**不是同一签名**。

**FACT（结论）**：平板两次失败的签名（`UNKNOWN：保活停止尚未确认…` / `清理未完成：等待超时`）在 AVD 上
**仍未复现**。AVD 的 ARM 转译明显更慢（单次停止 1–2.2 s，平板为 0.34 s），但仍在 3 s 预算内。

**下一步（未做，保持 UNKNOWN）**：在 AVD 装 R9 修复包做同条件对照；构造"start 尾段占用 lane"的确定性场景
验证 deadline 锚定；六扩展逐包复验（当前仅 `pi-lens` 登记，其余五个未安装）。

## 10. 平板 R9 复验（2026-11-08 00:00–00:35，实体平板 02888C1205441540）

**FACT（环境）**：AVD 已 `emu kill` 关闭（ADB 只剩实体平板）。平板侧安装 R9 APK：
MIUI 需先开启「USB调试（安全设置）」并点掉"继续安装"确认，**安装成功**；构建物 / 归档物 / 平板拉回
`base.apk` **三处哈希相同** = `5e01c5016ef9b0849c8a349cc01a569f6f652561b58d2a5063a3e1c6c56d3d76`
（192,914,113 B）。新装引擎资产成功（`assetVersion 17 / files 6422`）。

**FACT（矩阵与真实 LSP 子进程）**：向新包注入矩阵夹具（`ds2-probe-r9matrix.ts`，sha `a3237280…`，
与 R8 harness 同文件）、`engine_args.json`（extension + `DS6_PROJECT_ROOT`）、`sample.ts`
（sha `d68fa688…`）、`workspace.current` = App 私有项目目录（引擎 cwd = 项目目录）。引擎启动后
`session_start` 自动选 faux 模型并跑矩阵：实测 **21 条 tool_result**，并拉起 LSP 子进程
（`libnode.so`）与 `ast-grep`。

**FACT（停止：LSP 子进程存活时，两轮独立重启）**：
- 第 1 轮：pre_stop children = `[libnode.so 6695]`、tools=21、前台服务存在 → 停止耗时 **0.727 s**；
  `status=stopped`、`cleanupError=null`、LSP 子进程消失、`EngineForegroundService` 消失。
- 第 2 轮（重启后再次跑矩阵）：children = `[libnode.so 6957]`、tools=21 → 停止 **0.712 s**，同样全清。
- 另两轮基础循环（无矩阵）：停止 0.99 / 0.90 s；`pi` 子进程（PID 3381/3848）与前台服务均消失。
- 收尾：无 `pi`/`libnode`/`ast-grep` 残留、无前台服务；`accelerometer_rotation=1`。

**FACT（结论）**：R9 修复包在实体平板上、**矩阵活跃且真实 LSP 子进程存活**时仍能干净停止并回收子进程；
这与此前 UNKNOWN 中的「原始候选在有真实 LSP 子进程时的关闭与恢复」不同——该条件现已有同包设备证据（R9 包）。

**UNKNOWN（仍未关闭）**：① 平板原始两次超时的两种签名（`UNKNOWN：保活停止尚未确认…` /
`清理未完成：等待超时`）仍未复现；② 六扩展中只有 `pi-lens` 已登记并实测，其余五个未安装验证；
③ 手机、正式覆盖升级/恢复、二期文档预览与送模型仍未涉及。
