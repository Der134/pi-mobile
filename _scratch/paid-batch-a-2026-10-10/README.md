# 批次 A 证据 — 真实付费 API 真机验证（平板 v1.2.15 / 204，2026-10-10）

> 用户批准：**批次 A**（A3 compact 大会话 + 真实模型 E2E + 视觉附件），**花费上限 $0.10**。
> 环境：平板 Xiaomi Pad 7S Pro `02888C1205441540`（横屏 3200×2136，`font_scale=1.0`）；装机 **v1.2.15 / 204**。
> 凭证：已配置 **3 家**（deepseek / moonshotai-cn / opencode-go）；本轮全部用 **`deepseek · deepseek-flash`**
> （目录单价 $0.30/M 输入、$1.20/M 输出、cacheRead $0.006/M；vision 支持 `input:["text","image"]`）。

## 0. 花费（FACT，App 会话卡口径）

| 调用 | 会话卡费用 |
|---|---|
| ① 真实对话 `reply with exactly PA1OK` | `<$0.01` |
| ② 真实工具轮 `echo PA2TOOLOK`（bash） | `<$0.01` |
| ③ 视觉附件（v4-pro 失败样本） | `<$0.01` |
| ③ 视觉附件（flash 成功样本） | `<$0.01` |
| ④ compact 30.6k | `<$0.01`（50 条会话） |
| ④ compact 2×（≈63k） | **`$0.01`**（100 条会话） |

**合计 ≈ $0.02**（保守上界 6 × $0.01 = $0.06）⇒ **未超 $0.10 上限**。
所有探针会话已删除，`/sdcard` 夹具已删。

## 1. ① 真实对话 E2E（FACT，PASS）

- 新建会话 → 模型键切到 `deepseek · deepseek-flash`（选择器 desc `deepseek/deepseek-flash DeepSeek V4.1 Flash`）✓
- 发送 `reply with exactly PA1OK` → **助手气泡逐字 `PA1OK`** ✓（真实 provider，非 mock/导入）
- **ISSUE-090 统计条（真实数值）**：`1 轮 · 1 步 · 9 tok/s · 1.8k tok · 缓存命中 86.6%` ✓
- 会话卡 `今天 12:14 · 3 条 · <$0.01` ✓｜证据 `shots/pa1_00_model.png`、`shots/pa1_01_chat.png`

## 2. ② 真实工具调用 E2E（FACT，PASS）

- 发送 `Run this exact bash command and reply with only its output: echo PA2TOOLOK`（**纯 ASCII**，见 §5 方法学）
- **工具卡**：`bash` + **`执行成功 · 0.0s ✓`（accent 实底 —— 本轮 v1.2.14 修复后的颜色）**
  + **入参条** `入参: { "command": "echo PA2TOOLOK", "timeout": 60 }` + 输出 `PA2TOOLOK` + `展开完整输出（2 行）`
- 助手最终回复 `PA2TOOLOK`；**统计条 `2 轮 · 3 步 · 57 tok/s · 5.5k tok · 缓存命中 89.3%`** ✓
- 证据 `shots/pa2_01_tool.png`

## 3. ③ 视觉附件（FACT：先失败后成功，失败样本本身是**新发现**）

| 轮 | 模型 | 结果 | 证据 |
|---|---|---|---|
| a | `deepseek · deepseek-v4-pro`（目录 `input:["text"]`，**不支持图像**） | 附件芯片与用户气泡正常（`（附件：图片 pa3pic.png，已作为视觉输入）` + **单条气泡** ⇒ ISSUE-088 不回归），但模型回「**I'm sorry, but I can't read the image—the image wasn't actually included in a form I can access…**」⇒ **图片没送达模型** | `shots/pa3b_02_reply.png` |
| b | 切到 `deepseek · deepseek-flash`（`input:["text","image"]`）后重发同一附件 | 回复 **`PA3VISIONOK`** + `v1.2.15 / deepseek flash` —— 该串**只存在于图内**（`shots/pa3pic.png`）⇒ **真实视觉输入贯通** | `shots/pa4_01_reply.png` |

**新发现（FACT）**：**当前模型不支持图像输入时，App 仍允许附图与发送，不提示、不阻断**；失败只表现为模型口头兜底
（用户看到的是「模型说读不到图」），而 App 侧**已知**每个模型的 `input` 能力（`get_available_models` 返回 `input:["text","image"]`）。
⇒ 已立项 **ISSUE-093**（候选处置：附图时按模型能力提示/一键切换到视觉模型/发送前确认），**未改码**（需拍板）。

## 4. ④ A3：compact 大会话（FACT，**核心判据已达成**）

方法：合成会话 JSONL 经 F3 `/import`（**零成本**建 >20k 上下文）→ 模型 `deepseek-flash` →「更多 → 立即压缩上下文 → 压缩」
→ 导出诊断包（`/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/`）→ 拉回解析 `[diag …]` 帧。

| 上下文 | 请求→`compaction_start` | 请求→`compaction_end`/`response` | 结果 |
|---|---|---|---|
| **≈30.6k tokens**（122 KB / 51 条） | **10.6 ms** | **4,482 ms**（`elapsedMs=4482`） | `success:true`（产出 summary） |
| **≈63k tokens**（2× 夹具 / 101 条，245 KB） | **10.5 ms** | **4,702 ms**（`elapsedMs=4702`） | `success:true` |

**同一诊断包内的历史帧（对照，均来自本机本月早些轮次）**：

| 时间 | 上下文/模型 | 结果 |
|---|---|---|
| 02:49:46→53 | 30.6k / `deepseek-v4-pro` | **7,206 ms** `success:true`（v1.2.10 记录复现） |
| 03:00 / 03:03 / 03:05 | 同上 | 807 / 1,007 / 1,039 ms **`success:false`（429：余额不足 / 月度上限）** |
| 03:07:20→27 | 同上 | **`aborted:true`**，`elapsedMs=7078`，`"Compaction cancelled"`（客户端中止留痕） |
| 03:14:04 | 空会话 | **5 ms**，`"Nothing to compact"`（小会话短路） |

**结论（FACT / INFERENCE）**：
- **FACT**：本机在开启诊断面的条件下，30.6k 与 63k 两次真实压缩都是**秒级成功**（4.48 s / 4.70 s），**未复现 stall**；
  请求→启动帧稳定在 ~10 ms。
- **INFERENCE**：v1.2.9 那次「≥11 分钟无回执」**不可复现**（同一夹具在 v1.2.10 用 v4-pro 也是 7.2 s）
  ⇒ 该次异常**归因不明**（可能为当时 provider 侧/网络冷启动，或被 App 10 分钟 RPC 超时掩盖）；
  延迟对上下文规模**未表现超线性**（2× 上下文仅 +5%）。
- **UNKNOWN（残余）**：`stall` 的原始触发条件仍未定位（缺：v1.2.9 当时无诊断面证据）；跨供应商对照仅覆盖 429 失败样本
  （`moonshotai-cn` 余额不足、`opencode-go` 月上限 —— 均**非**延迟样本）。
- 证据：`shots/pa6_*.png`、`shots/pa7_*.png`、`diag_a3_*.txt`、`diag_a3x2_*.txt`（诊断包原文）。

## 5. 方法学（本轮新增，已回写 LESSONS L45）

1. **`adb shell input text` 不支持 CJK**：含中文的提示词会**静默不生效/发不出**（本轮第二条提示词因此没发出，误判为「工具轮失败」）
   ⇒ 自动化提示词**只用 ASCII**；中文场景改用 ADBKeyboard 之类输入法或改由 `am` 广播。
2. **MIUI 文件选择器**（`com.android.fileexplorer.picker.PickMainNavigatorActivity`）路径：`+` → 列表里按**文件名**找（可滚动）
   → 点选 → `确定`（右侧）。`搜索` 分支不可靠，直接找文件名更稳。
3. **关面板不要按 BACK**（`keyevent 4`）—— 会**退出 App**（本轮踩中一次，后续读数全部落到桌面）；
   面板/抽屉用点外部区域或再次点触发按钮关闭（AGENTS §5.3 ①）。
4. 诊断包是**帧级证据的唯一可靠出口**：`导出诊断包` → `adb pull` → grep `[diag`；包内**同时含历史帧**，可当对照。

## 6. 设备还原（FACT）

- 探针会话（`Part 1 of the A3…` ×2、`pa3pic…`、`reply with exactly PA1OK`）**已删除**，残留 0；
- `/sdcard/Download/{a3big,a3big2,pa3pic}.{jsonl,png}` **已删**（计数 0）；
- **compact 诊断帧开关已还原 OFF**（出厂默认，逐项复读 `checked`）；
- 工作区 = `/storage/emulated/0/pi agent/default`；主题 = 21 PiPoC 暖白典雅；自动旋转已恢复；
- 未改动任何代码/配置（本轮**无代码改动** ⇒ 无版本变更，当前交付仍 **v1.2.15 / 204**）。

## 7. 目录内容

`tools/`：`pa1_e2e.py`、`pa2_tool.py`、`pa3_vision.py`/`pa3b_vision.py`/`pa4_vision2.py`（视觉）、
`pa5_diag_on.py`（B15 开关 + 重启）、`pa6_compact.py`/`pa7_compact2x.py`（A3 两次压缩）、
`pa8_costs_cleanup.py`/`pa9_cost_read.py`/`pa10_cards.py`（花费与清理）、`gen_2x_fixture.py`（2× 夹具生成）。
`shots/`：全部截图与 dump 及诊断包（`diag_a3_*`、`diag_a3x2_*`）。
`a3session2x.jsonl`：2× 上下文夹具（101 条 / 245,178 B）。


---

## 8. 第二批（同日）：ISSUE-093 修复（方案 A）+ 批次 B 真实失败态/中止（v1.2.16 / 205）

### 8.1 ISSUE-093 修复（用户拍板 A：附图时提示 + 一键切视觉模型）

**代码**：`attach.dart` 新增纯函数 `modelSupportsImages`（读 pi 目录 `input` 含 `image`；**缺字段保守判不支持**）/`findModel`/`visionModels`（同 provider 优先）；
`composePrompt(..., imagesSupported:)` 不支持时文案改为「（附件：图片 X——当前模型不支持图像输入，模型可能读不到这张图）」；
`chat_page._pickAndAttach` 对**图片**附件在体积/类型闸口后、入待发送列表前弹三选一（**切换到支持图像的模型** / 仍然添加 / 取消），切换走 `set_model` + 回读 `get_state`。
**测试**：`attach_test` +21 断言；新增 `vision_fallback_test`（20 条接线契约）⇒ 逻辑测试 **35/35**。

**真机验证（FACT，v1.2.16）**：

| 步 | 操作 | 结果 | 证据 |
|---|---|---|---|
| ① | 模型 = `deepseek · deepseek-v4-pro`（`input:["text"]`）+ 附图 | **弹窗出现**：标题「当前模型不支持图像输入」+ 正文（含「模型看不到图」+「`pa3pic.png` 已选好，切模型后会继续添加」）+ 三选项 | `shots/pb1_01_dialog.png` |
| ② | 点「取消」 | **不添加附件**（芯片为空） | `shots/pb1_02_cancelled.png` |
| ③ | 再附图 → 点「切换到 deepseek/deepseek-flash（支持图像）」 | **模型键变为 `deepseek · deepseek-flash`** 且 **附件芯片 `pa3pic.png · 5KB` 保留** | `shots/pb1_03_switched.png` |
| ④ | 发送纯 ASCII 提示词 | 回复**只存在于图内**的串 **`PA3VISIONOK`**（1 次真实视觉调用 ≈$0.001） | `shots/pb1_04_reply.png` |

### 8.2 批次 B：真实失败态与中止（≈$0.003）

| 场景 | 真机表现（FACT） | 判定 |
|---|---|---|
| **402 余额不足**（`moonshotai-cn · kimi-k3`） | 错误卡 **`⚠ 402 · 余额不足`** + 「对应供应商账户余额不足，请充值或更换供应商。」+ **「前往供应商设置 →」**；会话 `$0.00`（**未计费**） | ✅ 归因正确且**可执行** |
| **真中止**（长输出流式中点「停止」= composer 右端圆钮，`ui/chat.dart:981`） | 错误卡标题 **`⚠ 已中止`** ✓、明细 **`原始错误：Request was aborted`** ✓，但**正文是兜底 `请求失败。`** ✗ | ⚠️ **B4 判据未达成**（待拍板：正文改为「已按你的要求中止；本次回复不完整」+ 契约测试） |
| **引擎被停**（顺带样本） | 聊天页出现 **`引擎未运行 · 点击前往引擎页启动`**；已流出的正文保留显示（**无「已中断」标记**） | ✅ 提示可执行；中断标记未判定 |
| **HTTP 空闲超时** | **未跑** | ⚠️ 批次 B 残余 |

**设备还原（FACT）**：5 个探针会话**已删除**（残留 0：`B429PROBE` / 两篇 essay / 附件会话 / 空会话）、`/sdcard/pa3pic.png` 已删、自动旋转恢复、引擎保持运行。

**方法学（已回写 LESSONS L46）**：① **流式期间 `uiautomator dump` 可能失败**（本轮 `FileNotFoundError`）⇒ 只在流式窗口存在的控件（停止键）
要用**标定坐标**（`(2300,1940)`@3200×2136）+ dump 容错；② **「标题对了 ≠ 归因对」**：错误卡验收要看**标题/正文/动作**三件套，
只按「已中止」关键词判 PASS 会漏掉正文兜底这个真缺陷。


---

## 9. 第三批（同日）：B4 修复（v1.2.17 / 206）+ 批次 C 端到端（codemode / tool_search）

### 9.1 B4：中止类错误不再落兜底（用户拍板「现在就修」）

- **根因（FACT）**：`chat_reducer.friendlyError()` 的分支表**没有 abort/取消类** ⇒ 中止落到最后 `else` 的兜底 `请求失败。`
  （v1.2.16 真机：标题 `⚠ 已中止` ✓ / 正文兜底 ✗ / 明细 `原始错误：Request was aborted`）。
- **修复**：在网络分支之后、兜底之前加 abort/取消分支（`aborted`/`cancelled`/`canceled`/`terminated`/`已中止`/`已取消`），
  正文 =「**已按你的要求中止，本次回复不完整 → 可直接重发，或继续提问从当前上下文接着走。**」；`friendly_error_test` **+16 断言** ⇒ 逻辑测试 **35/35**。
- **真机验证（FACT，v1.2.17）**：同样流程再中止一次 ⇒ 错误卡 `⚠ 已中止` + 上述正文 + `原始错误：Request was aborted`；
  **不再出现 `请求失败。`**（`shots/pb6_02_aborted.png`；会话费用 `$0.00`）。

### 9.2 批次 C：codemode / tool_search 端到端（花费 <$0.01）

方法：设置 → 内置工具，按**行主序**开启 `codemode`（第 5 行左 `(1865,728)`）与 `tool_search`（第 5 行右 `(2980,728)`）
⇒ 开关快照 `[T,T,T,T,T,F,F,F,F,F]` → `[T,T,T,T,T,F,F,F,T,T]`（grep/find/ls 仍关 ✓）→ **重启引擎**。

| 项 | 结果 | 证据 |
|---|---|---|
| **codemode** | 工具卡 `codemode` + **`执行成功 · 0.0s ✓`** + **入参条** `{ "code": "return await tools.bash({ command: \"echo CODEOK\", timeout: null });" }` + 输出 **`CODEOK`**；统计条 `1 轮 · 2 步 · 68 tok/s · 5.2k tok` | `shots/pc2_01_codemode.png` |
| **tool_search** | 工具卡 + **`执行成功 · 0.0s ✓`** + 真实回执「No matching tools found. The bash tool is already loaded …, so tool_search has nothing new to return…」 | `shots/pc2_02_toolsearch.png` |

**还原（FACT）**：两开关回 `F`、引擎重启 ✓。

### 9.3 事故与方法学（已回写 LESSONS L47）

- **FACT（事故）**：`httpIdleTimeoutMs` 超时样本定位失败后，脚本**在 App 未到前台**时继续按坐标点击 ⇒ **误开微信**（第三方 App）。
  处置：`am force-stop com.tencent.mm`（不进入其界面）+ 重新拉起 PiPocket；**复核「HTTP 空闲超时」仍为默认值（未被改动）**。
- **规则（L47）**：`fresh_app()` 后**必须断言 `mCurrentFocus` 含目标包名**；定位失败要**硬失败**不要继续点；
  误触第三方 App 立即 `force-stop` 并复核设置项；桌面图标区永不作为点击目标。

### 9.4 仍未做（不计 PASS）

`httpIdleTimeoutMs` 真实超时样本；steer / followUp 真机抽样；中止后已流出正文的「已中断」标记；批次 D（MCP HTTP / 导出与会话操作逐项）；非付费项（A9 等）。


---

## 10. 第四批（同日）：批次 D（零成本）逐项 —— 抓到并修掉两个真缺陷

### 10.1 ISSUE-094：冷启动后引擎栏「导出 HTML」报 `Bad state: 当前没有会话文件`（v1.2.18 / 207）

**A/B（FACT，v1.2.17）**：

| 步 | 操作 | 结果 |
|---|---|---|
| A | 冷启动（force-stop + 拉起）后**直接**点引擎栏「导出 HTML」 | `导出失败：**Bad state: 当前没有会话文件**`；会话列表也**无**「当前会话」高亮 |
| B | 先**切一次会话**再点导出 | `已导出 /data/user/0/com.pipocket.pipoc/files/pihome/exports/2026-10-10T05-05-02-700Z_01a12433….html` ✓ |

**根因**：`currentSessionFile` 只有 `switchSession`（`session_manager.dart:155`）/`newSession`（:192）会写；冷启动后引擎自己恢复会话，App 侧**无人写**。
**修复**：`syncSessionFile()` + `applyState(data)`（用已有 `get_state` 回执、**非空才写**）；聊天页 `_refreshState` 调用（零额外 RPC）、引擎页 `refresh` 主动同步；新增 9 条接线契约。

**真机验证（FACT，v1.2.18）**：
- 冷启动直点导出 ⇒ 错误从 App 侧 `Bad state:` 变为**引擎侧** `export_html 被引擎拒绝：Nothing to export yet - start a conversation first`（⇒ `sessionFile` 已有值、请求真的发出）；
- 冷启动 → 发一条消息（回复 `EXPORTOK`）→ **不切会话**导出 ⇒ **`已导出 …/exports/2026-10-10T05-21-45-119Z_01a12442….html`** ✓（`shots/pe2_01_exported.png`；会话卡同时出现「已导出」标记）。

### 10.2 ISSUE-095：重命名会话在 UI 上完全不可见（v1.2.19 / 208）

**取证（FACT，v1.2.17）**：会话页长按 → 重命名 → **字段回读**证明输入生效
（清空后字段 = 空；输入后字段 = `PD-RENAMED3`）→ 点确认 → **卡片标题仍是首条用户消息 `reply with exactly EXPORTOK`**。

**根因（代码 + engine bundle 对读）**：
1. `listSessions()` 的 `title` **只取首条用户消息**（`session_manager.dart:86-110`）；聊天页 `_sessionTitle` 同样（`chat_page.dart:153-162`）；
2. pi 侧**真的落盘**：`set_session_name` → `appendSessionInfo(name)` 追加 `{"type":"session_info",…,"name":…}`，
   `getSessionName()` **从后往前取最后一条**（`chunks/chunk-H33F2TZD.js`），`get_state` 回执里**本就带 `sessionName`** —— App 全没用。

**修复**：纯函数 `sessionNameFromLines`/`sessionNameFromTail`（**最后一条非空**、坏行跳过、截断首行丢弃）
+ `listSessions()` 头部顺带收集、扫不到**只读尾部 16KB**、`title` 名字优先 + `_sessionName`（`get_state`）顶栏显示 + 改名后立刻回读；
新增 14 条纯函数断言。

**真机验证（FACT，v1.2.19）**：
- 上一轮（旧版）改的名字在新版**列表**立刻可见：`PD-RENAMED3 今天 13:27 · 3 条 · <$0.01`（旧版恒显示 `reply with exactly EXPORTOK`）；
- 打开该会话，**聊天页顶栏** = `PD-RENAMED3` ✓ ⇒ **反证 rename RPC 一直是成功的**，坏的只是显示。

### 10.3 批次 D 其余项与残余

| 项 | 结果 |
|---|---|
| B15 诊断开关 / 资源页回归 | 已在批次 A/B 复核（诊断包导出成功、开关逐项复读还原）✓ |
| 分叉（fork） | 面板可打开并列出正确分叉点（`选择分叉起点` + 首条用户消息）✓；**选点后的结果未证实** ⚠️ |
| 克隆（clone） | 入口可开；**卡片计数未证实** ⚠️ |
| **MCP HTTP 真实端点**（adb reverse + 本地服务器） | **未做** ⚠️ |
| 重命名对话框自动化 | 确认按钮定位受软键盘顶偏影响 ⇒ 每次点击前重新 dump（LESSONS L48）⚠️ |

### 10.4 设备状态（FACT）

探针会话**已清理 7 个**（`PD-*` ×4、`Use the codemode tool…`、`Write a very long 2000…`、`reply`），
**剩余 5 个全部是用户自己的会话**；`/sdcard` 无本轮夹具；引擎运行中；自动旋转已恢复。


---

## 11. 第五批（同日）：批次 D 收尾 —— MCP HTTP 真实端点 + 克隆/分叉结果（零成本；**无代码改动 ⇒ 无版本变更**）

### 11.1 MCP Streamable-HTTP 真实端点（端到端 PASS）

**方法**：本机启一个零依赖的 MCP 探针服务器（`tools/mcp_probe_server.py`，实现 `initialize` / `notifications/initialized` /
`tools/list` / `tools/call`，暴露工具 `echo_probe`）→ `adb reverse tcp:8899 tcp:8899` → App 里真加一个 HTTP 服务器。

| 步 | 真机结果（FACT） |
|---|---|
| 入口 | 设置 → MCP 协议生态卡片（整卡可点）→ `MCP 服务器管理` → `＋ 添加 Server` → `添加 HTTP Server` |
| 表单 | `服务器标识` / `URL（Streamable HTTP）` / `工具暴露等级`（默认 `direct（直接作为模型工具可用）`）/ `保存并重启引擎生效` |
| 提交 | 弹层关闭；列表出现 `probe-http http **已连接** URL: http://127.0.0.1:8899/mcp 暴露策略: direct · 运行态工具 ×1` |
| **服务器侧真凭据** | 日志出现**设备侧**握手：`{"id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{"roots":{}},"clientInfo":{…}}}` → `notifications/initialized`(202) → `GET /mcp`(405 探测) → `tools/list`(200) |
| 暴露策略 UI | 点服务器行 → `暴露策略 · probe-http`：`写入全局 mcp.json（pihome）；重启引擎生效` + `服务器级 exposure: direct` + `工具级覆盖（toolExposure）＋ 添加` + `保存并重启引擎生效` |
| 诊断信息 | 展开 `诊断信息（项目级配置 · CLI 原文）`：`项目级：未找到 /storage/emulated/0/pi agent/default/.pi/mcp.json（需文件存在且项目被信任）` ⇒ **项目级只读未动** ✓ |
| **删除还原** | 行 `删除` → 确认框 `删除 MCP 服务器「probe-http」？从 mcp.json 中移除该服务器…` → 删后管理页 `未配置 MCP 服务器。点击右上「＋ 添加 Server」新增（stdio 或 HTTP）。` ✓ |
| 收尾 | `adb reverse --remove-all`、探针服务器停止、引擎重启（计数回到 `工具 ×10` / `MCP 生态 0 次`） |

**注（FACT）**：引擎页「已加载」卡的 `工具 ×N` 统计的是**内置工具开关数**（不含 MCP 工具）⇒ MCP 加载与否要看
管理页的 `已连接 / 运行态工具 ×1` + 服务器侧握手日志，不能拿 `工具 ×N` 判。

**方法学（沿用 LESSONS L48）**：HTTP 表单里两个字段**分别聚焦后每次都要重新 dump**——
本轮第一次把两段文本都打进了「服务器标识」（软键盘弹出把弹层顶偏），第二次按**几何定位**（弹层内宽度>1000 的可点框按 y 排序）
才正确填好；提交按钮 `保存并重启引擎生效` 也在键盘弹出后换了位置。

### 11.2 克隆 / 分叉结果（PASS）

| 项 | 方法 | 结果（FACT） |
|---|---|---|
| **克隆** | 零成本 `/import` 小夹具建探针会话 → 长按 → `克隆` | 会话数 **6 → 7**，同名卡 **2** ⇒ **真的另存为新会话** ✓ |
| **分叉** | 零成本 `/import` 多消息夹具（51 条）→ 长按 → `分叉` → 面板列出多个分叉点（`Part 1…7`）→ 选 `Part 3` | 会话数 **6 → 7**，列表出现**两张同源卡** ⇒ **分叉另存为新会话** ✓；聊天页分叉回执未捕获到 toast（UNKNOWN，不影响结论） |

**说明**：此前两轮「分叉无结果」是**我的选点 bug**（第一次取到页面角落的 `v1.2.19` 版本标签、更早那次会话只有 1 个用户消息
⇒ 等于在叶子上分叉），不是应用缺陷——`分叉面板 + 分叉点列表 + 另存新会话` 三件都正常。

### 11.3 设备状态（FACT，本轮收尾）

探针会话**全部删除**（A3SMALL / A3FILL 系列 4 个：导入、克隆、分叉、原始导入；残留 0），**剩余 5 个全部是用户自己的会话**；
`/sdcard/Download` 无本轮夹具（仅剩用户自己的 `yuan_f8a3a86….jpeg` 与旧 `PiPocket-debug.apk`）；自动旋转已恢复（`accel=1`）；
MCP 全局配置经 UI 删除（`未配置 MCP 服务器`）、`adb reverse` 已撤、探针服务器已停、引擎运行中。


---

## 12. 第六批（同日）：steer / followUp 真机抽样（≈$0.004；无代码改动）

**当前模式（FACT，设置 → 消息队列）**：`steeringMode = one-at-a-time`、`followUpMode = one-at-a-time`、
`流式中发送（记忆）= 每次询问`（首次选择后记住，可改回每次询问）。

**弹层文案（FACT，流式中发第二条消息时）**：

| 元素 | 文案 |
|---|---|
| 标题 | `当前正在生成回复` |
| 说明 | `选择这条消息如何进入对话。该选择会被记住，用于后续流式期间的发送。` |
| 选项 A | **`同轮换口 steer（推荐）`** —— `立即打断当前生成，把新指令并入本轮，模型以新方向继续回答。` |
| 选项 B | **`排队下一轮 followUp`** —— `本轮回答完整结束后再执行，多用于补充需求不打断输出。` |
| 动作 | `取消` / **`确认发送`** |

> 踩坑（LESSONS 同族）：**选完选项还必须点「确认发送」**——本轮第一次抽样只点了选项，弹层不关、消息没发（`ps2.txt` 留证）。

**steer 流程（PASS，真实调用）**：新会话 → 长输出提示词 → 流式中（3s）发 `reply with exactly STEEROK` → 选 steer → `确认发送`
⇒ transcript 出现 `reply with exactly STEEROK` 与 **`STEEROK`**（模型按新方向继续）；统计条 **`2 轮 · 2 步 · 53 tok/s · 11.4k tok · 缓存命中 98.8%`**（`shots/ps3_01_steer.png`）。

**followUp 流程（PASS，真实调用）**：同样流程选 `排队下一轮 followUp` → `确认发送`
⇒ **4 秒后（长文仍在生成）未出现 `FOLLOWOK`**（正确排队）→ **40 秒后（本轮结束）** transcript 出现 `reply with exactly FOLLOWOK` 与 **`FOLLOWOK`**；
统计条 `2 轮 · 2 步 · 9.2k tok · 缓存 99.7%`（`shots/ps3_02_queued.png`、`shots/ps3_03_followup_done.png`）。

**花费**：4 次真实调用（2 次长输出 + 2 次极小）⇒ **≈$0.004**（上界 $0.01）。**累计 ≈$0.04 / 上限 $0.10**。

**清理（FACT）**：两个探针会话已删除，**剩 5 个全部是用户自己的会话**；`/sdcard` 无夹具；引擎运行中。

**不可达（FACT，登记）**：**手机侧装机复测（OPPO PMA110 / `3B1647011PA00000`）本次做不了** —— `adb devices` 仅挂平板
`02888C1205441540`，手机未连接；待接入后执行（零成本）。


---

## 13. 第七批（同日）：A9 补齐 —— 会话列表「只看当前工作区」开关（v1.2.20 / 209）

### 13.1 核对（FACT）

**分组早已实现**：`ui/sessions_page.dart:141,245,323` 按 `cwd` 渲染「工作区 · <cwd>」组头（当前会话另有左侧强调条 + 主题高亮底）；
**过滤未实现**（v1.2.19 时的结论，登记为「需拍板」）。用户「都做」⇒ 本轮**补齐**。

### 13.2 实现（默认关 ⇒ 不改变既有行为）

| 文件 | 改动 |
|---|---|
| `lib/session_files.dart` | 纯函数 `filterSessionsByWorkspace(sessions, currentCwd, onlyCurrent)`：关 ⇒ **原样返回同一 List 实例**；开 ⇒ 只留 `cwd` 与当前工作区逐字相同者；当前工作区空/未知 ⇒ **不过滤** |
| `lib/ui/sessions_page.dart` | `_onlyCurrentWs`（**默认 false**，SP key `sessionsOnlyCurrentWorkspace`）；`_reload()` 在搜索后按 `WorkspaceManager.instance.currentPath()` 过滤；搜索行右侧开关（关 = `全部工作区` / 开 = `当前工作区 N/M`） |
| `test/logic/session_workspace_filter_test.dart` | **14 条**（9 纯函数 + 5 接线契约）⇒ 逻辑测试 **38/38** |

### 13.3 真机验证（FACT）

| 步 | 观察 |
|---|---|
| ① 默认（关） | `全部工作区`；**7 条**；组头 3 个（`…/pi agent/default`、`…/Download`、`…/pi agent/default`） |
| ② 打开 | **`当前工作区 6/7`**；**6 条**；**组头 1 个** ⇒ 异工作区那条被剔除 ✓ |
| ③ 关回 | `全部工作区`；7 条 ✓ |
| ④ 开 → **重启 App** | 仍为 `当前工作区 6/7`、6 条 ⇒ **持久化** ✓ |
| ⑤ 复原 | `全部工作区`、7 条 ✓（留在默认关） |
| ⑥ 清理 | 探针会话 + 我在 Download 误产生的空会话已删；剩 **5 条用户会话**；工作区确认 `…/pi agent/default`；自动旋转恢复 |

### 13.4 残余（如实）

1. **组头可能不连续**（与本次改动无关）：列表按 `mtime` 排序、分组只看**相邻**是否同 cwd ⇒ 7 条会话出现 **3 个组头**；
   若要「同工作区聚在一起」需改成**按 cwd 排序再按 mtime**（新取舍，待拍板）。
2. **搜索 ∧ 过滤**：同时开启可能得到空列表（语义未与用户确认）。
3. 「当前工作区未知 ⇒ 不过滤」仅纯函数覆盖（设备上未构造该场景）。
4. 真机步骤 ④ 的第一批截图是**竖屏**（`fresh_app()` 会重置旋转，脚本后半段未再断言方向）——功能判据不受影响，但按 §5.3 纪律应每阶段断言方向，已在脚本层记录为改进点。


---

## 14. 第八批（同日，**补记**）：`httpIdleTimeoutMs` 真实超时样本（批次 B 尾项；**零计费**）

> 说明：本项实际完成于**目标第 1 轮**（比 §11–§13 更早），当时只在对话里报了结论、**证据未落盘**；此处补齐。

**方法（确定性、零计费）**：设置 → 网络把 **`HTTP 代理（httpProxy）` 指向黑洞端口 `http://127.0.0.1:9`**
（请求根本出不了设备 ⇒ **provider 收不到、不计费**），并把 **`HTTP 空闲超时` 调到最小可选值**（选项实测 = `5 分钟（默认）/ 30 秒 / 1 小时 / 2 小时 / 自定义…`，取 **30 秒**）
→ 重启引擎 → 发一条提示词 → 25 秒后读数。

**真机结果（FACT，v1.2.17）**：错误卡 = **`⚠ 网络连接失败或超时`** +
**`检查网络、代理（httpProxy）与空闲超时（httpIdleTimeoutMs）。`** + **`查看网络设置 →`**；
会话卡 `$0.00`（**未计费**，黑洞代理）；`shots/pe1_04_timeout_result.png`、dump `pe1_*.xml`。

**还原（FACT）**：`httpProxy` 回读为 `默认`（已清空）、空闲超时回 `5 分钟（默认）`、引擎重启；自动旋转与前台应用复核 ✓。

**结论**：批次 B 的四项（402 余额不足 / 真中止 / 引擎被停 / **空闲超时**）**全部拿到真机样本**；
其中超时样本**零计费**完成，可作为后续回归的固定手法（黑洞代理 + 最小超时）。


---

## 15. 第九批（同日，用户「先把平板继续做完」）：A9 余项 + B16（v1.2.21 → v1.2.22）

### 15.1 A9 余项

**组头连续化（FACT）**：新增纯函数 `orderSessionsByWorkspace`（簇顺序 = 各簇内**最新会话**的先后；簇内保持 mtime 降序）。
真机方法：零成本 `/import` 两个夹具，header `cwd` 分别为 `/…/Download`（`dlonly.jsonl`）与 `/…/pi agent/default`（`defonly.jsonl`），
**先 import Download 再 import default** 造出交错 mtime ⇒

| 步 | 结果 |
|---|---|
| 过滤关（默认） | **7 卡 / 2 个组头**：`default`（DEFONLY + 5 条用户会话）→ `Download`（DLONLY）⇒ **不再 `default/Download/default` 三段** ✓ |
| 过滤开 | `当前工作区 6/7`、6 卡、1 个组头 ✓ |

**空态 + 一键出口（FACT）**：

| 步 | 结果 |
|---|---|
| 过滤 ON + 搜 `DLONLY`（只在别的工作区） | 空态 = **`当前工作区下没有匹配「DLONLY」的会话。`** ✓；动作节点 `显示全部工作区` 存在 ✓ |
| 收键盘后点该动作 | 开关文本回到 **`全部工作区`** ✓（过滤被关掉） |
| 收尾 | 探针（DLONLY/DEFONLY）已删；剩 5 条用户会话 ✓ |

**方法学（本轮踩坑，已回写 LESSONS L49）**：uiautomator 给的是 **Flutter 布局坐标**，**软键盘覆盖时点击会落到键盘上**
—— 第一轮点「显示全部工作区」实际敲进了 `y`（查询变成 `DLONLYy`）。安全收键盘法：先 `dumpsys input_method | grep mInputShown=true`
**确认键盘显示**，再发**一次** BACK，并**前后断言 `mCurrentFocus` 仍是 pipocket**（实测 IME 1→0、前台不变）。
ESC（keyevent 111）在本机**无效**。

### 15.2 B16：诊断面扩到对话级失败（方案 A）

**实现**：`prompt` 只记 `_diagSentAt`/`_diagSentType`（**不落**「→」行）；入帧落 ① `success:false` 的 `response`、
② `message_end` 且判据命中失败、③ pi 的 `error` 事件。判据固化为纯函数 **`messageEndFailed(frame)`**（`engine_log.dart`）。

**首版踩坑（v1.2.21，FACT）**：第一版写的是 `'${obj['stopReason']}' == 'error'`（**顶层**），
而失败信息在 **`frame['message']['stopReason']` / `frame['message']['errorMessage']`**（`chat_reducer.dart:543-544` 就是这么读的）
⇒ 黑洞代理造出的**真失败一条帧都没落**（新包 `[diag]` 全是历史 compact 帧，prompt 失败 = 0）。
⇒ 立刻改为读 `message.*` 并加纯函数 + 测试（含「顶层 stopReason 不算」这条断言），出 **v1.2.22 / 211**。

**v1.2.22 真机取证（PASS，零计费）**：诊断帧 ON + `httpProxy=http://127.0.0.1:9` ⇒ 发一条提示词（本地连接失败、provider 收不到）
⇒ 导出诊断包（`diagnostics-2026-10-10T14-43-18-790354.txt`）内容：

```
14:42:49 [diag ←] t=... type=message_end frame={"type":"message_end","message":{"role":"assistant","content":[],
  "api":"openai-completions","provider":"deepseek","model":"deepseek-v4-pro",
  "usage":{"input":0,"output":0,...,"total":0},"stopReason":"error","timestamp":1791614569186,
  "errorMessage":"Connection error.","thinkingLevel":"off"}}
```
（同轮共 **4 条** `message_end` 失败帧，14:42:49–14:43:03；`usage` 全 0 ⇒ 该路径零计费）

**日志量评估（FACT）**：新包总 429 行，`[diag]` 40 行 = **历史 36 + 本轮 4**（一次尝试一行）⇒ 正常对话**零新增**；
**脱敏**沿用（同包历史 429 帧可见 `org-***` / `ak-fcqu***` 掩码）✓。

### 15.3 设备还原（FACT）

探针会话全删（DLONLY/DEFONLY + 三条 `reply` 失败探针 —— 注：`input text` 的空格在本轮布局下被截断，探针标题只剩 `reply`）；
`httpProxy` 回读 `默认`；诊断帧开关回 **false**（自动压缩/自动重试仍 true）；引擎运行中；自动旋转 `accel=1`；前台 = PiPocket。


---

## 16. 第十批（同日）：B5/B6/B14 设备级取证 + 两个 npm 真缺陷（v1.2.23 / 212、v1.2.24 / 213）

### 16.1 使能件：**debug 但用 release 密钥签名**的试验包

release 包不能 `run-as`；debug 包签名不同 ⇒ 直接 `install -r` 会失败、强装要卸载 ⇒ 清数据。
解法（**只在镜像**改一行）：`android/app/build.gradle.kts` 的 `buildTypes.debug.signingConfig = signingConfigs.getByName("release")` ⇒
产出「`DEBUGGABLE` + release 密钥」的包 ⇒ **`install -r` 覆盖官方包且保数据** + **`run-as` 可用**。
实测：`adb install -r` 成功、`flags=[DEBUGGABLE …]`、`files/pihome/sessions/` 始终 **5 个文件**（用户会话未丢）。
试验包 `pipocket-v1.2.22-DEBUG-test.apk` / `pipocket-v1.2.23-DEBUG-test.apk` 放在 `_scratch/…`，**不入 `releases/`**；验证后装回官方包。

### 16.2 B5：`engine_active` marker 时机 + 冷启动自动拉起（FACT）

| 步 | 结果 |
|---|---|
| 引擎运行中 | `files/engine_active` 存在，内容 = `2026-10-10T14:52:38.848338`（ISO 时间戳） |
| 用户点「停止引擎」 | marker **被删除**（`ls` → No such file）；引擎卡变 `引擎已停止` |
| 再点「启动引擎」 | marker **重写**且时间戳更新（`14:53:02.600684`） |
| **冷启动自动拉起** | 杀引擎（pid 6186）→ `am force-stop` → 重开（**未点「启动引擎」**）⇒ 引擎 **pid 7102 自动出现**、marker 仍在、引擎卡 `引擎运行中` |

### 16.3 B6：运行中被系统杀 → 自愈（FACT）

`run-as kill -9 5680` ⇒ +2s 引擎进程消失（pid None）⇒ **+8s 新 pid 6186**（退避 1s/2s/4s）⇒
引擎卡 **`已自愈 1 次`**（基线 0 → 1）、marker 保留。
⇒ **自动恢复判据 = 退避窗口内回到运行中 + 自愈计数 +1 + marker 未被删**。

### 16.4 B14：内置 npm 降级路径（FACT）+ 连带两个真缺陷

**构造**：空 `npm.tgz` 试验包 + `run-as rm -rf files/npm`（等价于「入口缺失」）。

| 验收项 | 结果 |
|---|---|
| 引擎可启动 | ✅ pid 7806 |
| 无 `npmCommand` 注入 | ✅「删目录 + 重启 App」前后 `settings.json` **sha256 逐字节相同**（`049ab90f…`） |

**ISSUE-096（v1.2.23 修）**：入口缺失时旧实现**直接 return** ⇒ 留下**指向不存在文件**的陈旧 `npmCommand`
（`pi` 会 spawn 悬空路径，而非承诺的 `spawn npm ENOENT`）。修法：只清「本 App 写过的那条」。真机：`npmCommand` → **None**、引擎照常启动（pid 8829）。

**ISSUE-097（v1.2.24 修）**：`extractNpm()` 只在 `extractPi()`（用户点「安装引擎资产」）里跑 ⇒ 已装机后 `<support>/npm` 丢失**永不自愈**
（官方包重启后 `设置 → Shell` 的 `npm 命令（npmCommand）` 仍是 **`默认`**）。修法：`start()` 在注入前补一次**幂等** `extractNpm()`。
真机：**在 npm 目录缺失的状态下**装 1.2.24 重开 ⇒ `npm 命令（npmCommand）` = `…/lib/arm64/libnode.so /data/user/0/com.pipocket.pip…/npm/bin/npm-cli.js`
⇒ **目录被自动解压回来 + 注入成功**（`shell_rows3.txt`）。

### 16.5 收尾状态（FACT）

官方包 **v1.2.24 / 213**（`AF5A6C4F…DC2A`）已装机并与 `releases/`、构建镜像**三处同哈希**；引擎运行中；用户会话 5 条；`accel=1`；
镜像的试验补丁（debug 签名 / 空 npm.tgz）已还原为仓库内容（重出官方包前核对过 npm.tgz = 3,389,735 B、`debug {` 补丁 0 处）。


---

## 17. 第十一批（同日）：A7 语义审计 + B19/C6/A8 取证 + 一条**项目规则更正**（docs-only，无版本变更）

### 17.1 A7：TalkBack / 语义覆盖审计（零成本，4 个页面）

| 页面 | 可点节点 | 有标签 | **无标签** |
|---|---|---|---|
| 引擎 | 9 | 9 | 0 |
| 会话 | 10 | 9 | 1（搜索框 `[328,267,2833,347]`） |
| 聊天 | 26 | 23 | **3**：`[303,220,528,300]`、**composer `[1060,1891,2270,1996]`**、`+` 附件键 `[955,1899,1045,1989]` |
| 设置 | 28 | 25 | 3（三个 120×120 的 `Switch`） |
| **合计** | **73** | 66 | **7（9.6%）** |

### 17.2 **规则更正（重要）**：composer **在**语义树里

审计打印出 composer 节点的**原始属性**：

```
<class="android.widget.EditText", text="", content-desc="", hint="输入消息，或继续输入命令名…",
 clickable="true", focusable="true", bounds="[1060,1891][2270,1996]">
```

⇒ 它**确实在 uiautomator 语义树里**（`clickable`/`focusable` 都为 true），只是提示文案走 **`hint`** 属性、`text`/`content-desc` 为空。
此前记录的「composer **不在** uiautomator 语义树里」（AGENTS §5.3 ④ / TROUBLESHOOTING T16）是**因为只匹配 text/content-desc**得出的错误结论。
本轮已更正：**AGENTS.md §5.3 ④** 改写为「在语义树里、但没有 text/content-desc，按 `class=EditText`/`hint` 或坐标定位」，**TROUBLESHOOTING T16** 加「已更正」说明。
（同屏第二个 EditText = 会话页搜索框，`hint="搜索会话（标题 / 目录）"`。）

### 17.3 B19：官方两套主题的非默认亮度变体无稿（FACT）

- 代码：`pipoc`（21）与 `pipog`（22）均 `brightnessVariants: true`（`ui/theme_specs.dart:1277,1326`）；
- 稿侧画布实测：`pipog_phone_portrait_chat.png` 三采样点均 **(33,33,33)=#212121**（= `pipog.dark.canvas`）⇒ **暗稿**；
  `pipoc_phone_portrait_chat.png` = (250,249,245) ⇒ 亮稿；
- 渲染目录：**22 套 × ~10 张**（`aurora` 10 / `bento` 11 / …），官方两套各 10 张、只覆盖**各自默认亮度**；
- 组件语义已亮度无关：`brandBg`（pipog → `#FFFFFF`）、`brandFg`（pipog → `#0D0D0D`）恒定，只有 `chipBg` 对 pipog+dark 特判 `#383838`（`ui/tokens.dart:179-187`）。

### 17.4 C6：npm 瘦身量化（FACT，本轮重打）

解压后 **13,208,036 B**：`node_modules` 9,876,681（74.8%）、`docs` 1,992,304（15.1%）、`man` 747,418（5.7%）、`lib` 558,302（4.2%）。
删 `docs/`+`man/` 重打：**3,389,735 → 2,823,929 B（−565,806 B，−16.69%）**。产物：`_scratch/paid-batch-a-2026-10-10/npm-slim-test.tgz`。

### 17.5 A8：SAF 单目录授权 —— 现行架构不可行（FACT）

`lib/dir_picker.dart:3-11` 明示：工作区必须是**真实路径**（引擎作为子进程做裸 FS I/O），SAF 的内容 URI + 一次性授权**对 `open()` 无效**；
因此必须开 MANAGE_EXTERNAL_STORAGE 并自建目录浏览器。⇒ 「SAF 单目录授权」在工作区场景**不可实现**（除非把工作区改造成"拷贝进私有目录"的语义）。

### 17.6 待拍板清单

六项可判据选项（P1–P6）已写入 [TODO.md](../../TODO.md)「待拍板口径汇总（2026-10-10）」：18 aurora glow、04/15 徽标专色、
B19 亮度变体、C6 npm 瘦身、A7 TalkBack、A8 SAF（后者已判定不可行、只需拍板"标注为不可行"）。


---

## 18. 第十二批（同日）：A13 第三期**分层抽样第一批**（4pane × 22 套）+ B19 双变体实测（设备侧；无版本变更）

### 18.1 口径与覆盖度（如实）

- 每套主题共 **10 张**稿（7 张手机布局 + 3 张平板：`tablet_portrait` / `tablet_wide_4pane` / `tablet_wide_engine`），
  22 套 ⇒ 200 张；A13 第三期的「210 张」按同一口径（21 套 × 10，或含少量 test/gallery 稿）。
- **手机端未接**（`adb devices` 只有平板）⇒ 7 张手机布局**不可比**；平板可比子集 = 22 套 × 3 = **66 项**。
- 本轮抽样：**布局固定 `tablet_wide_4pane`（平板主布局）× 主题全覆盖 22 套** = **22 项**
  ⇒ 覆盖 **平板可比子集 33%（22/66）**、**三期总量约 10.5%（22/210）**；产物 `shots/a13_<id>_4pane.png`（3200×2136）。

### 18.2 两条方法学修正（本轮实测）

1. **官方主题（21/22）必须先选亮度分段、再点卡片**：只点卡片时，22（pipog）**不会生效**——
   真机画布仍是 (250,250,250)（期望 `#212121`）、非白 0.28（与 pipoc 一致）；
   正确流程（先点「深色」→ 再点 22）⇒ 画布 **(33,33,33) = #212121**、非白 0.9853 ✓。
   ⇒ 抽样首轮的 pipog 图作废，已重拍（覆盖率随之 66% → **100%**）。第三方 20 套是单亮度，点卡片即生效（20/21 号实测均正常）。
2. **固定采样点逐点比对不成立**：真机与稿的**列宽比例**（会话列 26.5% vs 22.3%）与**场景内容**（真机空会话 vs 稿有对话）
   都不同 ⇒ 首轮算出的 Δ（如 pipog Δmed=376）是**伪值**，已作废。
   改用**布局无关**指标：**主色覆盖率** = 稿前 8 主色（各占比 ≥1%，量化步长 8）中，能在真机图颜色直方图里
   找到 Δ≤10 匹配的**占比加权比例**（`tools/pa20_a13_palette.py`）。

### 18.3 主色覆盖率（22 套，FACT）

| 主题 | 覆盖率 | 缺失主色 | 主题 | 覆盖率 | 缺失主色 |
|---|---|---|---|---|---|
| glass | **100%** | — | story | 96% | `#C84800` 3% |
| brutalism | **100%** | — | executive | 96% | `#009860` 3% |
| pipog | **100%** | —（重拍后） | dense | 96% | `#00D0F8` 3% |
| oled | 97% | `#00C848` 3% | aurora | 94% | `#00F898` 3%、`#002028` 1% |
| feature | 97% | `#F89800` 3% | organic | 91% | `#203010` 6%、`#586830` 2% |
| swiss | 96% | `#F80000` 4% | pipoc | 91% | `#202020` 6%、`#E87048` 2% |
| exaggerated | 96% | `#F80078` 4% | flat | 90% | `#0088E8` 9% |
| hero | 96% | `#F84000` 3% | softui | 90% | `#D0E0F8` 5%、`#0880F8` 3% |
| memphis | 90% | `#F8C848` 5%、`#F858B0` 3% | dimensional | 89% | `#0060F0` 9% |
| bento | 88% | `#0050D8` 10% | vaporwave | 87% | `#000080` 5%、`#F860D0` 3% |
| neubrutalism | 88% | `#F8D830` 10% | **skeuomorphic** | **74%** | `#482810` **15%**、`#D8A800` 3%、`#502810` 2% |

**汇总**：中位 **96%**；≥90% 共 16 套；<90% 共 6 套（bento 88 / neubrutalism 88 / vaporwave 87 / dimensional 89 / flat 90 / **skeuomorphic 74**）。
**判读（INFERENCE，非结论）**：缺失主色多是**大面积强调色**（10%/9%/15%）⇒ 提示这些主题在真机上**没有把强调色铺到大面积**
（稿里有大色块）；但覆盖率是**集合级**指标，**不能**判定"哪个元素错了" ⇒ 需按**结构锚点**逐元素复核（下一步）。

### 18.4 B19 双变体实测（FACT，为 P3 选项 A 提供首批判据）

| 变体（无稿） | 流程 | 画布 | 非白 |
|---|---|---|---|
| **22 亮**（pipog + 浅色） | 先「浅色」→ 点 22 | (250,250,250) | **0.2800**（浅色系、**不白屏** ✓） |
| **21 暗**（pipoc + 深色） | 先「深色」→ 点 21 | (33,31,28) | **0.9990**（深色系、不白屏 ✓） |
| 收尾还原 | 浅色 + 21 | (250,249,245) | 0.3484 ✓ |

⇒ 选项 A 的判据①（不白屏）**两个变体都通过**；判据②③（关键语义色对比度 ≥3:1 / 不出现白底白字）需专门采样，**未做**。

### 18.5 收尾（FACT）

主题已还原 **21 + 浅色**；`accel=1`；22 张抽样图与 `pa20.txt` 落在 `_scratch/paid-batch-a-2026-10-10/`。


---

## 19. 第十三批（同日）：A13 抽样**第二张平板布局**（`tablet_wide_engine`）+ 主题切换流程缺陷（设备侧；无版本变更）

### 19.1 覆盖度（FACT）

- 第二布局：`tablet_wide_engine`（宽屏引擎页）× **22 套** ⇒ 累计抽样 **44 项**；
- 平板可比子集 66 项（22 套 × 3 张平板稿）⇒ **覆盖 67%（44/66）**；三期总量 210 ⇒ **约 21%**；
- **第三张（`tablet_portrait`）未抽样**：竖屏下主题选择器/设置页的自动化坐标需重新标定（横竖导航形态不同），本轮未做，
  已在 TODO 如实登记（不是"做过"）。

### 19.2 引擎布局主色覆盖率（22 套，FACT）

**中位 100%**；100% 共 14 套（swiss / exaggerated / softui / oled / hero / feature / story / executive / dense / **pipoc** / pipog 等）；
<90% 共 8 套：**skeuomorphic 47%**（缺 `#482810` **39%**）、bento 74%（缺 `#0050D8` 14%）、glass 78%（缺 `#F8E0F0` 8%、`#F8E8F0` 5%）、
vaporwave 82%（缺 `#000080` 7%）、neubrutalism 83%（缺 `#F8D830` 12%）、flat 85%（缺 `#0088E8` 9%）、memphis 87%、dimensional 88%、aurora 90%。

### 19.3 跨布局稳定候选（FACT + INFERENCE）

两布局均 <90% 的主题 = **skeuomorphic（74%/47%）、bento（88%/74%）、neubrutalism（88%/83%）、flat（90%/85%）、
dimensional（89%/88%）、memphis（90%/87%）、vaporwave（87%/82%）**；glass 仅引擎布局偏低（100%/78%）。
缺失主色集中在**大面积强调色**（9%–39%）⇒ **INFERENCE**：稿里的大色块在真机上可能只用了小面积或根本没画；
**不是结论**，需按结构锚点逐元素复核（判据 Δ≤10）。`skeuomorphic` 缺 `#482810`（深棕）达 15%/39% ⇒ **首选核查对象**。

### 19.4 本轮抓到并修掉的**自动化流程缺陷**（不是产品缺陷，见 LESSONS L51 / AGENTS §5.3 ⑤）

- 分段「浅色/深色」在**当前主题不支持该变体时 `clickable="false"`**（实测 20 号暗-only 时「浅色」不可点）；
- 我原脚本只判"找到节点就点" ⇒ **静默无效**：22 pipog 首轮覆盖率 **66%（伪值）**、21 pipoc 引擎布局 **8%（伪值）**；
- 修正（读可点性 + 先选亮度再点卡片 + 用已知画布像素自证）后，两者均为 **100%**。


---

## 21. 第十四批：A7 全补（语义）（v1.2.29 / 218）

**审计口径修正（FACT）**：把 `hint` 计入「可朗读」后重新定性 7 个无标签节点：
- 两处 `EditText`（composer `输入消息，或继续输入命令名…` / 会话搜索框 `搜索会话（标题 / 目录）`）**带 hint** ⇒ TalkBack 会朗读 ⇒ **不重复加标签**；
- **真正无标签**的是 1 个 `View`（聊天「＋」附件键 `[955,1899][1045,1989]`，连 hint 都没有 —— 全 App 唯一完全无标签的可点控件）+ 4 个 `Switch`（会话过滤 + 设置页 3 个）。

**落地（3 文件 5 处，无视觉改动）**：`PiSwitch` 新增可选 `semanticLabel`（设置页 `_switch(title,…)` 与工具开关两处传名）；
会话过滤开关补 `Semantics(label: '只看当前工作区')`；聊天圆钮 helper 新增 `semanticLabel`（＋/发送/停止生成）。

**真机复扫（FACT，v1.2.29）**：

| 页面 | 可点 | 无标签 |
|---|---|---|
| 引擎 | 9 | 0 |
| 会话 | 10 | 0 |
| 聊天 | 26 | 0 |
| 设置 | 34 | 0 |
| **合计** | **79** | **0（0.0%）**（此前 73 / 7 = 9.6%） |

**未验证**：本机无 TalkBack ⇒ 未做端到端朗读；焦点顺序未设计。

## 22. 第十五批：手机侧覆盖安装 + 冒烟（零成本）+ A8 勘察 + P3/P4 决策落定

### 22.1 手机侧（`3B1647011PA00000`，本轮已接入）

| 项 | 结果（FACT） |
|---|---|
| 之前版本 | **v1.2.13 / 202**（与 TODO 记载一致） |
| 覆盖安装 | `adb install -r pipocket-v1.2.29-…apk` ⇒ **v1.2.29 / 218**，数据保留（`install -r`） |
| 启动 | 前台 = `com.pipocket.pipoc/MainActivity`；截图 **1440×3168** 非白 0.16 ✓ |
| 引擎 | 引擎页关键行 = **`引擎运行中 · 前台 Service · 已自愈 0 次 · 上次自检 1.8s ✓`** ⇒ 手机引擎正常 |
| A9 | 会话页出现 **`全部工作区` / `只看当前工作区`** ✓（v1.2.20 功能在手机端可见） |
| A7 | 4 页（引擎/会话/聊天/设置）**可点 45 / 无标签 0** ✓（手机端同样干净） |
| 收尾 | 返回 launcher（未改手机任何设置）✓ |
| 锁屏 | 冒烟前 `isKeyguardShowing=false` 确认未锁屏（**未做任何解锁/绕过动作**） |

### 22.2 A8 勘察（FACT + 设计定稿，实现待下一轮）

- **现状**：`workspace_manager.dart` 已有**免权限**路径 —— `appExternalDir()` = `/sdcard/Android/data/<pkg>/files`，且 `defaultPath()` 就是它；
  `hasAllFilesAccess()` / `openAllFilesAccessSettings()` 管「任意目录」路径。`dir_picker.dart` 用 `Directory(path).list()`（POSIX）⇒ **任意目录必然要 all-files**（代码依据 `dir_picker.dart:3-11`）。
  ⇒ 「SAF 单目录授权」在**工作区**场景不可行（引擎是子进程、需真实路径），这一点 v1.2.24 已判定；
  **本轮给出「其他实现办法」**：
- **方案 B（定稿，待实现）**：**SAF 选目录 → 一次性拷贝进 App 专属工作区**。
  Kotlin 侧：`ACTION_OPEN_DOCUMENT_TREE` + `takePersistableUriPermission` + `DocumentFile.fromTreeUri().listFiles()` 递归拷贝到
  `<appExternal>/imported/<folderName>/`（带上限与进度）；Dart 侧：新增 method channel 调用，返回新工作区路径并 `enter()`；
  UI：`dir_picker` 在**无 all-files** 时提供「从系统选择目录导入（免『所有文件访问』）」入口，并**明确标注「一次性拷贝、不与源目录同步」**。
  **代价（必须写进 UI/文档）**：占双份磁盘、不同步、大目录耗时长。
- **方案 A（已存在，本轮只做口径确认）**：默认工作区就是 App 专属目录（无需任何权限）⇒ 用户不授权也能用，只是「不是任意目录」。
- **方案 C（不做）**：把工作区 I/O 全面改走 SAF（内容 URI），需把文件拷进私有目录再让引擎读 ⇒ 语义破坏（与在该目录新开 pi 不等价），不在本轮范围。

### 22.3 P3 / P4 决策落定（用户 2026-10-10 拍板）

- **P3（B19 官方两套的「非默认亮度变体」无稿）**：**沿用现状**（亮度无关语义；22 亮 / 21 暗 都不白屏，v1.2.28 前实测非白 0.280 / 0.999）。
- **P4（C6 npm 资产瘦身）**：**不瘦身**（保留完整 `docs/`+`man/`，弃 ~0.57 MB 体积收益）。


---

## 23. 第十六批：A8 换实现落地并真机 E2E（v1.2.30 / 219）

### 23.1 为什么是「导入」而不是「直接授权」（FACT）

工作区必须是**真实文件系统路径**：引擎是 App 的**子进程**、做裸 FS I/O，SAF 的内容 URI + 一次性授权对 `open()`/`spawn` **无效**
（`lib/dir_picker.dart:3-11`）。⇒ 「SAF 单目录授权」在工作区场景不能按字面实现；可行替代 = **把选中的目录拷成真实路径**。

### 23.2 真机 E2E（平板；**全程未授「所有文件访问」**）

用 `appops set --uid com.pipocket.pipoc MANAGE_EXTERNAL_STORAGE deny` 构造真未授权态（`Uid mode: deny` ≠ per-op deny ——
只 `appops set` 不改 uid mode，`isExternalStorageManager()` 仍为 true，**这是本轮踩到的第一个坑**）：

| 步 | 结果（FACT） |
|---|---|
| ① 未授权态打开浏览器 | 横幅「尚未开启『所有文件访问』」+ **新入口「免授权：导入系统目录」**（`[1158,387,1570,507]`）✓ |
| ② 入口 → 二次确认 | 弹窗明示「免权限 / 一次性拷贝 / 不同步 / 同名整目录替换 / 上限 5000」✓ → 「开始导入」 |
| ③ SAF 选择器 | `com.google.android.documentsui/PickActivity` ✓；根目录被系统拦（「无法使用此文件夹」，Android 11+ 正常）|
| ④ 选目录 | 根视图滚到 **`Download`** → **`saf-import-test`** → 「使用此文件夹」 → 二次确认「要允许 PiPocket 访问…」→ **允许** ✓ |
| ⑤ 拷贝结果 | `imported/saf-import-test/{a.txt, b.txt, sub/c.txt}` **完整**；内容逐字 `alpha-1`/`beta-2`/`gamma-3`；`du` 两侧均 19 blocks ✓ |
| ⑥ App 接手 | 回前台**工作区已切到导入路径**（`工作区 · …/files/imported/saf-import-test`）并自动种会话 ✓ |
| ⑦ 负例 | `force-stop` 选择器 ⇒ 回 App 不建目录、不切工作区（取消语义）✓ |

### 23.3 现场恢复（FACT）

`appops --uid allow` 复原 ✓；用 **`/cd /storage/emulated/0/pi agent/default`**（本地命令、**不出网、零计费**）切回原工作区
（界面「正在进入工作区：…pi agent/default」）✓；删测试导入目录与夹具、删测试空会话（剩 **5 条用户会话**）✓；引擎运行 ✓；`accel=1` ✓。
手机 `3B1647011PA00000` 同步装 v1.2.30（数据保留）✓。

### 23.4 本轮踩坑（可复用）

1. **`appops set` ≠ 真未授权**：`isExternalStorageManager()` 看 **uid mode**，必须 `appops set --uid … deny`；
2. **工作区卡在不同布局的位置不同**：4 窗格（聊天页）在右栏 `[2495,950,3165,1260]`；引擎页下右栏被引擎页取代 ⇒ 用「含 `/storage` 且 clickable」的文本定位最稳；
3. **目录被删后工作区选择器打不开**（页面 bootstrap 失败）⇒ 恢复现场时用 **`/cd`** 更稳（本地命令、不出网）。


---

## 24. 第十七批：A13 继续 —— 候选复核（v1.2.30 新基线 + 结构级/元素级两层）

### 24.1 新基线（FACT，v1.2.30 重拍 10 套 × 2 布局）

主色覆盖率（Δ≤10 匹配的占比加权）：

| 主题 | 4pane | engine | 说明 |
|---|---|---|---|
| densities | **96%** | **100%** | 已达标 |
| vaporwave | **95%** | 82% | 4pane 较旧基线（87%）**改善** |
| aurora | 94% | 90% | 与旧基线一致（发光增量已改，但覆盖率是**集合**口径，不敏感） |
| organic | 93% | 92% | 徽标专色已落地，剩余缺 `#203010`（深绿块） |
| memphis | 90% | 87% | — |
| flat | 90% | 85% | — |
| dimensional | 89% | 88% | — |
| neubrutalism | 88% | 83% | 徽标已改，仍缺**大块亮黄**（见 24.2） |
| bento | 88% | 74% | — |
| **skeuomorphic** | **74%** | **47%** | 最差 |

**两布局均 <90% 的稳定候选** = **bento / flat / dimensional / neubrutalism / skeuomorphic**（memphis、vaporwave、aurora 仅单布局 <90%）。

### 24.2 结构级复核（在真机图内搜同族色块，Δ≤40）

| 主题 | 稿色块 | 稿占比 | 真机同族块 | 真机占比 | 结论 |
|---|---|---|---|---|---|
| skeuomorphic | `#482810` | 51.5% | `#402818`（Δ11） | 73.4% | **有同族（背景纹理色调差）** |
| aurora | `#004040` | 11.4% | `#182840`（Δ34） | 54.6% | **有同族（背景渐变）** |
| bento | `#0050D8` | 15.4% | 无（Δ>40） | — | 缺大块强蓝 |
| neubrutalism | `#F8D830` | 13.1% | `#F8E048`（Δ25） | 0.2% | 真机几乎无亮黄大块 |
| flat | `#0088E8` | 10.5% | 无 | — | 缺 |
| memphis | `#F8C848` | 9.6% | `#F0C848`（Δ8） | 0.0% | 真机几乎无 |
| dimensional | `#0060F0` | 8.3% | 无 | — | 缺 |
| vaporwave | `#000080` | 7.9% | `#081888`（Δ27） | 0.6% | 真机几乎无 |

### 24.3 元素级复核尝试（遥测条首格）：**方法不成立，已记录教训**

用「图像顶部 25% 最显著饱和块」当「遥测条首格」比对 ⇒ neubrutalism 出现 **稿选到黄 `#F8D830`、真机选到品红 `#E870C0`**（Δ178）——
因为**两图同一条遥测条的三个格子面积/饱和度排序不同**，启发式选中的不是同一个格子。
⇒ **教训（LESSONS L52）**：元素级 Δ 必须**先在同一元素上建立锚点**（结构/网格定位），不能用「最显著色块」代替。
**可用结论（同族块足够大时）**：bento 遥测首格蓝 = 稿 `#0050D8` ↔ 真机 `#2850C8`（**Δ43**，同族偏暗）⇒ **可辨但非缺失**，可判「按稿微调」项。

### 24.4 下一步（明确）

为 5 套稳定候选建立**元素锚点表**（每套：遥测三格 / hero / 日志区 / 徽标 在稿与真机中的 bbox），再逐元素 Δ≤10；
skeuomorphic / aurora 归为「背景色调差」，除非要求逐像素对齐背景（不建议，代价大收益低）。


---

## 25. 第十八批：A13 元素锚点表 + 口径控制实验（零成本；**含一次自我更正**）

> ⚠️ **已更正（2026-10-10，见 §27）**：本节与 §26 的「高饱和元素系统性偏浅」「候选主题缺失大色块」结论**作废** —— 根因是**真机截图本身是 Display-P3**，此前只转换了稿侧。按两侧同管线重算：skeuomorphic 96/100/97%、neubrutalism 100/96/95%，仅 bento 仍偏低（88/74/88）。L53 的「控制实验」方法仍有效，但**锚点须同时钉两侧色彩空间**（L54）。

### 25.1 元素锚点表（结构配对，Δ≤10 判据）

**方法**：两图**各自自适应定位遥测条**（逐行饱和度均值 → 顶部 40% 内首个持续高饱和行带），跳左侧 rail（宽 6%），
带内按颜色跳变切格，**按左→右序号配对**（不再用「最显著色块」，见 L52）⇒ 再取**众数色**比对（避免文字污染中位数）。

| 主题 | 格1 稿/真机 | Δ | 格2 | Δ | 格3 | Δ | 结构一致性 |
|---|---|---|---|---|---|---|---|
| bento | `#0050D8` / `#2850C8` | 43 | （单格 hero） | — | — | — | 条带高度 8.2% / 10.0% |
| flat | `#0088E8` / `#4080D8` | 67 | `#00A038` / `#589850` | 92 | `#F81820` / `#D04838` | 67 | **格宽 28/32/32% ↔ 30/30/30%** |
| neubrutalism | `#F8D830` / `#F8D870` | 64 | `#00E0E8` / `#80D8E0` | 129 | `#F850C8` / `#E870C0` | 37 | 3 格 ↔ 3 格 |
| memphis | `#F8C848` / `#F8D070` | 41 | `#00D898` / `#60D0A0` | 97 | `#F858B0` / `#E870B0` | 29 | 3 格 ↔ 3 格 |
| skeuomorphic | `#583018` / `#784818` | 40 | （单格） | — | — | — | 条带 3.5% / 5.1% |
| vaporwave | `#102858` / `#1840A0` | 76 | — | — | — | — | — |
| **中性锚点（控制组）** | memphis rail `#F8F8F0`/`#F8F0F0` **Δ8**；memphis 条下背景 **Δ0**；flat rail/背景 Δ11.3 | | | | | | ✓ |

⇒ **元素级 Δ≤10 命中 3/24**；**中性元素全中、高饱和元素全偏**，且**格子宽度结构一致**（说明配对正确、不是错位）。

### 25.2 口径控制实验（**本轮先得错误结论，后自我更正**）

- **先**（py4）：同一批元素改用「稿按 sRGB 直读」比对，平均 Δ **67.3 → 37.7**（neubrutalism 青 128.5→40.8、flat 绿 91.6→29.9、bento 蓝 43.1→17.9）
  ⇒ 我一度判「偏差主要来自色彩管线」。
- **再**（py7 控制实验）：用**已知锚点**（pipoc π logo，真机此前实测 `#E8704E`）分别读数 ——
  **P3→sRGB = `#E8704E`（Δ 0.0 ✓✓）**；sRGB 直读 = `#D97757`（Δ 18.8 ✗）；中性锚点两种口径都 ≈ 同值。
  ⇒ **既有 P3→sRGB 口径是正确的**；py4 的「不转换更好」是**伪结论**（对这几套的高饱和格只是"恰好"更接近），已作废。
- **更正后的结论（FACT）**：候选主题的高饱和**格子填充确实比稿浅**（Δ29–129），是**真实差异**，不是比对误差、不是错位
  （格子宽度结构一致、中性锚点 Δ0–11 已排除管线与布局因素）。

### 25.3 更正后的候选清单（元素级证据）

| 主题 | 偏差元素 | Δ | 结论 |
|---|---|---|---|
| **neubrutalism** | 遥测格2 青 | **129** | 真机明显更浅 |
| **memphis** | 遥测格2 绿 | **97** | 同上 |
| **flat** | 格2 绿 / 格1 蓝 / 格3 红 | **92 / 67 / 67** | 三格整体更浅（可能叠了亮渐变） |
| **vaporwave** | 遥测格1 | 76 | 更浅 |
| **bento** | 遥测 hero 蓝 | 43 | 略浅 |
| **skeuomorphic** | 遥测格1 棕 | 40 | 略浅 |
| dimensional / aurora | 条带未检出（形态不同：无高饱和横带） | — | 需另设锚点 |

⇒ 下一步「按稿补绘」= **把这几套的遥测格填充改为稿的实色**（或去掉导致变浅的叠加层）；需用户点头（超出 ① 已批准的 18/04/15 范围）。

### 25.4 复用规则（已回写 LESSONS L53）

1. **比对前先钉死色彩管线，并用「已知锚点」做控制实验自证**：本轮 py4 差点把**真实差异**写成「口径问题」，
   靠 pipoc π logo 的 Δ0/Δ18.8 对照才纠正；中性锚点对口径不敏感，**必须用饱和色锚点做判别**；
2. 元素锚点的**结构证据**（如格子宽度 28/32/32% ↔ 30/30/30%）能证明「配对正确」，用来排除错位；
3. 取色用**众数**、不用中位数（格内文字会污染中位数，本轮曾把 `#008AEC` 中位数拉成 `#4286DE`）。


---

## 26. 第十九批：A13 竖屏抽样完成 ⇒ **平板可比 66/66**（零成本，无代码改动）

> ⚠️ **已更正（2026-10-10，见 §27）**：本节的**覆盖率数字与「候选收敛」结论**受设备侧 P3 未转换影响而偏低；抽样动作与踩坑记录仍有效。更正后中位覆盖率 96%（原 93%），**仅 bento 三布局均 <90%**。

### 26.1 竖屏抽样（22/22）

**竖屏标定（FACT）**：平板竖屏下 App **仍用左侧 rail**（不是底部导航，`rail 设置` 在 `[58,705,133,840]`）；
主题选择器两列网格、行距 230、亮度分段在 `y≈581..633`（`浅色 [341,587,399,627]` / `深色 [424,581,533,633]`）。
官方主题（21/22）按 AGENTS §5.3 ⑤ **先选亮度再点卡片** ✓（本轮再次验证该规则）。

**踩坑（可复用）**：① 选择器**开着**时 rail 点不动 ⇒ 每轮先尝试「关闭」；② 设置页较长，
「选择主题」可能落在折叠下方 ⇒ 改为**滚动查找**（`find_scroll`）后 22/22 全部成功。

### 26.2 三布局覆盖率（v1.2.30；P3→sRGB 管线）

| 主题 | 4pane | engine | portrait | 竖屏缺失主色 |
|---|---|---|---|---|
| bento | 88% | 74% | **88%** | `#0050D8`(9%) |
| neubrutalism | 88% | 83% | **87%** | `#F8D830`(7%) |
| skeuomorphic | 74% | 47% | **51%** | `#482810`(**35%**) |
| glass | — | — | 89% | `#F8C8F0`(6%) |
| vaporwave | 95% | 82% | 88% | `#481048`(7%) |
| flat | 90% | 85% | 91% | `#0088E8`(5%) |
| dimensional | 89% | 88% | 95% | `#0060F0`(4%) |
| memphis | 90% | 87% | 93% | `#F8C848`(5%) |
| aurora | 94% | 90% | 95% | `#004040`(4%) |
| organic | 93% | 92% | 96% | `#203010`(4%) |
| dense | 96% | 100% | 100% | — |
| 其余 11 套（swiss/…/pipog） | — | — | **100%** | — |

⇒ **覆盖度**：平板可比 **3 布局 × 22 套 = 66/66 全部抽到**（另加 10 套的第二布局）；42 项已测样本**中位 93%**、最低 47%。

### 26.3 候选清单收敛（三布局口径）

- **三布局均 <90%** ⇒ **bento / neubrutalism / skeuomorphic**（最稳的改进对象；skeuomorphic 竖屏仍 51%，缺 `#482810` 35%）。
- 竖屏单布局 <90%：glass 89%、vaporwave 88%（其余布局 ≥90% ⇒ 随布局波动，与「色块面积随版式变化」一致）。
- flat 竖屏 91% / dimensional 95% / memphis 93% / organic 96% / aurora 95% ⇒ 这三套的偏差**不跨布局稳定**。

### 26.4 与元素级结论的关系

元素级（§25）已证明：**中性锚点吻合（Δ0–11）、高饱和元素系统性偏浅**（遥测格 Δ29–129）。
竖屏覆盖率给出**独立的第三布局证据**：skeuomorphic（背景/遥测格）与 bento / neubrutalism（遥测 hero 与三格）在三布局都偏低
⇒ 若要「按稿补绘」，优先这三套；**仍需用户拍板**（超出 ① 已批准的 18/04/15 范围）。


---

## 27. 第二十批：A13 补绘三套 + **设备侧色彩空间更正**（v1.2.31 / 220）

### 27.1 三处补绘（全部有实测判据）

| 主题 | 旧值（≈稿未转换直读） | 新值（稿 P3→sRGB） |
|---|---|---|
| bento accent | `0xFF1E56D0`（直读 `#1C54D0`） | **`0xFF0054D8`** |
| neubrutalism 遥测三格 | `#FFDE59` / `#5CE1E6` / `#FF66C4` | **`#FCDC30` / `#00E4E8` / `#FC54C8`** |
| skeuomorphic 条带渐变 | `[warn@30%, bgRaised]` | **`#63381C → #522C14`** |

### 27.2 真机终验（两侧都 P3→sRGB → 全部 PASS）

bento **Δ0.0**；neubrutalism **0.0 / 0.0 / 4.0**；skeuomorphic **0.0 / 0.0 / 5.7 / 9.8**。

### 27.3 更正：**真机截图是 Display-P3**（FACT）

- **判据**：代码常量 → 截图像素 = **sRGB→P3**（黄 `#FCDC30`→`#F7DD57`：B+37；蓝 `#0054D8`→`#2253D0`：R+34；
  对照 pipoc `#E87048`→`#E8704E` Δ≈2）；**中性色在两种管线几乎不变** ⇒ 长期未被发现。
- **影响**：§25/§26 里所有**高饱和**元素的 Δ（25–130）与"偏低覆盖率"都是**把设备 P3 当 sRGB 比**的伪值；
  中性锚点吻合这件事**恰好掩盖**了错误（LESSONS L54）。
- **更正后重算**（两侧同管线）：三布局覆盖率**中位 96%**（原 93%）；**skeuomorphic 96/100/97%**（原 74/47/51）、
  **neubrutalism 100/96/95%**（原 88/83/87）、glass 100%、vaporwave 95/84/100%、aurora 100/90/95%、dense 100/100/100%；
  **三布局仍 <90% 只剩 bento（88/74/88）**。

### 27.4 残余与下一步

- **bento**：engine 布局缺 `#0050D8` 约 9% ⇒ 疑为设计里**第二处蓝色块**（hero 之外的元素，如日志卡/指标块）；需单独定位。
- **同一根因族第三次出现**（L16→L31→L53→**L54**）⇒ 已立规则：**A13 任何比对先声明两侧色彩空间**，且**锚点必须用高饱和色**。


---

## 28. 第二十一批：A8 残余（进度反馈）+「最近」核实（v1.2.32 / 221）

### 28.1 改码（三处）

Kotlin：`pickerChannelRef` 保存通道 → `copyTree` 每 **25** 个文件在 UI 线程 `invokeMethod("importProgress", {copied})`；
Dart：`WorkspaceManager.onImportProgress` + `_ensureProgressHook()`（幂等）→ `dir_picker` 显示**不可点掉**的
「正在导入…／已拷贝 N 个文件」弹窗（300ms 刷新；结束取消 timer 且回调置 null）。契约 `a8_import_progress_test` **17 条**。

### 28.2 「最近」核实（FACT，**更正先前登记**）

先前 §23.7 记「导入目标不在最近列表」——本次 dump 浏览器页可见 `最近：default / saf-import-test / Download` ⇒
**导入目录本来就会进「最近」**（`setCurrentPath()` 已写 `_kRecent`）⇒ **该残余不成立**，已更正。

### 28.3 未取证：进度弹窗真机截图（如实）

三次尝试（`qd1`/`qd2`/`qe1`）都在 **SAF 选择器**卡住：选择器保留上次视图状态，`Download`/夹具名匹配不到 ⇒ 未到「允许」步、
App 未回前台 ⇒ **拿不到进度窗口截图**。触发条件与现象已记录；**结论：不声称 PASS**。
**下一步**：① 先 `am force-stop com.google.android.documentsui` 再干净走一遍；② 建议给 `ACTION_OPEN_DOCUMENT_TREE` 加
`EXTRA_INITIAL_URI`（指向 Download/共享存储根）—— 同时改善 UX 与自动化确定性。

### 28.4 现场恢复（FACT）

`appops --uid allow` ✓；浏览器页「在当前目录新开会话」回默认工作区 ✓；删 `imported/` 与 `/sdcard/Download/saf-*` 夹具 ✓；
**v1.2.32** / 引擎运行中 / **5 条用户会话** / `accel=1` ✓。


---

## 29. 第二十二批：进度窗口取证尝试（**失败并定位根因**）+ `EXTRA_INITIAL_URI` 实验证伪回退（v1.2.33 / 222）

### 29.1 尝试记录（共 8 次，全部停在同一处）

`qh1` / `qj1` / `qk2` / `ql1` / `qm1`（含「先 force-stop 选择器」「长等待 10s」「文本优先→坐标兜底」「逐级进入」四种策略）
⇒ 每次都停在 **DocumentsUI 树选择器**：`ⓘ` 台面标题 = 设备名、按钮显示**「无法使用此文件夹」**（= 当前处于**不可选**的根层级）。

### 29.2 根因（FACT，节点与像素双证据）

- `ql1` dump：选择器**各层容器 box = 全屏**且 `clickable=false`；带标签的只有工具栏（`显示根目录`/`新建文件夹`/`排序方式…`/`更多选项`）
  与表头（`名称/升序/类型/大小`）；内容条目（根条目、文件夹行）**标签节点 `clickable=false`**。
- `ql2` 探针：点「显示根目录」后**一度**出现 72 个带标签节点（含 `Xiaomi Pad 7S Pro 12.5`、`移动硬盘`、文件行）
  ⇒ 说明**列表加载完成后**语义树是丰富的；但**可点容器无文本、且按标签坐标点击不导航** ⇒ 自动化仍不可控。
- `qm1`（长等待 10s + 文本优先 + 坐标兜底）：仍停在根层级。
- **对照**：`EXTRA_INITIAL_URI` 的 **root URI** 与 **文档 URI（`primary:`）** 两种形式都试过 ⇒ 视图**完全相同** ⇒ 该 extra 在本机 MIUI **不生效**。

### 29.3 处置（按"外科手术 + 不留投机代码"）

- **回退** `EXTRA_INITIAL_URI`（v1.2.33 重打包）：源码留注释说明证伪结论；契约断言 `!kt.contains('putExtra(')`
  + `kt.contains('已回退')` **防将来顺手加回去**。
- **未受影响**：导入链路本身在 v1.2.30 已完成完整真机 E2E（§23：内容逐字一致、`du` 一致、取消负例）。
- **遗留**：进度弹窗的**真机截图**需人工触发（[VERSIONS-v1.2.33.md](../../pipocket/releases/VERSIONS-v1.2.33.md) §5 给了 30 秒路径）。

### 29.4 过程中踩到的两个工具坑（已升级为 LESSONS L55）

1. **`adb shell sh -c '<cmd>'` 会被 adb 拆参** ⇒ 设备端 `sh -c i=1` 成一条、`while` 变孤立命令（`syntax error: unmatched 'while'`），
   夹具**从没生成对**（旧脚本读到的「38 个」是历史残留）。正确做法：**整条命令作为单个参数**传给 `adb shell`。
2. **PowerShell 内联 python 会被插值**（`$(...)`、`$i` 在 pwsh 层先展开，报 `i+1: not recognized`）⇒ 含 `$`/引号/括号的脚本
   **一律落盘为 .py 文件再执行**（本环境第 4 次踩到，前 3 次已在 L41–L43 记录同类）。

---

## 30. 第二十三批：**色彩管线复核更正**（2026-10-10，**第四次自我更正**；v1.2.34 / 223）

### 30.1 起因与结论（FACT）

复核「bento engine 缺 `#0050D8` 9–14%」时发现：**设计稿文件是 sRGB，不是 P3** —— `qb6`/`qb7`（v1.2.31）
把稿也做了 P3→sRGB，等于**二次转换**。三条独立控制实验（稿原像素 vs 规格 hex，逐字节）：

| 证据 | 稿原像素 | 出处 |
|---|---|---|
| bento hero（`bento_tablet_wide_engine.png`，无 ICC） | **`#1E56D0`** | = 规格 `01-Bento-Box-Grid.md:26`「Card 核心统领块」值 |
| bento 日志块（同图 y=74.0–81.5%） | **`#1E56D0`**（与 hero 同值） | 依赖已排查：规格 §二 明示 Code & Terminal = `#1E2220`，稿此处是渲染偏差 |
| neubrutalism 遥测三格 | **`#FFDE59` / `#5CE1E6` / `#FF66C4`** | = v1.1.49 原实现值（逐字节） |
| skeuomorphic 面板基体 | **`#3A2312`**（y=111–178 主段） | = 规格 `20-Skeuomorphism.md:15`「马鞍棕皮革基底」值 |

设备侧口径**本来就是对的**：v1.2.30 真机（代码 `#1E56D0`）raw (46,85,201) → P3→sRGB = `#1E56D0`（Δ0.0）。
⇒ **正确管线 = 稿直读 + 真机 P3→sRGB**（即 v1.2.31 之前一直用的口径）；**稿不得转换**。

### 30.2 因错误管线引入的改动（已在本轮更正）

| 位置 | v1.2.25→v1.2.31 误值 | 本轮更正为（稿直读） | 依据 |
|---|---|---|---|
| bento accent | `#0054D8`（v1.2.31） | **`#1E56D0`** | 稿 hero 原像素 + 规格 §二 |
| neubrutalism 遥测三格 | `#FCDC30`/`#00E4E8`/`#FC54C8` | **`#FFDE59`/`#5CE1E6`/`#FF66C4`** | 稿原像素（qq4：255,222,89 / 92,225,230 / 255,102,196） |
| skeuomorphic VU 面板渐变 | `#63381C→#522C14`（v1.2.31）、`[warn@30%,bgRaised]`（更早） | **`#5A3821→#3A2312→#341F10`** | 稿逐行采样（qq4：y=20 `#784E2D` → y=111 `#3A2312` → y=176 `#341F10`） |
| 04 徽标底 | `#FFDC33`（v1.2.25） | **`#FFDE59`** | 稿 π logo / 模型键原像素 `(255,222,89)` |
| 15 徽标底 | `#5D6C30`（v1.2.25） | **`#606C38`** | 稿 `(96,108,56)`；= 规格 `15-Organic-Biophilic.md:26`「草木鼠尾草绿」 |
| aurora 主键晕 | `#00F998`（v1.2.28） | **`#00F5A0`** | 稿贴边原像素（= 该套 accent） |

未改：aurora 卡面晕 `#00695F` —— 该效果为**增量向量近似**（设备侧读数口径正确），直读下稿增量 ≈ (−3,+44,+35)
vs 设备 ≈ (−12,+36,+24)（向量 Δ≈16）；绝对色受 mesh 画布限制（残余见 §20/§30.4）。

### 30.3 正确管线下的覆盖率重算（qq5：稿直读 / 真机 P3→sRGB）

- **中位 100%、最低 86%**（原 qb7「中位 96%」是错误口径）；**三布局均 <90% 的主题 = 无**。
- 三套原候选：bento **100/97/96%**、neubrutalism **100/100/95%**、skeuomorphic **100/97/100%**
  ⇒ 「候选收敛（bento/neubrutalism/skeuomorphic）」**作废**（原低值是二次转换造成的伪缺失）。
- 逐 v1.2.30 截图明细（qq6）：vaporwave engine 86%（`#000080` Δ18 / `#C0C0C0` 未进截图视野——工作区卡在折叠下方）、
  organic engine 92%（`#283018` Δ14）、memphis engine 97%（`#F8E0E0` Δ14）、aurora engine 98%（`#004040` Δ11）
  ⇒ 均为 ≤3% 边缘色或视口裁切，非缺整块。
- bento engine 缺失明细 = `#E8E0D0`(3%)（工作区框 `paneAlt` 边界量化），**无大块缺失** ⇒ 原「缺 `#0050D8`」
  实为「稿把日志/思考块画成 hero 蓝，而规格定义为深色」的**稿内渲染偏差**（机有/稿无的反向），已按规格维持实现。

### 30.4 教训与残余

- **闭环陷阱（本轮核心教训）**：把代码改成「错误转换的稿值」后，再用**同一个错误转换**验证 ⇒ Δ0 假 PASS。
  离开独立锚点（规格 hex、逐字节原像素）后立刻穿帮 ⇒ 升格 LESSONS **L56** + AGENTS §5.3。
- 残余：aurora 卡面晕为近似值（§20 遗留）；bento 日志块「稿蓝 / 规格深」维持规格（如需按稿改 codeBg，需拍板）。
- 证据：`tools/qq1_bento_missing_blue.py`～`qq6_missing_detail.py`；输出 `qq5.txt`。

---

## 31. 第二十四批：**v1.2.34 → v1.2.35 设备复核收尾**（2026-10-10，收尾补记；上轮会话在取证后中断，本条据 mtime + 产物 + 截图回填）

### 31.1 两次构建的边界（FACT，按源文件 mtime + 产物重建）

| 构建 | 版本 | 内容 | 依据 |
|---|---|---|---|
| 第 1 次 | **v1.2.34 / 223**（中间构建，产物被覆盖、未入 `releases/`） | `theme_specs.dart`（bento accent `#1E56D0`、aurora 主键晕 `#00F5A0`）+ `tokens.dart`（04 `#FFDE59` / 15 `#606C38`）+ `theme_fidelity_test` 断言 | `theme_specs.dart` mtime 19:21、`tokens.dart` 19:18、`theme_fidelity_test` 19:20 |
| 第 2 次 | **v1.2.35 / 224**（交付物） | `theme_signature.dart`（neubrutalism 三格回稿值 + skeuomorphic VU 表盘/指针 + 面板三段渐变）+ `theme_repaint_test` + 版本号三处 | `theme_signature.dart` mtime 20:36、`app_version.dart`/`pubspec.yaml` 20:32、构建 20:39、装机 20:41:39 |

（`dumpsys package` 的 `lastUpdateTime=2026-10-10 20:41:39` ⇒ 20:42–20:47 的 `qv1_*` 截图 = **v1.2.35**。）

### 31.2 qv1 截图集（v1.2.35 设备实测，横屏 3200×2136）

| 主题 | 页面 | 截图 | 非白比 |
|---|---|---|---|
| 01 bento | 聊天/引擎 | `qv1_bento_chat/engine.png` | 0.3720 / 0.4450 |
| 04 neubrutalism | 聊天/引擎 | `qv1_neubrutalism_chat/engine.png` | 0.8601 / 0.5755 |
| 15 organic | 聊天/引擎 | `qv1_organic_chat/engine.png` | 0.8508 / 0.5151 |
| 18 aurora | 聊天/引擎 | `qv1_aurora_chat/engine.png` | 0.9961 / 0.9952 |
| 20 skeuomorphic | 聊天/引擎 | `qv1_skeuomorphic_chat/engine.png` | 0.9999 / 0.9987 |
| 21 pipoc（对照） | 聊天/引擎 | `qv1_pipoc_chat/engine.png` | 0.9989 / 0.9974 |

（`qv1.txt`；括号内主题名 = dump 读到的选择器卡片标签，逐套对上；收尾回 21 pipoc、`accel=1`。）

### 31.3 颜色量化复核（qv2，真机 P3→sRGB vs 稿直读；见 `qv2.txt`）

| 元素 | 设备读数 | 稿目标 | Δ | 判定 |
|---|---|---|---|---|
| bento hero（引擎页） | `#1C54D0` | `#1E56D0` | **2.8** | ✅ |
| neubrutalism 格1 黄 | `#FCDC58` | `#FFDE59` | **3.7** | ✅ |
| neubrutalism 格2 青 | `#5CE0E4` | `#5CE1E6` | **2.2** | ✅ |
| neubrutalism 格3 洋红 | `#FC64C4` | `#FF66C4` | **3.6** | ✅ |
| 04 π logo / 模型键 | `#FCDC58` | `#FFDE59` | **3.7** | ✅ |
| 15 π logo / 模型键 / 引擎徽标 | `#606C34` | `#606C38` | **4.0** | ✅ |
| 21 pipoc π logo（独立对照） | `#D87454` | `#D87050` | **5.7** | ✅ |
| skeuomorphic 面板中带（y=290） | `#362010` | `#3A2312` | **5.0** | ✅ |

（Δ 全部 ≤10；qv2 脚本随后对 `a13h_*`（v1.2.31 旧图）的分支因**路径在另一证据目录**而中断 —— 不影响上表，旧值对照见 §31.4。）

### 31.4 skeuomorphic 竖直剖面（qv3，`qv3_profile.txt`）

- 稿（sRGB 直读，x=400）：顶带 `#54341D~#593820` → 中带 `#3A2312` → 底 `#331F10`。
- 设备 **v1.2.35**：顶带 `#57361F`（Δ≈1）、中带 `#372010`（Δ≈5）、下带 `#331D0E`（Δ≈3）⇒ **三段全部 ≤10**。
- 设备 **v1.2.31（旧）**：中带 `#552E14`（Δ≈30）、顶/底同族偏亮 ⇒ 与 §30.2 的「过度饱和误读」吻合。
- **VU 表盘取证**（`qv5_vu_check.txt`）：v1.2.35 设备截图中 **`#F7F3E8`（规格「VU Meter Face」）命中 26,179 px**，
  指针 `#D01314`（规格「VU Needle」）在 x=400/y=252 命中 ⇒ **v1.2.35 的 VU 回写已在设备上生效**。

### 31.5 稿标题药丸剖面（qv4，`qv4_pill.txt`）

- 稿：药丸基体 `#56351E`（横剖面 x=140..450 恒值）、纵剖面顶 `#784E2D`→`#5A3820`（高光→基体），
  内嵌 VU 区 `#F7F3E8` +刻度 `#C09C5E` ⇒ 与实现的三段渐变 + 米色表盘一致。

### 31.6 收尾状态与三处哈希（FACT）

- 产物 **v1.2.35 / 224**：`pipocket-v1.2.35-arm64-release.apk`，72,330,606 B，sha256 `118d02c9…cf9d6fd`（全量见交付记录）。
- **三处同哈希**：构建镜像 `app-release.apk`（20:39）= `releases/` 副本（20:40，双读 + `zipfile.testzip()` 通过）=
  设备 `pm path` 拉回 `base.apk`（20:41 装机）✅。
- 闸门（本轮补跑）：`dart analyze` **0 issues**；`tools/run-logic-tests.ps1` **45/45 通过**。
- 设备回归：v1.2.35 / 引擎运行中 / 5 条用户会话 / 主题 21 pipoc / `accel=1`。
- **上轮中断点（如实）**：本批只差「文档 + 提交」——`VERSIONS-v1.2.34/35.md`、CHANGELOG、progress/acceptance
  与 pipocket 提交本轮补齐；代码与产物自 20:40 起即冻结、未再改动。

---

## 32. 第二十五批：v1.2.36 / 225 —— A13 bento 日志块按稿 + A3 压缩停止键（2026-10-10，用户拍板后落地）

### 32.1 两项拍板（本批前置）

| 项 | 用户选择 |
|---|---|
| A13 残余：bento 日志/思考块（稿 hero 蓝 `#1E56D0` vs 规格 §二 `#1E2220`） | **按稿改成 hero 蓝** |
| A3 残余：压缩期间无停止按钮 | **现在就做** |

### 32.2 改码（v1.2.36）

- bento：`codeBg: #1E56D0` / `codeHead: #1C4FC0`（稿 `bento_tablet_wide_engine.png` 直读；文字走亮度自适应）。
- 压缩停止：`_compacting`（finally 复位）+ `PiComposer.stopSemanticLabel`（停止压缩/停止生成）+
  `compactFailureText()` 纯函数（`Compaction cancelled` ⇒「已取消压缩（上下文未改动）」）；
  走既有 `abort` RPC（pi 1.0.4：`rpc-mode.js:327` → `session.abort()` → `abortCompaction()`）。

### 32.3 真机复核（FACT，平板 v1.2.36 / 225）

| # | 判据 | 结果 | 证据 |
|---|---|---|---|
| 1 | bento 日志卡众数 = 稿 hero 蓝（Δ≤10） | **`#1C54D0`，Δ2.8**；旧 `#1E2220` 不出现 | `pw1_bento.txt`、`shots/pw1_bento_engine.png` |
| 2 | 压缩期间停止键可见 | 点「压缩」后 **t=2.3s** dump 出现 `content-desc=停止压缩`（box `(2285,1899,2375,1989)`） | `pw2_compact_stop.txt`、`shots/pw2_01_compacting*.png` |
| 3 | 点停止 ⇒ 真取消 | 回执 **`已取消压缩（上下文未改动）`**（t=2.3s）+ 停止键回屏为「发送」 | `shots/pw2_02_after_stop*.png`（composer 局部 ■→↑） |
| 4 | 设备还原 | 代理「默认」/ 超时「5 分钟」/ 主题 21 pipoc / 删夹具会话（5 条）/ `/sdcard/Download/a3big.jsonl` 已删 / `accel=1` | `pw3_cleanup.txt`、`shots/pw3_after_cleanup.png`、`pw4_sessions_after.png` |

**零计费手法（复用 §14）**：`httpProxy=http://127.0.0.1:9` + 空闲超时 30 秒 ⇒ 压缩请求出不了设备；
`/import` 30.6k tokens 夹具（`_scratch/a3-stall-2026-10-10/a3session.jsonl` → `/sdcard/Download/a3big.jsonl`），导入后会话上下文 86% 可见（`pw2_01_compacting.png` 左列）。

### 32.4 闸门与残余

- 闸门：analyze 0 / 逻辑测试 **46/46**（+`compact_stop_test`）/ 单包构建 / 产物双读 + zip + 镜像一致 /
  三处同哈希 **`7CA6D310…F57EB200`**（72,330,910 B）/ 装机。
- 残余（如实）：真实 provider 压缩场景未复跑（本轮机理 + UI 已验，零计费路径）；「上下文未改动」未做字节级 diff；手机侧未复装。
- 交互记录：设备会话 5 条（`pw4_sessions_after.png`）；删除对话框的确认按钮是**整行容器**（x 239..2961 / y 1222..1312），
  按中心点 `(1600,1267)` 才命中（`maxarea` 过滤会把整行滤掉 ⇒ 首轮 `no-confirm` 由此而来，已按中心点补删）。
