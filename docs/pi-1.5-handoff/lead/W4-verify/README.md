# Lead 独立复核：W4 宿主补丁（app-proto.patch）

日期：2026-11-05（Asia/Singapore，跨零点）。范围：Lead 亲自在隔离副本复跑补丁应用、静态分析与逻辑测试，并核对补丁与 `files/` 副本一致性。未改 pipocket 跟踪文件，未应用补丁到共享仓库，未构建 APK，未操作设备，无模型/计费调用。

## 输入绑定（FACT）

| 项 | 值 | 依据 |
|---|---|---|
| 根 HEAD | `69ec483749f2139a548b6e2de4df968ca04e81b9` | 复核时采样 |
| pipocket HEAD | `7182ed947b97aba909dd39858d0ac0455b53262f` | 复核时采样；跟踪文件修改 0 |
| 补丁 | `docs/pi-1.5-handoff/W4/patches/app-proto/app-proto.patch`，68,958 B | 实测 SHA256 **dfbd73d2392908052f676183ed6f18db622064b88db4c4e55ba602419d273e0c** |
| 基线 | pipocket HEAD 7182ed9；17 文件（9 lib + 5 test + 3 fixture） | 补丁 stat |

## 实际操作与结果（FACT）

| 步骤 | 命令 / 环境 | 退出码 | 结果 |
|---|---|---|---|
| 1. 复制跟踪文件 | `git -C pipocket ls-files app tools`（265 文件）+ `app/.dart_tool/package_config.json` → `%TEMP%/lead-w4-verify-20261104` | 0 | 隔离副本建立 |
| 2. 补丁可应用性（共享仓库只检查） | `git -C F:/workspace/pi-mobile/pipocket apply --check <patch>` | **0** | 未应用；pipocket `status` 跟踪修改 0 |
| 3. 补丁应用（隔离副本） | 在隔离副本 `git apply` | **0** | 17 文件全部写入 |
| 4. 静态分析 | `dart analyze`（隔离 app，Dart 3.13.4） | **0** | `No issues found!`（[lead-analyze.log](lead-analyze.log)） |
| 5. 逻辑测试 | `powershell -File tools/run-logic-tests.ps1`（隔离副本，62 文件） | **0** | **62/62 全部通过**（[lead-logic-tests.log](lead-logic-tests.log)） |
| 6. 补丁文件一致性 | 17 个改动文件 vs `patches/app-proto/files/` 副本，CRLF→LF 归一化后逐字节比较 | 0 | **17/17 内容一致**（0 mismatch） |
| 7. 共享仓库状态 | `git -C pipocket status --porcelain`（跟踪项） | 0 | 0 条；补丁未写入共享仓库 |

**FACT（行尾说明）**：系统 `core.autocrlf=true`（`git config --system`），pipocket 仓库亦为 `true`；工作树本身混合行尾（17 个目标文件中 `chat_page.dart` 2901 行、`settings_manager.dart` 380 行为 CRLF，其余为 LF；新建文件在仓库中不存在）。因此隔离副本直接 `git apply` 后，被改文件在工作树呈现 CRLF，而 `files/` 副本为 LF：**字节哈希不同、归一化内容一致**。W6 合并时若要对 `files/SHA256.json` 做字节核对，应使用 `git -c core.autocrlf=false apply` 或先做 CRLF→LF 归一化；对共享仓库的 `git apply --check` 已退出 0，说明按仓库当前配置可应用。

## 结论与边界

- **FACT**：补丁对 pipocket HEAD 可应用；隔离副本 `dart analyze` 0、`run-logic-tests.ps1` 62/62；与交付的 `files/` 副本内容一致。补丁自身与处理后的工作树均未提交、未写入共享仓库。
- **INFERENCE**：可作为 W6-A 合并输入；合并时按上面行尾说明处理哈希核对。
- **UNKNOWN**：Flutter 运行时（本机 `flutter test` 起不来）、真机/模拟器设备行为、W6-A 的实际集成构建与装机均未由本复核覆盖；不得据此写设备 PASS。
- **UNKNOWN**：`C:/Users/12648/.pi/agent/models.json` 于 22:48:57 被创建/改写的归属仍未知（W1 十个 guard 全部 MATCH；w4-proto/w4-pack/w4-e3 均否认触碰，见各自交接）；本复核未读取其内容。

证据日志：[lead-analyze.log](lead-analyze.log)、[lead-logic-tests.log](lead-logic-tests.log)。临时副本 `%TEMP%/lead-w4-verify-20261104` 保留供追溯（未删除）。

## 补丁 v2（复核 MAJOR 修复后）独立复核（2026-11-05 00:35 前后）

**FACT**：w4-proto 按 [W4-review](../../W4-review/REVIEW.md) 的 MAJOR-1（web-access 提示读错 `path`）/ MAJOR-2（`/curator` 误判为浏览器降级）与 4 项 MINOR 生成补丁 v2：`app-proto.patch` 72,370 B / **sha256 `ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282`**（v1 `dfbd73d2…` 保留于报告作为历史值）；17 文件不变；`files/SHA256.json` 已刷新（`a5e5ddf2…564566`，注明 LF 归一/EOL 口径）。

| 步骤 | 命令 / 环境 | 退出码 | 结果 |
|---|---|---|---|
| 补丁可应用性（共享仓库） | `git -C pipocket apply --check <v2 patch>` | **0** | 未应用；pipocket tracked 0 |
| 隔离副本应用 | 265 跟踪文件 + package_config → `%TEMP%/lead-w4-verify-v2`；`git apply`（两次 check+apply） | **0 / 0** | 17 文件写入 |
| 静态分析 | `dart analyze`（隔离 app） | **0** | `No issues found!`（[lead-analyze-v2.log](lead-analyze-v2.log)） |
| 逻辑测试 | `tools/run-logic-tests.ps1`（隔离副本） | **0** | **62/62 全部通过**（[lead-logic-tests-v2.log](lead-logic-tests-v2.log)） |
| 文件内容一致性 | 隔离应用结果 vs `files/` 副本，CRLF→LF 归一 | 0 | **17/17 一致（0 mismatch）** |
| 共享仓库状态 | `git -C pipocket status -uno` | 0 | tracked 修改 0 |

**FACT（v2 修复内容核验）**：`chat_page` 改读 `commandPathOf(hitCmd)`，`sourceInfo.path` 优先、顶层 `path` 仅兜底；`local_commands_test` 改为真实 `get_commands` 条目形状（无顶层 path）的契约测试，12 断言；`webAccessAndroidHint` 仅对 `/websearch` 生效，`/curator` 返回 null（源码依据 pi-web-access 0.46.0 index.ts:2573-2613，只切 workflow 配置）。v1 的 MAJOR 已关闭。

**FACT（设备证据边界）**：w4-e3 设备行为证据绑定 v1 补丁（`dfbd73d2…`）；v2 只改 Android 提示路径/语义与文档，未影响 E3 已测的 widgetKey/ANSI/editorText/dialog 宿主行为，但 **设备未复测 v2** ⇒ 交 W6-A 用正式包回归。
