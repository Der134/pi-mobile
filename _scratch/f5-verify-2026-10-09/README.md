# F5（ISSUE-085）真机证据 — 输出侧图片渲染（**A/B 对照**）

> 环境：Xiaomi Pad 7S Pro `02888C1205441540`（2136×3200 @400dpi）；
> **A（before）= v1.2.4 / 193**（已交付版，无本修复）；**B（after）= v1.2.5 / 194**（本次交付）。
> **全程零真实调用**：假 key + **设备本地 OpenAI 兼容 mock**（L4 方法）⇒ 不联网、不计费（截图里 `$0.00`）。

## 1. 方法：怎么在不花一分钱的前提下拿到「真实图片块」

| 步 | 做法 | 结果 |
|---|---|---|
| 1 | 造一张可辨认的 PNG（渐变 + 白框 + `F5 IMAGE`）→ `/sdcard/Download/f5pic.png` | 1,675 B，sha256 前 16 `5D476D9EC2616C85` |
| 2 | 设备侧起 mock（`mock_read_image.mjs`，监听 `127.0.0.1:8788`）：**第一轮回一个 `read` 工具调用**，后续轮回纯文本 | 复用 `_scratch/codemode-activation-probe-2026-10-09/` 的脚手架 |
| 3 | 临时 agent 目录 `/data/local/tmp/u9probe/agentF5`（**不碰 App 私有数据**）：`auth.json` 假 key + `models.json` 把 `deepseek.baseUrl` 指向 mock | — |
| 4 | 跑真实 pi：`<nativeLibDir>/arm64/libnode.so …/cli.js --model deepseek/deepseek-v4-pro -p 'read /sdcard/Download/f5pic.png and describe it'` | stdout = `MOCK_F5_TOOL_DONE`（两轮都走完 ⇒ **`read` 被真的执行了**） |
| 5 | 看 pi 落盘的会话文件 | **第 7 条 entry = `role: toolResult, toolName: read`，含真实 image 块**（base64 2,236 字符 ≈ 1,675 B PNG；`mimeType: image/png`） |
| 6 | 把该会话文件原样放到 `/sdcard/Download/f5session.jsonl`，用 **F3 交付的 `/import`** 导进 App | 会话上屏（`5 条`、`$0.00`）⇒ 渲染链被真实驱动 |

**会话文件 entry 一览（FACT，`session_raw.jsonl` 8 行）**：

```
1 type=session        (头行：cwd=/storage/emulated/0/Download)
2 type=model_change
3 type=thinking_level_change
4 type=message role=system      (5,871 B；App 会话列表/聊天页未显示它)
5 type=message role=user
6 type=message role=assistant   (内含 toolCall: read)
7 type=message role=toolResult toolName=read   ← **image 块在这里**（2,650 B 行）
8 type=message role=assistant   (MOCK_F5_TOOL_DONE)
```

## 2. A/B 对照（FACT，同一份会话、同一 `/import` 路径）

| | A：v1.2.4（修复前） | B：v1.2.5（本次） |
|---|---|---|
| 截图 | `a_before_v124.png` | `b_after_v125.png` |
| 工具卡 | 只有一行文本 `Read image file [image/png]`，**图片不显示** | **图片渲染出来**（渐变 + 白框 + `F5 IMAGE`）+ caption `图片 · image/png · 约 1.6 KB（点图放大）` |
| 判读 | 图片块被 `chat_reducer` 静默丢弃（`contentText` 只取 `text`） | 图片块挂到同一张工具卡并在**折叠态也可见** |

放大交互：点图 ⇒ 弹窗（`InteractiveViewer`，maxScale 6）+ caption —— `c_zoom.png`。

## 3. 整页健康度（非白比，判据沿用 LESSONS L25）

| 截图 | 字节 | 非白比 | sha256 前 16 |
|---|---|---|---|
| `a_before_v124.png`（**A：无图**） | 311,050 | 0.9384 | `2d2a3e96bc02fce3` |
| `b_after_v125.png`（**B：有图**） | 332,266 | 0.8383 | `96e66695df64ab75` |
| `c_zoom.png`（放大弹窗） | 289,490 | 0.9985 | `13474bda5f8fccff` |

复算脚本 `metrics.py`（本目录）；全部 ≫ 0。

## 4. 本目录文件

| 文件 | 说明 |
|---|---|
| `f5pic.png` | 测试图片（1,675 B，sha256 前 16 `5D476D9EC2616C85`） |
| `f5session.jsonl` | **pi 真实产出**的会话（10,365 B，sha256 前 16 `B17DE4D06080D067`）⇒ A/B 的输入 |
| `session_raw.jsonl` | 从设备 agentF5 目录拉回的**原始**会话文件（与 `f5session.jsonl` 同源） |
| `mock_read_image.mjs` | 设备侧 mock（第一轮回 `read` 工具调用；sha256 前 16 `A57A84A2E14C8C08`） |
| `auth.json` / `models.json` / `settings.json` | 临时 agent 配置（**假 key**：`sk-mock-fake-not-a-real-key`） |
| 截图 3 张 + `metrics.py` | §2/§3 |
| `ui_*.xml` | 各步 `uiautomator` dump（会话列表、清理前后） |

## 5. 设备还原（FACT）

- 两个导入的探针会话**已删除**（会话页残留 `read /sdcard` = 0；用户会话（`hi`/`please show…` 等）**逐条仍在**）；
- `/sdcard/Download/f5pic.png`、`/sdcard/Download/f5session.jsonl` **已删**；
- 工作区 `/cd` 回 `/storage/emulated/0/pi agent/default`；
- mock 进程已 kill；本轮的临时件（`agentF5`、`mock_read_image.mjs`、`mock-f5.*`）已删；
  **上一次探针**留下的 `/data/local/tmp/u9probe/{pi,pi.tgz,libs,agent*,mock_openai.mjs,…}` **未动**。

## 6. 过程中的发现（如实）

1. **`read` 工具确实会为图片文件产出 image 块**（`dist/tools/…/read.js:27,38`），且 pi 把它写进 `toolResult`
   的 content 数组 —— 与 F5 的假设一致，本方法因此可行。
2. **`contentText()` 刻意不加 `[图片]` 占位**（ISSUE-085 决策）：它参与用户消息**回显去重**，
   加占位会让带图消息匹配失败 ⇒ 重复气泡；图片统一走 `ChatBlock.images` 由渲染层显示（单测已锁该语义）。
3. 会话文件里的 `type=system`（5.8 KB 系统提示）**没有出现在聊天页**（App 的载入路径未把它当消息渲染）；
   本轮 fixture 因此很干净，未额外处理。
4. 终端 `read` 结果里的 `note`（`Read image file [image/png]`）**同时**保留为文本 ⇒ 卡片上「文本 + 图片」并存。
