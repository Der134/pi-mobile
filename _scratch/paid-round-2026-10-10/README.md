# 付费轮证据（用户授权「可以花钱」）— B12 图片附件真机 + ISSUE-088 修复 + F5 图像生成能力判定

> 环境：平板 Xiaomi Pad 7S Pro `02888C1205441540`；装机 **v1.2.8/197（before）→ v1.2.9/198（after）**。
> **成本（FACT）**：本轮**真实调用 2 次**（均为视觉转录，各 <$0.01），UI 显示 `$0.00`；其余全部零成本（RPC 查目录、本地 mock）。

## 1. 先决侦察：三家凭证的**模型能力矩阵**（零成本，FACT）

用**临时 agent 目录 + 三家假 key**（不发任何真实请求）跑 pi RPC `get_available_models` ⇒ **35 个模型**的
`input` / `type` / `inputLimits` 全量拿到（原始输出 `rpc_models3.jsonl`，20,158 B）：

| 结论 | 证据 |
|---|---|
| **35 个模型的 `type` 全部是 `chat`** —— **没有任何 `image` 或 `classifier` 类型** | `rpc_models3.jsonl`（逐条打印见 §1 附） |
| ⇒ pi 的 codemode `models.generateImages()` / `models.classify()` **没有可用模型** | pi 侧常量 `MODEL_TYPES = new Set(["chat","image","classifier"])`（`dist/bundle/chunks/execute-MNHU53Y5.js`） |
| ⇒ **F5 的「codemode 图像生成 / 分类器端到端」受「能力/凭证」阻塞，不是预算** | 要做得先加图像类凭证（OpenAI / Google 一类）+ 目录里出现 `image` 类型模型 |
| **支持图像输入（vision）的模型**（`input: ["text","image"]`）至少包括：<br>`deepseek/deepseek-flash`、`moonshotai-cn/kimi-k2.6·k2.7-code·k2.7-code-highspeed·k3`、<br>`opencode-go/{qwen3.7-plus,qwen3.8-flash,qwen3.8-max,glm-5.3-flash,mimo-v2.5·v2.6-flash·v2.6-pro,deepseek-v4-flash-vision-exp,deepseek-v4.1-flash,longcat-2.5-preview-free,space-bunny-free,gpt-5.6-luna,gpt-6-luna,grok-4.6,grok-4.7,muse-spark-1.2/1.3-contributor,kimi-k3,kimi-k2.7-code,minimax-m3}` | 同上 |
| **图像输入硬限制**（`inputLimits.images.resize`）：`maxWidth 2000` / `maxHeight 2000` / **`maxBytes 4,718,592`（4.5 MB）** / `jpegQuality 80` | 同上；**真机佐证**见 §2 |

> **顺带发现（FACT）**：设置页「图片」组那句「图片/文件附件输入（聊天页相册/拍照）属 ISSUE-010 余项，批次3后排期」**已过时** ——
> App 里附图入口**存在且可用**（`chat_page.dart:1009 _pickAndAttach` → `+` 按钮 → `PendingAttachment` 校验/芯片），本轮真机验证通过。

## 2. B12：图片附件（`prompt.images`）真机端到端 —— **PASS（FACT）**

| 步 | 操作 | 结果 |
|---|---|---|
| 1 | 聊天页模型切到视觉模型 `deepseek · deepseek-flash`（目录 `input:["text","image"]`） | chip 变更成功 |
| 2 | `+` → MIUI 文件选择器 → 选一张**文字密集**的截图（`a12c.png` / 后一轮 `a12d.png`）→ 确定 | App 出现附件芯片 `a12c.png · 290KB` |
| 3 | 发送 `Transcribe the exact text of the top tool card in this image. One line only.` | 用户气泡带 `（附件：图片 a12c.png，已作为视觉输入）` + **图片缩略图 + caption** |
| 4 | 模型回复 | **`MCP mcpmock · echo_text`** —— 该字符串**只存在于附图内部** ⇒ **模型真的读到了图** |
| 5 | 第二轮（v1.2.9）附 `a12d.png`，问首行文字 | 回复 **`0:54 10月10日 周六`** —— 同样是**图内状态栏**文字 ⇒ 再次证明视觉输入贯通 |

**旁证（FACT）**：pi 在用户消息后追加归一化注记
`[Image: original 2136x3200, displayed at 1335x2000. Multiply coordinates by 1.60 to map to original image.]`
—— 2136×3200 按 0.625 缩放得 1335×2000，**与目录里的 `maxWidth/maxHeight = 2000` 完全吻合**（§1 的限制在真机生效）。
同时它**顺带暴露了 ISSUE-088**（见 §3）。

**同时验证（FACT，F5 的输入侧渲染）**：用户消息里的图片被渲染成缩略图 + `图片 · image/png · 约 357.3 KB（点图放大）`
—— 即 F5 为「用户附图」加的渲染分支在**真实附图路径**（不是 `/import` 回放）下也工作。

## 3. ISSUE-088：带附图的消息在聊天页出现**两条气泡**（渲染层去重失配）—— 已修 + A/B（FACT）

**根因（FACT）**：`chat_reducer.dart` 的回显去重是**精确文本比对**（`pendingUserEcho.indexWhere((r) => r['text'] == txt)`）。
带附件时，本地回显文本 = `（附件：图片 x.png，已作为视觉输入）\n\n<prompt>`，而 **pi 会在文本后追加 `[Image: …]` 注记**
⇒ 引擎回显与本地文本不再逐字相等 ⇒ 失配 ⇒ 引擎那条被当作**新用户消息**吸收 ⇒ 同一句话两条气泡。

**修复（FACT）**：新增 `ChatReducer._matchPendingEcho()` —— 先精确匹配；不中时，**仅当**「引擎文本以本地文本开头，且多出来的那段以 `[Image: …]` 开头」
才认作同一条（避免把「先发 hi、紧接着真的又发 hi there」误吞）。纯逻辑可测 ⇒ 新增 7 条断言（含 2 条负例）。
`dart analyze` 0；逻辑测试 **31/31 全绿**。

**A/B（FACT）**：
| 版本 | 附件消息气泡数 | 截图 |
|---|---|---|
| v1.2.8 / 197 | **2 条**（重复） | `a_vision_reply.png` |
| v1.2.9 / 198 | **1 条** | `b_after_v129_single_bubble.png` / `c_after_v129_reply.png` |

## 4. 本轮**未做**（如实）

- **A3（compact 大会话 stall）**：本轮未做 —— 需要 >20k tokens 的真实会话（每轮约 2 万 token 输入）。
  **价格预估**：按 deepseek 量级，单轮（~22k 输入 + 少量输出）约 **$0.005–0.02**；计划 **3–5 轮**（含一次故意中止），
  **合计约 $0.02–0.1**；须先启用 Phase-4 诊断面（默认关）才能量「请求已发出 → 收到响应帧」。
- **UNKNOWN（本轮观察，未判定）**：v1.2.9 那轮的助手回复正文渲染**字号/颜色明显小于用户气泡**（截图 `c_after_v129_reply.png`）。
  可能是主题正文样式，也可能是被渲染成「思考块」——**未判定**；要判定需取该消息的块类型（App 私有会话文件不可读）或复现对比。

## 5. 目录内容

- `rpc_models3.jsonl`（35 模型能力原始输出）、`auth3.json` / `models3.json`（三家**假 key**，仅用于列目录）
- 截图：`a_vision_reply.png`（**v1.2.8 双气泡** + 视觉回复）、`b_after_v129_single_bubble.png`、`c_after_v129_reply.png`（**v1.2.9 单气泡**）
- `pa*.xml` / `pm*.xml` / `vb*.xml`：附图选择器、模型列表、结果各步 dump；`metrics.py`（非白比/哈希）
