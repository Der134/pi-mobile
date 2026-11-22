# 运行时审查补充：stop 的 300ms 窗口与启动期间进入工作区

## 1. 本批覆盖率

**FACT**：新增 5 个用例，各重复 5 次，共 25 次有效执行；exit 均为 0、stderr 均为空，无 SKIP，所有断言与清理标记完整。两种目标交错各复现 5/5，三种正常对照各完成 5/5。证据：`results.json`、`verification.json:2`。此前 45 次结果原样保留在相邻 `runtime-races-2026-11-03` 目录，没有混入本次计数。

**FACT**：沿用用户 ZIP、Dart 3.13.4 windows_x64、平台依赖替身和 Process 适配器。测试副本只替换 EngineService 的 Process 导入；生产方法体未改，其余 8 个源码按字节复制。9 个工作区源码与原 ZIP 全部相同，生产仓库受跟踪文件状态为空；ZIP 哈希仍为 `a9d372f02b4bbc28f44d903ce48cf867adbbf889776919aea1789bd5c146d490`。证据：`source-manifest.json`、`verification.json`、`environment.json`。

**FACT**：此次 25 次均使用进程替身，记录真实原方法调用适配器的 kill 目标和 workingDirectory 参数；未运行真实 Node/pi、模型或 Android 服务。`oldAlive` / `newAlive`、`foreground` 是替身状态，不能用作真实系统进程、僵尸进程或通知栏的证据。

**FACT**：stop 使用生产代码原有的真实 300ms Timer，没有修改或加速时间。测试先观察 abort 已写入，再调用新 start；断言新 start 在旧 stop 返回前已完成，排除了错过测试窗口却误记成功。工作区交错只暂停 `supportDir` 或 `nativeLibraryDir` 的 Future，不改 cwd 取值语句或 `enterWorkspace` 分支。

**FACT**：工作区 A/B 是系统临时目录中的真实可读写目录。为通过安卓路径形状检查，Windows 测试使用当前盘根路径 `/Users/...`；先断言它与带盘符的临时目录解析为同一真实目录，再执行原 `WorkspaceManager.validate()` 的读写探针，并断言探针删除。未绕过路径校验、未读写平板用户目录。证据：`harness.dart`、`trace.log:241`。

**ASSUMPTION**：进程替身对 abort 保持存活，kill 指向谁就结束谁；无模型调用、无信号拒绝或响应超时注入。这些条件用于暴露客户端引用与异步顺序，不代表测量了真实 pi 的退出概率。若真实旧进程在窗口内自行退出，其后果可能不同，需另行验证。

| 用例 | 断言 | FACT 结果 | 首次逐次日志 |
|---|---|---|---|
| `serial_control` | 等待 stop 完成再 start；只 kill 旧进程，新进程保持 running | 5/5 | `trace.log:1` |
| `stop_restart_in_delay` | abort 后、300ms 结束前完成新 start；记录 kill 目标及最终状态 | 5/5 复现 R04-C | `trace.log:111` |
| `enter_before_start` | 启动前选择 B，实际传给 Process.start 的 cwd=B，工作区=B | 5/5 | `trace.log:241` |
| `enter_before_cwd_capture` | start 暂停在 supportDir、尚未取 cwd；选择 B 后恢复 | 5/5，cwd=B、工作区=B | `trace.log:341` |
| `enter_after_cwd_capture` | start 已取 cwd=A，暂停在 nativeLibraryDir；选择 B 后恢复 | 5/5，启动参数 cwd=A、工作区=B | `trace.log:446` |

## 2. 更新后的问题清单

**INFERENCE**：严重级别为建议；受控条件下的 5/5 不等于日常发生率。本轮没有证明 P0、真实用户文件损坏或真实系统僵尸进程。

| ID | 级别 | 位置（原始源码） | 问题 | 证据/调用链 | 触发条件与影响 | 修复方向 | 已知/新 |
|---|---|---|---|---|---|---|---|
| R04-C | P1 建议，归入 R04 | `app/lib/engine_service.dart:270`、`:344`、`:764`、`:774`、`:775`、`:777` | **FACT**：旧 stop 在等待结束后使用已指向新进程的 `_proc`，kill 目标错误 | stopped → abort(1000) → 等待中 start(1001) 完成 → kill(1001) → crashed；`trace.log:111`，5/5 | **FACT**：唯一 kill 目标是 1001；1000 未被 kill 且替身仍 alive，1001 已退出；status=crashed、foreground=false，后续 RPC 被拒绝“引擎未运行”。**INFERENCE**：同类真实交错可能导致新引擎被停止、旧引擎未被清理；发生率未知 | stop 捕获并只处理自己的进程；等待期间阻止或串行化新启动；清空句柄及前台服务清理也必须检查当前进程身份，仅替换 kill 一行不足以完整修复 | 既有 R04 的新变体证据；上一轮测试缺口已补齐 |
| R05-start | P2 建议，归入工作区一致性问题 | `app/lib/engine_service.dart:285`、`:296`、`:347`；`app/lib/session_manager.dart:449`、`:451`、`:453`、`:455` | **FACT**：已捕获的启动 cwd 与随后设置的工作区不一致 | 启动捕获 A → 暂停 nativeLibraryDir → enterWorkspace(B) → 写 currentPath/override=B → 非 running 分支返回 → 恢复启动，使用 A；`trace.log:446`，5/5 | **FACT**：进程适配器收到 workingDirectory=A；currentPath/override=B；无 switch_session 命令，enteredPath=null。返回文案明确是“已设为工作区（引擎下次启动生效）”，不是“已进入 B”。**INFERENCE**：若界面把 currentPath 当作当前运行目录，可能误导后续操作；本轮未证明工具真的在错误目录写文件 | 明确处理 starting：等待启动完成再切换，或使旧启动失效后按 B 启动；若允许仅预设下次启动，则必须区分当前运行目录与下次目录，不让它们共用“当前工作区”口径 | 新增启动时序证据；不同于上一轮两次 switchSession 互相覆盖 |

### R04-C 首次运行的时间顺序

**FACT**（`trace.log:111`）：

```text
t=79ms   status=stopped；随后 abort 发给 1000
t=88ms   在旧 stop 等待中启动新进程
t=108ms  新 start 已完成，pid=1001，旧 stop 尚未返回
          kill pid=1001；exit pid=1001
t=382ms  status=crashed
t=384ms  旧 stop 返回
          oldAlive=true newAlive=false killed=[1001]
          后续 RPC 报“引擎未运行”
```

**FACT**：`engine_service.dart:775` 的 kill 使用共享字段，`:777` 又无条件清空共享字段，退出回调还会处理全局状态。**INFERENCE**：问题结论从“旧退出可能影响新进程”进一步补强为“旧停止操作本身可直接终止新进程”；故修复需覆盖 stop、start 和退出回调的完整归属关系。

### R05-start 的结论边界

**FACT**：同样在 starting 状态选择 B，发生在 cwd 捕获前时，本次启动使用 B；发生在 cwd 捕获后时，本次启动仍使用 A。两组只改变挂起点，分别 5/5 稳定出现一致/分歧，见 `trace.log:341`、`:446`。

**INFERENCE**：这将触发窗口定位到 `EngineService.start` 的 cwd 捕获之后、对外变为 running 之前。返回文案已经说明“下次启动生效”，因此不能将结果称作虚假“已进入”成功；真正需要处理的是 starting 状态下的工作区提交策略，以及运行目录与配置目录是否允许分离。

**UNKNOWN**：UI 是否禁止启动期间选择工作区、是否分别显示运行目录与待生效目录；需要检查所有真实入口或独立界面测试才能判断用户可达性。本轮没有扩展为界面审查。

## 3. 剩余测试缺口

以下均为 **UNKNOWN**，需以下证据才能补齐：

| 优先级 | 用例 | 断言/证据 |
|---|---|---|
| P1 | `android_stop_restart_overlap` | 安卓隔离安装使用真实子进程，记录两个 pid、kill 目标、最终存活情况与真实前台服务；验证 stop 期间重启的实际可达性 |
| P2 | `workspace_ui_change_while_starting` | 界面操作是否可进入同一窗口；运行 cwd、显示目录和持久化目录是否一致或明确区分 |
| P2 | `enter_workspace_after_start_ready` | 实际 pi 切换会话或重启兜底后，cwd 最终采用 B；本轮只测 starting 前后边界，未执行真实 pi |
| P2 | `enter_workspace_during_start_failure` | 选择 B 后启动失败，检查是否保留准确的待生效状态及错误信息 |

**FACT**：此前末帧、会话切换失败/超时等其他缺口未在本轮重跑或补测，不能因本轮 25 次断言完成而将它们标为已覆盖。

## 4. 复跑、清理与交付边界

```powershell
python F:\workspace\pi-mobile\_scratch\runtime-races-2026-11-03-followup\run.py
python F:\workspace\pi-mobile\_scratch\runtime-races-2026-11-03-followup\summarize.py
```

**FACT**：脚本使用已有 Python/Dart，不安装第三方库、不访问网络、不执行 ADB 或模型调用。结果写本证据目录；运行夹具写系统临时目录，完成后清理。复跑前如需保留现有结果，应复制结果文件到新的证据目录。

**FACT**：独立收尾核验临时目录残留=0、测试 Dart 进程残留=0（`cleanup-verification.json`）；夹具哈希及 Dart 版本见 `environment.json`。本轮生产代码、APK、平板数据均未修改。

**INFERENCE / 复盘**：本轮正常对照将 R05-start 定位到具体异步边界，真实 300ms 等待与“新启动先完成”的断言避免把未进入窗口的运行记作复现。现有证据纪律已覆盖这些要求，无需新增 AGENTS 规则。未修改长期记忆。
