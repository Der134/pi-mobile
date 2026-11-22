# 收口① 结案：markdown 代码块真机验证（2026-10-09，第 8 轮）

## 结论：**已闭环（真机证据）**

| 项 | 证据 |
|---|---|
| 消息成功送达（此前被 429 阻断） | 会话 `please show a 5-line dart code…`（3 条 · $0.00），提示词与回复均在 |
| **代码块渲染** | 助手回复里的 fenced block 渲染成 `PiCodeBlock`：表头 `Dart · 4 行` + `复制`，正文 `void main() { final greeting = 'Hello, World!'; print(greeting); }` |
| **深色 codeBg（15 organic，`#212B22`）** | 代码块 = **深底浅字** ✓（`_scratch/scheme-sweep-2026-10-08/ui-plan-15-2026-10-09/cb10_04.png`） |
| **浅色 codeBg（16 memphis，`#FFD166`）** | 代码块 = **浅黄底 + 深色语法** ✓：`void/final` 深蓝（`vsLight` keyword `#0000FF`）、字符串 `'Hello, World!'` 暗红（`#A31515`）、`print` 棕（`#795E26`）——**证明收口轮把 04/08/11/13/16 改成 `vsLight` 的修正已生效**（`ui-plan-16-2026-10-09/cb16.png`） |

## 复现配方（已验证）
1. 切 ASCII 输入法：`adb shell ime set com.snapchat.android/com.snap.keyboard.lib.SnapKeyboardIME`
   （中文 IME 组字态会把文本卡在候选栏 ⇒ 发送无效）；
2. 点 rail「聊天」→ 点 composer（弹键盘后 `y≈941..1051`）→ `input text "please show a 5-line dart code example in a fenced code block"`；
3. 点**发送箭头** `(2330, 1000)`（不是 Enter）；
4. 等 20–60s；若出现 `⚠ 429 · 供应商限流` 就稍后重试（本轮第 8 次成功）。
