# Pi Mobile — 项目交接与进度基线（HANDOFF）

> **维护规则**：由 Leader 在完成每个阶段后更新，只记录高价值事实；实质陈述按根 `AGENTS.md` §5.7 标注。
> **最后更新**：2026-11-21 01:30 +0800 ｜ **当前负责分支**：`pipocket/fix/takeover-stabilization`

---

## 1. 项目快照

- **FACT（项目定位）**：PiPocket 是 Android 平板/手机上的本机 pi coding agent Flutter 客户端；内嵌 ARM64 Node 与 pi，经子进程 stdin/stdout 以 JSONL RPC 通信，不依赖远程桥接（`PROJECT.md:8-16,82-110`）。
- **FACT（版本）**：当前源码版本为 `1.4.4+253`，包名 `com.pipocket.pipoc`，内嵌 pi 1.3.0 / assetVersion 12（`pipocket/app/pubspec.yaml:19`；`pipocket/app/assets/engine/engine_manifest.json:1`）。
- **FACT（技术栈）**：Flutter/Dart、StatefulWidget/ValueNotifier/广播 Stream；目标设备为 Xiaomi Pad 7S Pro 与 OPPO PMA110（`PROJECT.md:169-198`）。
- **FACT（核心入口）**：应用入口 `pipocket/app/lib/main.dart`；四个主页面在 `Shell` 中以 `IndexedStack` 保留状态；引擎边界为 `app/lib/engine_service.dart`，会话与设置分别由 `session_manager.dart`、`settings_manager.dart` 管理（`PI-MOBILE-LEADER-HANDOFF-2026-11-20.md:100-142`）。
- **FACT（测试入口）**：逻辑测试定义于 `pipocket/tools/run-logic-tests.ps1`，runtime 入口为 `tools/run-runtime-tests.py`，静态分析使用 Dart SDK `analyze`；所有 Android/Flutter 工具进程须经 `docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd`。
- **FACT（PowerShell 版本）**：用户于 2026-11-20 要求 Leader 与所有子 Agent 以后只使用 PowerShell 7 的 `pwsh.exe`，禁止使用 `powershell.exe`／PowerShell 5；本机 `pwsh.exe` 实测为 7.6.10。后续最终验收命令须用 PowerShell 7 重跑并记录版本。

## 2. 当前工作区基线

- **FACT（根仓库）**：`master@69ec483749f2139a548b6e2de4df968ca04e81b9`；接管时有 15 条 tracked 修改及大量未跟踪内容，可能属于用户或其他 worker，禁止清理、批量恢复或覆盖（本轮 `git status`）。
- **FACT（代码基线）**：修复分支从 `main@7182ed947b97aba909dd39858d0ac0455b53262f` 创建；创建时 tracked 修改为 0，53 条 status 条目全部位于既有 `verification/`（本轮 `git status`）。
- **FACT（分支边界）**：用户于 2026-11-20 回复“继续”后，Leader 创建 `fix/takeover-stabilization`；尚未创建提交或推送。
- **FACT（当前构建）**：Flutter `.home` 路线两次失败后，Gradle `:app:assembleDebug` 一次成功（`BUILD SUCCESSFUL in 1m 48s`）。独立候选为 `D:\PiAndroidTemp\workspaces\leader-stabilization-20261120-device-01\candidate\app-debug.apk`，141,823,075 B，SHA-256 `C41C6BE780E5EF8F0B81D2F45E05947F2777B7AE12F163EA27C9C8B954147B26`；包/版本 `com.pipocket.pipoc.debug / 1.4.4-debug /253`，debuggable=true、仅 arm64-v8a、Android Debug 证书、ZIP完整。镜像 `local.properties` 已逐字节恢复 release 配置；构建物与候选哈希一致。
- **FACT（当前设备）**：平板 `02888C1205441540`。用户通过系统安装器手动安装 Flutter 正式构建的 debug APK（sha256 `49C9B20B…`），首启资产正常安装（7259 文件）。VM service 连接成功（`.home` 路径修复后 `flutter run` 正常发现）。**设备验证 PASS**：R10 三档（0.15/0.3/0.6s）start→stop 全部 `canStart=true`、`cleanupError=null`；R9 正常 start→running→stop→stopped；R12 四类弹窗 select=`probe-opt-A`、input=`probe-typed-input`、confirm=`true`、editor=`probe-editor-edited`，无 disposed 异常。收尾：引擎停止、probe 文件全删、engine_args 清除、空态复读通过、Flutter 宿主已退出。正式包未覆盖。

## 3. 团队分工

| 角色 `name` | 职责 | 当前状态 |
|---|---|---|
| `explorer` | 只读扫描架构、现有实现、git 历史、issue 与既有证据；结论必须由 Leader 回源 | **FACT**：已完成 R10 基线、DS2证据及无 adb 的 Flutter VM 路径复核 |
| `debugger` | 每次负责一个 Bug：先取得当前基线 RED，再最小修复并取得 GREEN；不顺手重构 | **FACT**：R10/R9/R12 本地红绿完成；设备 VM 连接受阻，探针零覆盖并已收口 UNKNOWN |
| `builder` | 仅按批准方案实现新功能，不承担本轮热修，不扩大需求 | **FACT**：独立 debug 候选已构建、静态校验并归档，未修改源码 |
| `reviewer` | 独立审查 Diff，重跑 analyze/runtime/构建并核对真实证据；没有证据不写 PASS | **FACT**：累计三项修复本地 ACCEPT；debug 安装与首启冒烟 ACCEPT，设备探针未执行 |

**INFERENCE（调度约束）**：R10、R9 同改 `engine_service.dart`，必须串行；每项接收后再进入下一项，R12 随后处理。不得把 DS2 隔离树或旧补丁直接当成当前分支证据。

## 4. 架构要点与硬约束

- **FACT**：引擎进程只由 `EngineService` 管；常驻 `--mode rpc` 与一次性 CLI 不得混用（根 `AGENTS.md` §5.1）。
- **FACT**：配置写入归口 `SettingsManager`；工作区链路固定为 `WorkspaceManager → EngineService.cwdOverride → SessionManager.enterWorkspace()`。
- **FACT**：`/` 开头的本地命令不得误发给模型；真实模型/付费实验需另行授权，禁止读取或导出 API Key、`auth.json` secret。
- **FACT**：构建必须前台运行并使用既定镜像；构建成功后必须核对明确成功输出与哈希，失败时旧 APK 不得复制交付（根 `AGENTS.md` §5.2）。
- **FACT**：设备自动化禁止系统返回键；每次点击前重新 dump，并记录前台包名和截图尺寸。用户已针对本轮平板操作明确解除“前台不是目标 App 即停止”的限制，该授权不外推到其他设备或后续任务（用户指令，2026-11-20）。

## 5. Bug 修复追踪

| ID | 现象摘要 | 定位坐标 / 根因 | 状态 | 验证证据 |
| :--- | :--- | :--- | :--- | :--- |
| R10 | 启动准备中停止后可能滞留 `stopping` | preparations 快照有界等待+复查 | **FACT**：本地+设备 PASS | 主机 39/39（含补测）；设备三档 canStart=true、cleanupError=null |
| R9 | 停止/清理预算在 lane 排队中耗尽 | deadline 移入 lane；marker 1s / FGS 3s | **FACT**：本地+设备 PASS | 主机 39/39（含 marker 门控+restart/forceReset 补测）；设备正常启停 PASS。慢 marker 主机已覆盖 |
| R12 | input controller 退场动画期间已释放 | `_InputDialog` State 持有+释放 | **FACT**：本地+设备 PASS | 主机 2/2（含取消）；设备四类弹窗全正确返回，无 disposed 异常 |

## 6. 验证与发布门

- **FACT**：explorer 已确认 DS2-R10 历史证据来自另一隔离 rebuild/R9 后像，不能视为当前 `7182ed9` 的验证结果（`DS2-R10/evidence/host/r10-test-red.log`；`DS2-R10/checks/BUILD-RESULT-R10.json`）。
- **FACT**：R10/R9/R12 均取得当前基线 RED、修复 GREEN、reviewer 独立验收和**设备验证 PASS**。最终累计完整 runtime **143/143**（含补测 5 条）、逻辑58/58、analyze0。
- **FACT**：设备验证通过 Flutter VM service（`.home` 修复后 `flutter run` 正常）：R10 三档 canStart=true；R9 正常启停；R12 四类弹窗正确返回。探针收尾空态复读通过。
- **FACT**：R9 补测已覆盖慢/挂起 marker（独立 1s 预算 + 永不返回超时 forceReset）和 restart/forceReset lane 计时（前序消耗>3s 后目标获完整预算）。R12 取消路径 widget 用例 PASS。
- **UNKNOWN**：正式签名 release 包覆盖升级/回滚、手机矩阵、原始两次”清理超时”直接根因、真实 PID/FGS/marker 系统级独立复核、设备 APK 三方哈希（需 adb pull）仍未闭环。
- **FACT**：归档位于 `docs/pi-1.5-handoff/lead/takeover-stabilization-2026-11-20/`；D盘 originals 保留。镜像 local.properties 已恢复 release。

## 7. 交接日志（仅保留最近 5 条）

- **2026-11-20**：**FACT**：完成只读接管并刷新两层 git 基线；将团队角色固定为 `explorer`、`debugger`、`builder`、`reviewer`。
- **2026-11-20**：**FACT**：用户授权继续并允许 USB 调试屏幕点击安装；创建 `fix/takeover-stabilization` 与独立证据目录 `D:\PiAndroidTemp\workspaces\leader-stabilization-20261120-r10-01`。
- **2026-11-20**：**FACT**：R10 经 reviewer 独立验收为本地 ACCEPT：聚焦 33/33、完整 runtime 135/135、逻辑 58/58（1382 断言）、analyze 0；真机仍 UNKNOWN。R9 debugger 已串行派发。
- **2026-11-20**：**FACT**：R9 经 reviewer 使用 PowerShell 7 独立验收为本地 ACCEPT：聚焦 35/35、完整 runtime 137/137、逻辑 58/58、analyze 0；慢/挂起 marker 与 restart/forceReset 同等排队计时保持 UNKNOWN。R12 debugger 已派发。
- **2026-11-20**：**FACT**：累计 R10+R9+R12 经 reviewer 本地 ACCEPT，最终 runtime 138/138；debug 候选构建、静态校验、安装与首启冒烟通过。Flutter VM 连接未取得目标 isolate，设备探针零覆盖并登记 UNKNOWN；补丁、APK、日志与阻塞证据已归档到 `docs/pi-1.5-handoff/lead/takeover-stabilization-2026-11-20/`。
