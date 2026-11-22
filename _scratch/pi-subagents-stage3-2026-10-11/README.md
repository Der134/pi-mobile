# 团队协作阶段 3：App 团队页（L2）—— 2026-10-11，**v1.2.41 / 230**（v1.2.39/228、v1.2.40/229 为中间构建）

> 目标（D26 阶段 3）：在 App 里给出**运行态 / 结果 / 成本 / 停止**，入口走 UI 冻结下的**增量**（复用既有的
> 「👥 智能体团队」胶囊与面板，不新增路由/不改既有语义）。

## 1. 数据面决策（FACT，决定实现形态）

| 候选数据源 | 可用性 | 结论 |
|---|---|---|
| 扩展命令文本（`/subagents-doctor`、`/subagents-fleet`…） | **pi 1.0.4 的 RPC 不回吐**（本机 1.1.0 有） | ❌ 不可用 |
| 扩展 run artifacts（`_meta.json` / 结果文件） | 落 App **私有路径**、格式随扩展版本变 | ❌ 不采用（脆弱） |
| `setWidget`（`subagent-async` / `subagent-fleet-status`） | 帧能收到，但载荷为空（Android 无异步运行） | ⚠️ 仅作旁证 |
| **`subagent` 工具卡**（`ChatBlock(tool)`：`args`/`output`/`seconds`/`runningTool`/`isError`/`aborted`） | 逐帧可靠、App 已持有 | ✅ **采用** |

## 2. 交付

- **纯逻辑** `app/lib/team_runs.dart`：`teamRuns()` 从消息提取运行、四态投影、摘要/标题/截断；**不 import flutter**。
- **测试** `app/test/logic/team_runs_test.dart`（23 断言；`run-logic-tests.ps1` 自动枚举）⇒ 逻辑测试 **47/47**。
- **UI** `chat_page.dart::_showTeamSheet`：`委派运行 · <摘要>` 列表（点行看结果原文）+ 保留角色视图 + 页脚成本与边界；面板可滚动、最高 78% 屏高。
- **版本** v1.2.39 / 228；产物 `7914E850…FD2F`（镜像 = releases = 平板拉回）。

## 3. 真机验收（FACT，平板；唯一计费步骤 $0.01）

- 夹具 `/fx3/{alpha,beta}.txt`；提示词 `Use the scout agent to recon ./fx3 … Under 60 words.`（未提 async）。
- 工具卡：**`subagent 执行成功`**，入参 `{"agent":"scout","task":"Recon ./fx3 read-only. List each file and its MARKER string. Answer under 60 words.","async":false}`
  —— 模型按阶段 2 协议**显式传了 `async:false`** ✓；`Run fan-out: 1/64 used, 63 remaining`。
- 结果：`fx3/alpha.txt → FX3-MARKER-ALPHA-7788`、`fx3/beta.txt → FX3-MARKER-BETA-9900`；成本 **`$0.01 · 2 步 · 8.9k tok`**。
- 团队页（截图 `51_team_sheet.png`）：`智能体团队（3 角色）` / **`委派运行 · 成功 1`** / 行 `scout … 成功` /
  页脚 `本会话花费 $0.01 · 上下文 0%` + 移动端边界说明。
- 点行弹窗（截图 `52_run_result.png`）：`scout 的结果` + 子代理完整输出。
- **停止（v1.2.41 修正后终验，`stop4.txt`、截图 `59/60`）**：streaming 中开面板 ⇒ `本轮进行中（可停止）` +
  「**停止本轮生成**」按钮**可点** ⇒ 点击后 **streaming 结束**（`停止后仍在 streaming = False`），工具卡转终态
  `subagent 执行失败 ✗`（pi 把中止上报为失败，不是「已中止」——见 §4）。
- 还原：探针会话全删、夹具删除、工作区 = 用户文件 + 阶段 2 交付文件、IME 恢复。

## 3.1 停止动作的**两版返工**（本轮最有价值的教训）

- **首形态（v1.2.40）**：只有「运行中」的行才显示「停止」按钮；判据取工具卡 `runningTool`。
  真机两轮（`stop.txt`、`stop2.txt`）**均未捕捉到运行窗口**——第一轮打开面板时行已是「成功」，第二轮面板在运行前打开（快照不刷新）。
- **根因（FACT，代码早有结论）**：`app/lib/chat_reducer.dart:347-349` 写明 pi 的事件顺序是
  **先 `message_end`（权威终稿重建整条消息的块，`runningTool` 归 false）再 `tool_execution_end`**
  ⇒ **子代理真正执行期间，卡片已经不是「运行中」** ⇒ 该按钮几乎不可达（死 UI）。
- **现形态（v1.2.41）**：判据改为页面 **`_streaming`**（本轮是否在跑，真实可达），按钮放**面板级**（`停止本轮生成`），
  点击 = 关面板 + 既有 `_stop()`（`abort` 链路，不新增 RPC）。
- **顺带暴露的界面事实**：`showModalBottomSheet` 的内容是**打开时的快照**，不会随后台状态刷新
  ⇒ 「运行态」类动作**必须在打开前就已成立**（本轮第三版脚本因此改为：先在聊天页等到 streaming，再开面板）。

## 4. 未做 / 边界（UNKNOWN）

- **steer**：只对异步运行有意义，而 Android 上异步不可用（`spawn node EACCES`，D26 的 L3 不做）⇒ 面板写明边界，不做假按钮。
- **中止后的卡片文案**：pi 把中止上报为**失败**（`subagent 执行失败 ✗`），不是「已中止」；App 本地 `markRunningToolsAborted` 被终稿覆盖。
  要显示「已中止」需在 reducer 里按「用户主动 abort」标记覆盖 —— 候选，未做。
- **历史/跨会话聚合**、**per-run 子会话费用拆分**未做。
- **手机侧** v1.2.41 待补装。

## 5. 复用建议（给后续轮次）

- 新增「运行/任务」类 UI 时，先按本目录 §1 的表核一遍**数据面可用性**，再决定做与不做；不要把「上游没回吐的文本」当验收判据。
- 纯逻辑与 UI 分开（`team_runs.dart` + 逻辑测试），可在**不装机**的前提下验证解析/状态机。
