# DS2-R12：DeepSeek Flash 实测——扩展调用证据 + 扩展输入弹窗崩溃修复（2026-11-09）

> 前序：[DS2-R11](../DS2-R11/README.md)（六扩展登记/加载面）。本轮用户已配置 provider，指定 **deepseek-flash、关思考**。
> 设备 = 实体平板 `02888C1205441540`；交付 = 本目录（新 APK `bbfd8619…`、补丁、证据）。共享仓库与其他交付未改动。

## 1. 环境与模型（FACT）

- 用户在测试包 `com.pipocket.pipoc.leadrecheck.debug` 的 `pihome/auth.json` 配置了 `deepseek` provider（**key 不落证据、不打印**）；
  `settings.json` 记录 `defaultProvider=deepseek / defaultModel=deepseek-flash / defaultThinkingLevel=off`。
- 会话 JSONL 逐条可证：`model_change → provider=deepseek, modelId=deepseek-flash`、`thinking_level_change → thinkingLevel=off`
  （`evidence/tablet/r12-session-ask-websearch.jsonl`、`r12-session-final.jsonl`）；界面截图显示「deepseek · deepseek-flash」「思考 关」。
- 本轮所有模型回合均使用 deepseek-flash；无其他模型调用。

## 2. 关闭 R11 的两个 UNKNOWN（FACT）

### 2.1 rpiv-ask-user-question（工具调用 + 原生对话框）

| 路径 | 用户操作 | 工具结果（会话 JSONL 原文） | 助手回复 |
|---|---|---|---|
| 单选 | 点「1. Red — warm red」 | `User has answered your questions: "Pick a color?"="Red".` | `You picked Red.` |
| 自定义输入 | 点「3. Type something.」→ 输入 `Purple` → 发送 | `User has answered your questions: "Pick a fruit?"="Purple".` | `You picked "Purple".` |
| 取消 | 点「取消」 | `User declined to answer questions` | `You declined to answer the color question.` |

- 引擎日志有完整协议帧：`[ext-ui select]`（title/options）→ `[ext-ui reply]`（value），见 `evidence/host/*engine.log`。
- 说明（INFERENCE）：RPC 宿主走扩展的 `rpc-fallback`：单选渲染为 App 原生 bottom sheet，多选/自定义走 `ui.input`。

### 2.2 pi-web-access（抓取 + 搜索）

- **fetch_content**：R10 包实测 readable 模式对 example.com 返回可操作错误（"Extracted content appears incomplete… 可开启 Jina Reader fallback"），
  模型自动重试 `mode=raw` **成功**（HTTP 200、577 B、`<title>Example Domain</title>`）；R12 包复测 raw 成功 0.1 s，助手答
  `The page title at https://example.com is "Example Domain".`（`r12-session-fetch2.jsonl`）。
- **web_search**：`{"query":"pi coding agent","numResults":5}` → 工具结果 `**Provider:** exa`；助手给出 top 3：
  `1. Pi Coding Agent — https://pi.dev/`、`2. Pi — https://pi.dev/docs/latest`、`3. Quickstart — …/quickstart`。
- 结论（FACT）：web-access 的检索与抓取链路在真实网络+真实模型回合下可用；readable 模式的降级提示符合扩展设计。

## 3. 本轮新发现：扩展输入弹窗崩溃（FACT，修复前）

- **现象**：ask_user_question → 点「3. Type something.」→ 输入文本 → 点「发送」后，App 出现 Flutter 红屏
  （`Failed assertion: '_dependents.isEmpty': is not true`），UI 树只剩 1 个节点。可复现（两次）。
- **根因**（用 `flutter run --use-application-binary` 捕获到完整堆栈，`evidence/host/r12-flutter-run-full.log`）：
  ```
  EXCEPTION CAUGHT BY WIDGETS LIBRARY
  A TextEditingController was used after being disposed.
  The relevant error-causing widget was: TextField …/lib/extension_ui_host.dart:215:20
  ```
  `_input()` 在 `await showDialog()` 返回后立即 `ctrl.dispose()`，而弹窗退场动画期间 TextField 仍会重建，
  再次访问已释放的 controller → debug 断言 → 红屏；后续 `attached: is not true` 属同一连锁。
- **影响面**（INFERENCE）：release 构建断言被剥离，不会红屏，但"控制器先于路由释放"仍属生命周期错误；
  debug 测试包与 DevTools 调试会被直接打断。修复前证据：`evidence/host/r12-crash-before-fix.txt`、红屏截图 `evidence/tablet/r12-crash2.png`。

## 4. 修复（FACT）

- 补丁 `patches/R12-dialog-controller.patch`（3,827 B，sha `5aa0f4c1eec3e0e7a292f44f256714ae2d25091b8162f20c33bb86ed2fb2cac2`）：
  基线 `extension_ui_host.dart` `c53996c1…` → 后像 `c4c6cf49…`；`git apply --check` / `apply` 均 0，后像逐字节一致。
- 改动只一处：把输入弹窗的 `TextEditingController` 交给新的 `_InputDialog` StatefulWidget 持有，在其 `State.dispose()` 里释放；
  调用方不再在 `showDialog()` 返回后立刻 dispose。
- 验证：`dart analyze lib` → No issues found；运行测试 7 文件 **71/71 通过**（`evidence/host/r12-regression.log`）。

## 5. R12 构建与真机复验（FACT）

| 项目 | 结果 |
|---|---|
| APK | `bbfd86194f7e678750238d4552f362458e46cfab1a3ab9b16bf8e63b2fe3b38f`，192,916,309 B，ZIP 完整，5 引擎资产哈希与基线一致 |
| 三方哈希 | 构建产物 = 归档 `artifacts/pipocket-r12-debug.apk` = 平板拉回 `base.apk`（全 `bbfd8619…`） |
| 修复后·自定义输入 | 「Type something.」→ 输入 `Purple` → 发送：工具成功 16.2 s，结果 `"Pick a fruit?"="Purple"`，助手 `You picked "Purple".`，**无红屏**（`alive=True`） |
| 修复后·取消 | 点「取消」：工具结果 `User declined…`，助手 `You declined…`，**无红屏** |
| 修复后·web-access | fetch_content raw 成功 0.1 s，答 "Example Domain"（R12 包复测） |
| 界面/会话 | 截图 `fix-verify-A-dialog.png / A-input.png / A-final.png / B-dialog.png / B-final.png`；会话 `r12-session-final.jsonl` |

## 6. 收尾（FACT）

- 已移除当轮测试登记：`settings.json` 去 `packages`（复读无该键）；`pihome/extensions` 空；无 `engine_args.json`；
  删除测试产生的 `pihome/web-search-cache`。
- 已停引擎并复读：无 `pi`/`libnode`/`ast-grep` 进程、无 `ServiceRecord`；App 前台正常（31 节点）。
- **保留用户配置**：DeepSeek provider/key 与 `defaultProvider/defaultModel`（用户自己配置，未改动、未导出、未打印）。
- 设备上测试包已升级为 R12（`bbfd8619…`）；正式包 `com.pipocket.pipoc` 1.4.4 与用户数据未触碰；R10/R11 交付未改。

## 7. UNKNOWN

1. **release 构建**下该控制器生命周期问题未实测（无断言不红屏；INFERENCE 认为不崩溃但可能有监听泄漏/重建异常），需 release 包同场景验证。
2. 弹窗超时自动关闭（扩展侧 timeout → 宿主 `_DismissOn` removeRoute）、多选（`multiSelect` 的数字输入路径）、editor 弹窗未逐项实测。
3. 手机端、正式包覆盖升级/恢复、二期文档预览：未涉及。
4. 原始两次「清理超时」根因仍未复现（R9/R10 已关闭两个已证时序缺陷）。
