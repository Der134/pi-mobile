# -*- coding: utf-8 -*-
"""16 memphis 结案：更新证据 README + 台账 §16。"""
import re

MEM = """# 16 memphis（孟菲斯）第二轮 — **结案：未发现缺陷（无代码改动）**

> 2026-10-09；真机 v1.1.73 / 185；语义反查命中「孟菲斯」；抓图 `16-memphis/{r2,r2fix}/`
> （nonwhite 0.565 / 0.409 / 0.379）。

## 逐元素结论（FACT）

| 元素 | 稿 | 真机 | Δ |
|---|---|---|---|
| 遥测三格（黄/绿/粉） | `#FFD166` / `#06D6A0` / `#FF69B4` | `#FFD166` / `#0AD6A1` / `#FF6AB4` | **0 / 4 / 1** |
| canvas `#FAF8F5` / 运行卡 / KPI 卡 / 页头底 / 引擎栏页头 | 同 | 同 | **0** |
| rail / 会话栏 pane / 会话卡（4pane 1:1） | `#FFF0F5` | `#FEF1F5` | 1 |
| 模型键 | `#FF69B4` | `#FF6AB4` | 1 |
| portrait canvas | `#FFFFFF` | `#FFFFFF` | **0** |
| **日志块 = 本套 `codeBg`** | `#FFD166`（行 558..630） | `#FFD166`（行 669..811） | **0**（按色定位） |
| **工作区路径框 = `paneAlt`** | `#FFE4E1`（竖屏行 784..813 = 30dp） | `#FFE4E1`（竖屏行 1109..1145） | **0**（F-24 ✓） |

## 方法（本轮有效）
**按色定位**代替按坐标取点：在全图逐行统计「与目标色 Δ≤8 的像素占比 >25%」，直接得到「该色横带」的 y 区间。
本轮据此确认「日志块 = `#FFD166`」「工作区框 = `#FFE4E1`」在**稿与真机都存在且同色**，
而先前 `p3cmp` 的「日志块 Δ153 / 工作区框 Δ30 / 聊天栏底 Δ250」全部是**纵向错位或取到内容**的假缺陷（LESSONS L28）。

## 顺带闭环（收口①）
16 的**浅黄 `codeBg` 代码块**真机渲染 = **深色 `vsLight` 语法**（`void/final` 深蓝、字符串暗红、`print` 棕），
证明 v1.1.72 对 04/08/11/13/16 的语法预设修正**已生效**（见 `CODEBLOCK-CLOSED.md` 与
`_scratch/scheme-sweep-2026-10-08/ui-plan-16-2026-10-09/cb16.png`）。
"""
open(r'F:\workspace\pi-mobile\_scratch\ui-plan-16-2026-10-09\README.md', 'w',
     encoding='utf-8', newline='\n').write(MEM)

LED = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\DIFF-LEDGER.md'
s = open(LED, encoding='utf-8').read()
m = re.search(r'### 16 memphis（[^\n]*）\n(.*?)(?=\n### )', s, re.S)
add = """
#### 16 第二轮（r2，2026-10-09，**无代码改动**）

**逐元素复核：未发现缺陷。** 遥测三格 `#FFD166`/`#06D6A0`/`#FF69B4` vs 真机 **Δ0/4/1**；canvas/运行卡/KPI/页头/
引擎栏页头 **Δ0**；rail/pane/会话卡 Δ1；模型键 Δ1；portrait canvas **Δ0**；
**日志块 = 本套 `codeBg` `#FFD166`**、**工作区路径框 = `paneAlt` `#FFE4E1`**（**按色定位**：稿与真机同色同带）✓。

**方法**：**按色定位**（逐行统计目标色像素占比）取代按坐标取点 ⇒ 先前 `p3cmp` 的
「日志块 Δ153 / 工作区框 Δ30 / 聊天栏底 Δ250」确认为**纵向错位/取到内容**的假缺陷（LESSONS L28）。

**顺带**：本套浅黄 `codeBg` 的**代码块真机渲染 = 深色 `vsLight` 语法** ⇒ 收口轮的语法预设修正（04/08/11/13/16）**已验证**。
"""
if m:
    s = s[:m.end(1)] + add + s[m.end(1):]
else:
    s += '\n' + add
open(LED, 'w', encoding='utf-8', newline='\n').write(s)
print('16 docs+ledger updated')
