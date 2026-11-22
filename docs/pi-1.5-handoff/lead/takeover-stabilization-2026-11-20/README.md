# Takeover Stabilization — R10 / R9 / R12（2026-11-20）

> 本目录归档累计源码补丁、独立 debug 候选、主机红绿与独立验收日志、安装首启证据及设备 VM 连接阻塞原文。实质陈述按根 `AGENTS.md` §5.7 分类。

## 1. 基线与边界

- **FACT**：代码分支为 `pipocket/fix/takeover-stabilization`，从 `main@7182ed947b97aba909dd39858d0ac0455b53262f` 创建；本轮未提交、未推送。
- **FACT**：累计修改 `app/lib/engine_service.dart`、`app/lib/extension_ui_host.dart`、`app/test/runtime/engine_lifecycle_test.dart`、`issues/INDEX.md`，新增 `app/test/runtime/extension_ui_host_test.dart` 与 ISSUE-100/101/102。
- **FACT**：团队角色使用 `explorer`、`debugger`、`builder`、`reviewer`；所有最终独立验收命令使用 PowerShell 7 `pwsh.exe`，实测版本 7.6.10。用户要求以后 Leader 与所有子 Agent 不再使用 Windows PowerShell 5。
- **FACT**：未调用真实模型、未读取或导出 provider/API Key/`auth.json` secret，未安装或覆盖正式 `com.pipocket.pipoc`，未修改既有 verification 证据。

## 2. 修复与当前基线 RED → GREEN

| 项 | 最小修复 | 当前基线 RED | 修复后及独立验收 |
|---|---|---|---|
| R10 / ISSUE-100 | `_stopInternal` 对 preparations 快照执行 `Future.wait`，使用 cleanup deadline 剩余预算，等待后复查；仍非空保留原错误 | 新增 stop 后 300ms 释放 preparation 用例，实际为“准备未完成” | focused 33/33；reviewer runtime 135/135 |
| R9 / ISSUE-101 | stop/restart/forceReset deadline 移入 lane；marker 固定 1 秒、FGS 固定 3 秒 | lane 排队超旧预算与 FGS 1200ms 两条目标用例失败，其余 33 条通过 | focused 35/35；reviewer 使用 PowerShell 7 runtime 137/137；R10 未回归 |
| R12 / ISSUE-102 | input controller 由 `_InputDialog` State 创建、持有并在自身 `dispose()` 释放；editor 继续复用 `_input` | 退场动画期间 `A TextEditingController was used after being disposed` | focused 1/1，提交结果 `typed-r12`；累计 reviewer runtime 138/138 |

- **FACT**：最终累计 reviewer 结果还包括逻辑 **58/58（1382 条 PASS）**、extension UI **26 条 PASS**、`dart analyze` **No issues found**、`git diff --check` 退出码 0。
- **INFERENCE**：三项修复达到本地代码与测试 ACCEPT；该结论不扩展为设备或正式 release PASS。

## 3. debug 候选构建与静态校验

- **FACT**：Flutter 构建因 Android Studio `.home` 缺失连续两次退出 1，没有复制旧 APK。随后按历史发布闸门使用 Gradle `:app:assembleDebug -Ptarget-platform=android-arm64 --no-daemon`，一次成功：`BUILD SUCCESSFUL in 1m 48s`。
- **FACT**：镜像 `local.properties` 仅在构建期间从 release 临时切为 debug，构建后已逐字节恢复；恢复前后原文件 SHA-256 均为 `BC97A9E74CCEDF357CA40EC0E6C1C84AC73189812EA188D1DB4A8D6068C64034`。

| 项 | FACT |
|---|---|
| 候选 | `artifacts/app-debug.apk` |
| 包 / 版本 | `com.pipocket.pipoc.debug / 1.4.4-debug / 253` |
| 字节数 | 141,823,075 B |
| SHA-256 | `C41C6BE780E5EF8F0B81D2F45E05947F2777B7AE12F163EA27C9C8B954147B26` |
| 构建属性 | debuggable=true；仅 arm64-v8a；Android Debug 证书 |
| ZIP | `zipfile.testzip()` 返回 `None` |
| 三方一致 | 构建镜像产物、D 盘候选、归档 APK 的路径/字节数/SHA-256 均一致 |

- **UNKNOWN**：设备安装后的 `base.apk` 与上述三方 APK 的哈希一致性未验证；缺少符合本轮工具约束的设备回拉证据。

## 4. 安装与首启

- **FACT**：第一次 Android CLI 安装返回 `INSTALL_FAILED_USER_RESTRICTED: Install canceled by user`；第二次执行同一候选安装成功。随后以同一 APK、同一哈希执行指定 `com.pipocket.pipocket.MainActivity` 启动，Android CLI 报告 APK unchanged 并执行同包 delta 部署。
- **FACT**：首启聊天页稳定，截图为 3200×2136，显示“引擎已就绪 / 引擎未运行”，无红屏、白屏、崩溃或异常弹窗。详见 `evidence/device/install/`。
- **INFERENCE**：候选安装与聊天页冒烟 ACCEPT；这不是 R10/R9/R12 的设备行为验证。

## 5. 设备 VM 验证门：UNKNOWN，零覆盖

- **FACT**：公开 `flutter run --use-application-binary` 完成同包部署，但 120 秒未生成可用连接；三次 `flutter attach` 均未取得目标 isolate。第三次日志包含 `HttpException: Connection closed before full header was received`，迟到 `vm-service.uri` 未被当作连接成功证据。
- **FACT**：DDS evaluate canary 未执行；没有写入 canary、probe TS/log、engine extensions 或 PROBE_LOG。R10 三档启停、R9 正常启停/restart、R12 弹窗探针均未执行，结果为 **UNKNOWN / 零覆盖**，不是产品 FAIL。
- **FACT**：四个 Flutter 进程及控制器均已退出；`android run --debug` 曾出现系统 Waiting For Debugger，随后以同一 Android CLI、同一 APK、去掉 `--debug` 恢复正常聊天页。最终目视引擎未运行，见 `evidence/device/evidence/final-restored.png`。
- **UNKNOWN**：真实 pi/libnode/ast-grep PID/PPID、ServiceRecord/FGS、`engine_active` marker 是否消失，缺少设备侧证据；Dart 内部状态也未取得，因此不能写“设备清理通过”。

## 6. 仍未关闭的事项

- **UNKNOWN（R9）**：慢/永不返回 marker 的直接场景；restart/forceReset 与 stop 同等的 lane 排队超过 3 秒直接计时；真实慢 FGS 回执。
- **UNKNOWN（R12）**：独立取消 widget 动态用例、timeout、multiSelect/custom、editor 设备实际改写、release 与设备行为。
- **UNKNOWN（发布）**：正式 release 签名包、覆盖升级/回滚、数据保持、手机矩阵及原始两次“清理超时”的直接根因均未验证。
- **INFERENCE（下一步）**：需先取得能明确区分目标 App 的 VM service/Android MCP 路径，再重跑 R10 三档启停、R9 正常启停与 R12 零模型弹窗探针；不得把连接失败改写成产品失败，也不得用旧 DS2 证据替代当前候选。

## 7. 归档地图与保留策略

- `patches/tracked-changes.patch`：四个 tracked 文件的累计 diff。
- `after-images/`：未跟踪的新 widget 测试与 ISSUE-100/101/102，保留原相对路径。
- `evidence/r10/`、`evidence/r9/`、`evidence/r12/`：当前基线 RED、修复 GREEN、reviewer 独立验收及 PowerShell 7 证据。
- `evidence/device/`：构建静态校验、安装/首启、Flutter 连接失败原文、收尾状态与最终截图。
- `scripts/`：本轮构建校验与 VM 连接尝试脚本；VM 脚本没有产生产品验证结果。
- `MANIFEST.json`：归档文件相对路径、字节数、SHA-256 清单（自身除外）。
- `ARCHIVE-CHECK.json`：APK 三方哈希、ZIP、补丁与 after-image 检查结果。
- **FACT**：D 盘原始工作目录 `leader-stabilization-20261120-r10-01`、`r9-01`、`r12-01`、`device-01` 本轮保留，未删除；后续清理须另按归属和归档复核执行。
