# 真实两请求合同（REQUEST CONTRACT，R3）

**FACT｜来源**：派生受控 faux 服务端 `fixtures/faux-server-r2.mjs`（源=FINAL16 固定输入，
派生哈希 `931d38f6…`）；真实 loopback 实测见 `checks/real-request-contract.json`、
`checks/metadata/run1/metadata-check.json`。旧 R2 归档的客户端实验里，工具请求 serial=3、
follow-up serial=4（`independent-code/actual-metadata-sample.json`），即**每个 HTTP 请求一个
递增 serial**，同轮两请求必然不同号。

## 1. 服务端行为

1. 每个 `POST /v1/chat/completions` 请求使模块级 `serial` 自增一次；响应体 SSE 的 tool call
   id 为 `c1-r2-<serial>-<A|B|C>`。
2. 一轮工具调用 = **两次不同请求**：
   - **工具请求**（`followup=false`）：返回 3 个 toolCall（分片 arguments）+ `data: [DONE]`；
     `responseEndsDone=true`，`deliberateDisconnect=false`。
   - **follow-up 请求**（`followup=true`，消息里带 `role=tool` 的 tool 结果）：返回最终回答；
     对 `interrupt-tools` 阶段该响应被服务端**故意截断**（65%），无 `[DONE]`：
     `deliberateDisconnect=true`、`responseEndsDone=false`、`responseTruncated=true`。
3. 每请求追加一行**派生元数据**（绝不含正文）：
   `serial, mode, followup, url, at, responseBytes, responseSha256, messageCount, toolIds,
   deliberateDisconnect, responseEndsDone, responseTruncated`。
   `toolIds` = 该请求消息中 `role=tool` 的 `tool_call_id` 列表：工具请求为空，follow-up 为
   上一请求生成的三个真实 toolCallId。
4. **重要**：该行在发送响应**之前**写入日志。因此日志只能证明“服务端准备发送什么”，
   **不能**证明客户端收到；R3 元数据/等价检查一律以客户端实际 `arrayBuffer` 的
   长度/SHA256/结束标志与行比对（`tests/faux-metadata-check.mjs`）。

## 2. 验证器绑定规则（`verify_tool_started_truncation`）

`round_info.fixtureRequest = {serial, index}` 记录**本轮工具请求行**（`_send_mode` 发送后
`FixtureLog.require_round` 绑定）。判定必须同时满足：

| 检查 | 条件 | 不满足时 |
|---|---|---|
| `followup-row-bound-to-round` | `tool_request.serial == bound.serial`、`tool_request.fixtureIndex == bound.index`、`followup.serial == bound.serial + 1`、`followup.fixtureIndex == bound.index + 1` | `DISCONNECT_INCOMPLETE` |
| `request-row-modes` | 两行 `mode` 都等于本轮期望 mode（`interrupt-tools`） | `DISCONNECT_INCOMPLETE` |
| `request-row-order` | 工具行 `followup=false`，follow-up 行 `followup=true` | `DISCONNECT_INCOMPLETE` |
| `followup-after-tool-request` | 两行 `at` 为整数、`followup.at >= tool_request.at`，且工具行 `at >= sentAtMs - 3000`（时间边界） | `DISCONNECT_INCOMPLETE` |
| `followup-toolIds-match-round` | `followup.toolIds` 为该轮**会话真实三个 toolCallId**（唯一、精确集合） | `DISCONNECT_INCOMPLETE` |
| `followup-deliberateDisconnect` / `followup-endsBeforeDone` | follow-up 行 `deliberateDisconnect=true`、`responseEndsDone=false` | `DISCONNECT_METADATA` |
| `tool-request-completed` | 工具行 `responseEndsDone=true` | `DISCONNECT_METADATA` |

另外保留原有硬门：三卡 label ABC、各自 FINAL 且唯一、三卡均有图、卡片内容/图片与
toolResult 精确绑定、id 覆盖恰一次、无 assistant final、稳定观测、旧卡保留、无重复卡。

## 3. 反例（同一判据，均被拒）

| 样本 | 结果 |
|---|---|
| 旧 R2 形状：两行同 serial（3/3） | `followup-row-bound-to-round` 失败 → 拒绝（R2 曾误 PASS） |
| 错轮：bound 指向别的请求行 | 拒绝 |
| 迟到旧行：follow-up 用上一轮旧行（serial 不连续/时间更早） | 拒绝 |
| 反序：follow-up 时间早于工具行 | 拒绝 |
| 缺 follow-up 行 | K3 有界等待超时 → `BLOCKED`；验证器缺行 → 拒绝 |
| toolIds 与会话真实 toolCallId 不一致 | 拒绝 |
| 真实 Node 生成的真样本（serial 3/4） | R3 PASS；R2 旧验证器错误拒绝 |

## 4. CLI 侧（case-c-tools K3）

K3 发送后**不能**立即要求两行。它调用 `_await_round_fixture_rows`：在
`fixtureFollowupSeconds`（默认 120s，测试中可调小）内做有界轮询，每轮一次真实观测；本轮
follow-up 行未到达 → 超时 `GateBlocked`（缺失不是通过）。到达后核 serial 连续、index 紧邻、
时间次序、toolIds 三唯一 ID，记录 `waitedPolls`/到达差；随后 K4 稳定终态、K5 截图暂停、
K6 用真实会话绑定再跑完整验证器。
