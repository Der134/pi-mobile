# DS2-R12 工作汇报（2026-11-09）

> 汇报对象：leader。前序：[DS2-R11](../DS2-R11/REPORT.md)。细节与证据索引：[README.md](README.md)。
> 用户已配置 provider，本轮按指定：**deepseek-flash + 思考关**。设备 = 平板 `02888C1205441540`。

## 1. 结论摘要

1. **FACT**：R11 的两个 UNKNOWN 已关闭。`rpiv-ask-user-question` 三条路径（单选/自定义输入/取消）在真实 deepseek-flash 回合下全部跑通，
   工具结果与助手回复可从会话 JSONL 逐条回源；`pi-web-access` 的 `fetch_content`（raw）与 `web_search`（provider=exa，返回 top 3）均成功。
2. **FACT**：发现并复现一个 **扩展输入弹窗崩溃**（debug 包红屏）：`_input()` 在 `showDialog()` 返回后立刻 dispose 控制器，
   退场动画期间 TextField 重建触发 *TextEditingController was used after being disposed*。用 flutter run 捕获到完整堆栈。
3. **FACT**：已修复并真机复验。控制交由 `_InputDialog` State 持有；analyze 干净、运行测试 71/71；R12 APK `bbfd8619…`
   构建/装机/回拉三方哈希一致；修复后自定义输入与取消两条路径均无红屏、结果正确；web-access 在 R12 包复测通过。
4. **FACT**：当轮测试配置已删除并复读空态；**用户 provider/key 未改动、未导出**；正式包与用户数据未触碰。

## 2. 两个 UNKNOWN 的关闭证据（FACT）

| 扩展 | 证据 | 原文（会话 JSONL） |
|---|---|---|
| ask_user_question·单选 | 点 Red | 工具结果 `"Pick a color?"="Red"`；助手 `You picked Red.` |
| ask_user_question·自定义输入 | Type something → `Purple` → 发送 | 工具结果 `"Pick a fruit?"="Purple"`；助手 `You picked "Purple".` |
| ask_user_question·取消 | 点取消 | 工具结果 `User declined to answer questions`；助手 `You declined…` |
| web-access·fetch | `mode=raw` | HTTP 200 / 577 B / `<title>Example Domain</title>`；助手答 "Example Domain" |
| web-access·search | query="pi coding agent" | 工具结果 `**Provider:** exa`；助手列出 pi.dev top 3 |

引擎日志同时保留 `[ext-ui select]`/`[ext-ui reply]` 协议帧；会话记录 `provider=deepseek, modelId=deepseek-flash, thinkingLevel=off`。

## 3. 新发现并修复的崩溃（FACT）

- **复现**：ask_user_question → 「3. Type something.」→ 输入 → 「发送」→ 红屏（UI 树仅 1 节点）；两次复现。
- **根因（堆栈）**：`A TextEditingController was used after being disposed`，error-causing widget = `extension_ui_host.dart:215 TextField`；
  连锁出现 `_dependents.isEmpty`、`attached is not true` 断言。
- **修复**：`_InputDialog` StatefulWidget 持有 controller 并在 `dispose()` 释放（补丁 3,827 B，sha `5aa0f4c1…`）。
- **验证**：analyze 无问题；71/71 运行测试；R12 APK 装机后自定义输入/取消路径均正常（工具 16.2 s 成功，无红屏）。

## 4. 影响面判断（INFERENCE，非 FACT）

release 构建关闭断言，预计不会红屏；但"控制器先于路由释放"仍是生命周期错误，不排除监听泄漏或重建异常。
**因此不能宣称 release 已安全**——需 release 包同场景实测后才能下结论（已列 UNKNOWN）。

## 5. 收尾（FACT）

- 已删当轮测试登记（settings packages）、扩展目录残留、`engine_args`、web-search 缓存；复读空态。
- 已停引擎：无 pi/libnode/ast-grep 进程、无前台服务；App 前台正常。
- 保留用户 DeepSeek provider 配置（未改动、未导出、未打印）；正式包 1.4.4 与用户数据未动；R10/R11 交付未改；共享仓库未改。

## 6. UNKNOWN

1. release 构建同场景未实测（断言剥离后的行为）。
2. 弹窗超时自动关闭、multiSelect 数字输入路径、editor 弹窗未逐项实测。
3. 手机端、正式包覆盖升级/恢复、二期文档预览未涉及。
4. 原始两次「清理超时」根因仍未复现。

## 7. 建议

1. 用 release 包在平板复跑 ask_user_question 三路径，确认无红屏/无泄漏（需 release 测试包或正式包）。
2. 补测弹窗超时与 multiSelect/editor 路径。
3. 若接受本轮补丁，可与 R10 的 prep-stop 修复合并为同一候选包，进入手机端与覆盖升级验证。
