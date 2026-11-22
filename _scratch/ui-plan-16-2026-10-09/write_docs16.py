# -*- coding: utf-8 -*-
"""收尾：代码块验证结案 + 16 memphis 初测记录（写盘，供 git 提交）。"""
import os

os.makedirs(r'F:\workspace\pi-mobile\_scratch\ui-plan-16-2026-10-09', exist_ok=True)

CODE = """# 收口① 结案：markdown 代码块真机验证（2026-10-09，第 8 轮）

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
"""

open(r'F:\workspace\pi-mobile\_scratch\ui-plan-16-2026-10-09\CODEBLOCK-CLOSED.md', 'w',
     encoding='utf-8', newline='\n').write(CODE)

MEM = """# 16 memphis（孟菲斯）第二轮 — 初测记录（**未定案**）

> 2026-10-09；真机 v1.1.73 / 185；语义反查命中「孟菲斯」；抓图 `16-memphis/{r2,r2fix}/`
> （nonwhite 0.565 / 0.409 / 0.379）。

## 匹配的强信号（FACT，4pane 1:1 + 引擎页归一化）
| 元素 | 稿 | 真机 | Δ |
|---|---|---|---|
| 遥测三格（黄 / 绿 / 粉） | `#FFD166` / `#06D6A0` / `#FF69B4` | `#FFD166` / `#0AD6A1` / `#FF6AB4` | **0 / 4 / 1** |
| canvas / 运行卡 / KPI 卡 | `#FAF8F5` / `#FFFFFF` | 同 | **0** |
| rail / 会话栏 pane / 会话卡 | `#FFF0F5` | `#FEF1F5` | 1 |
| 页头底 / 引擎栏页头 | `#FAF8F5` / `#FFFFFF` | 同 | **0** |
| 模型键 | `#FF69B4` | `#FF6AB4` | 1 |
| portrait canvas | `#FFFFFF` | `#FFFFFF` | **0** |
| 工作区路径框（**竖列扫描**，y 686..725 = 40dp 段） | `#FFE4E1` = `paneAlt` | —（本套未测到同段） | **F-24 复测含 16 ✓** |

## 未定案项（下轮首要）
1. **日志块**：`p3cmp` engine 探针 稿 `#FFD166` vs 机 `#FFFFFF`（Δ153）—— 几乎肯定是**纵向错位**（真机页面更长），
   但**设备侧竖列扫描（x=316, y 440..841）只扫到白卡**（y 440..607、662..841 全白）⇒ 需要先定位真机日志块的 y。
2. **4pane 遥测小块 Δ145**（稿 `#FFD150` vs 机 `#FFE4E1`）：三格是三色，探针很可能一格取黄、一格取粉 ⇒ 同上需定位。
3. **聊天栏底 Δ250**（稿 `#000000`）：与 v1.1.72 的 18 套审计（`#FAF8F5` = canvas Δ0）矛盾 ⇒ 已知的取到内容/黑边框假缺陷。

## 已排除
`p3cmp` 的「工作区框 Δ30」「聊天栏底 Δ250」「日志块 Δ153」均属**未归一化/落点跑偏**族（LESSONS L28），不作为判据。
"""
open(r'F:\workspace\pi-mobile\_scratch\ui-plan-16-2026-10-09\README.md', 'w',
     encoding='utf-8', newline='\n').write(MEM)
print('docs written')
