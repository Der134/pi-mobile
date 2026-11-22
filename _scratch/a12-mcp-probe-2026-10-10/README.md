# A12 残余 + B11 真机证据 — MCP 进程级启停 + 入参条（并顺带挖出 ISSUE-087）

> 环境：平板 Xiaomi Pad 7S Pro `02888C1205441540`；对照版本 **v1.2.7/196（before）** 与 **v1.2.8/197（after）**。
> **零成本**：假 key + 设备本地 OpenAI 兼容 mock（L36 方法）驱动工具调用；**不碰用户 MCP 配置**（全程在临时 agent 目录里做引擎级验证，
> App 侧只用 F3 的 `/import` 回放真实会话文件）。

## 1. 方法（可复用）

| 步 | 做法 | 结果（FACT） |
|---|---|---|
| 1 | 写设备本地 **MCP stdio 服务器**（`server.mjs`，newline-delimited JSON-RPC：initialize / tools/list / tools/call），只暴露一个 `echo_text` 工具 | 2,912 B |
| 2 | 写**临时 agent 目录**的 `mcp.json`：`{"mcpServers":{"mcpmock":{"command":"<nativeLib>/arm64/libnode.so","args":[server.mjs],"exposure":"direct"}}}` | **不动 App 的 pihome/mcp.json** |
| 3 | mock provider 第一轮回一个 `mcp__mcpmock__echo_text` 工具调用（参数 `{"text":"A12PROBE"}`），后续轮回纯文本 | `mock_mcp_call.mjs` |
| 4 | 跑真实 pi（`--model deepseek/deepseek-v4-pro -p 'call the echo tool'`） | `MOCK_MCP_DONE` |
| 5 | 把产出的**真实会话文件**用 F3 的 `/import` 导进 App | 工具卡上屏 |

## 2. 引擎级结论（FACT）

**`exposure: direct`** —— MCP 服务器日志（`mcpmock/mock.log`）证明 pi **真的拉起了进程并走完协议**：

```
{"event":"request","method":"initialize","hasId":true}
{"event":"request","method":"notifications/initialized","hasId":false}
{"event":"request","method":"tools/list","hasId":true}
{"event":"request","method":"tools/call","hasId":true}
{"event":"tools_call","name":"echo_text","args":{"text":"A12PROBE"}}
```

**`exposure: hidden`** —— 同一份配置只改 exposure：

| 观察点 | direct | hidden |
|---|---|---|
| 是否启动服务器 | `initialize` ✅ | `initialize` ✅（仍拉起） |
| 是否 `tools/list` | ✅ | **❌（无）** |
| 是否 `tools/call` | ✅ | **❌（无）** |
| 模型调用该工具的后果 | 真实回执 `MCPMOCK:A12PROBE` | **`Tool mcp__mcpmock__echo_text not found` + `isError:true`** |

⇒ **B11「进程级启停」的语义已验证**：App 的暴露开关（`exposure`）决定该服务器的工具**是否进入模型可见面**；
`hidden` 下工具从可见面消失（服务器进程仍可能被拉起，但不暴露任何工具）。

**真实会话形状（FACT，供 App 侧渲染使用）**：

```
assistant: {"type":"toolCall","id":"call_mcp_1","name":"mcp__mcpmock__echo_text","arguments":{"text":"A12PROBE"}}
toolResult:{"role":"toolResult","toolCallId":"call_mcp_1","toolName":"mcp__mcpmock__echo_text",
            "content":[{"type":"text","text":"MCPMOCK:A12PROBE"}],"details":{"server":"mcpmock","tool":"echo_text"},"isError":false}
```

## 3. App 侧结论（FACT）

| 截图 | 会话 | 卡片显示 |
|---|---|---|
| `a_mcp_card_direct.png` | direct | `⚡ [MCP] mcpmock · echo_text` + **`入参: { "text": "A12PROBE" }`** + `MCPMOCK:A12PROBE` + `执行成功 · 0.0s ✓` |
| `b_mcp_card_hidden_error.png` | hidden（v1.2.7） | 回执 `Tool mcp__mcpmock__echo_text not found` —— **但徽标却是绿色「执行成功 · 0.0s ✓」** ⛔ |
| `c_after_v128_hidden_failed.png` | hidden（v1.2.8） | **`执行失败 · 0.0s ✗`**（红色）✅ |
| `d_after_v128_direct_ok.png` | direct（v1.2.8） | `执行成功 · 0.0s ✓`（**无回归**）✅ |

⇒ **入参条（A13 交付的能力）在真实 MCP 工具调用下工作正常**；同时挖出一个真缺陷（见 §4）。

## 4. 顺带挖出的真缺陷 —— ISSUE-087（FACT）

`ChatReducer` 一直把 `toolResult.isError` 正确记进 `ChatBlock.isError`（历史 + 实时两条路径都有断言），
但 **UI 从不读它**：`ui/chat.dart` 的 `_badge()` 硬编码绿色「执行成功 · 0.0s ✓」，
`chat_page.dart` 也没把 `isError` 传给 `PiToolCallCard` ⇒ **失败回执顶着成功徽标**（假成功家族，与 A5 同源但发生在渲染层）。

**修复**：`PiToolCallCard` 增 `isError`；失败态渲染 `执行失败 · <secs> ✗`（`t.errText`/`t.errBg`）；
`chat_page.dart` 传 `isError: b.isError`；新增 `tool_error_badge_test.dart`（11 条源码契约断言，逻辑测试 **30 → 31 文件**）。
A/B 证据即 §3 的 `b_*`（before）与 `c_*`（after）。

## 5. 设备还原（FACT）

- 4 个导入的探针会话（`call the echo tool`）**已删除**，残留检查 = 0；用户会话（`reply with exactly A1CHECKOK` 等）**逐条仍在**；
- `/sdcard/Download/a12direct.jsonl`、`a12hidden.jsonl` **已删**；
- mock 进程（libnode 19254）**已 kill**，复检设备无 libnode 残留；
- 本轮临时件（`mcpmock/`、`mock_mcp_call.mjs`、`mockmcp*.log|jsonl`、`agentF5/`）**已删**；
  更早探针留下的 `/data/local/tmp/u9probe/{pi,pi.tgz,libs,agent*,mock_openai.mjs,…}` **未动**；
- 工作区 `/cd` 切回 `/storage/emulated/0/pi agent/default`（复检头部路径 = `…/pi agent/default`）。

## 6. 未验证（如实，不计 PASS）

- **A12 残余「HTTP 新增」**：仍**未真机验证** —— 需要活的 Streamable HTTP MCP 端点（本轮只做了 stdio）；
  远端 MCP（如 `https://…`）会引入网络与第三方信任面，未在无授权下试探。
- **OAuth 登录复制**（A12 另一残余）：无端点，未验。
- 本轮 App 侧只回放了**会话文件**（导入路径）；**实时**（真正在 App 里发起 MCP 调用）未跑 ⇒ 实时路径由同一渲染组件覆盖（`PiToolCallCard`），
  但「App 发起 → 引擎执行 MCP 工具」的完整实时链路未取真机证据。
- 本目录文件：`server.mjs`、`mock_mcp_call.mjs`、`mcp.json`/`mcp_hidden.json`、`session_direct.jsonl`、`session_hidden.jsonl`、
  4 张截图、`metrics.py`、各步 `ui*.xml`/`cl*.xml`/`dl*.xml`/`dc*.xml`。
