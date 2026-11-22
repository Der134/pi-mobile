# -*- coding: utf-8 -*-
"""v1.1.74 收尾：交付记录 + CHANGELOG + TODO。"""
import re

DELIV = """# PiPocket 交付版本清单 — v1.1.74 (186)

> 唯一入库的交付记录（`releases/*.apk` 被 `.gitignore` 排除）。生成：2026-10-09 12:2x。
> 本批 = **收尾轮**：新增两个**套级机制** + 22 暗变体比对 + 官方变体接线核验。

## 1. 版本与产物
| 项 | 值 |
|---|---|
| versionName / versionCode | **1.1.74 / 186** |
| pipoc | 72,218,866 B · sha256 `57B5207BE147455888581D779BE49F725220E0DEA7482609D8F6C91729F2C605` |
| pipog | 72,206,994 B · sha256 `197D814F22626819A7E7247F2F007130CDE47D037F7903A49AC9B580990ED182` |
| 装机 | 平板 `02888C1205441540`：pipoc 装 v1.1.74（`1.1.74 / 186`）；pipog 同批入 `releases/`（未装机复验） |

## 2. 新增机制（用户批准「允许加机制」）

| 机制 | 语义 | 落地 |
|---|---|---|
| `PiThemeSpec.workdirBg` | 工作区路径框底色；**null ⇒ `paneAlt`**（F-24 默认） | 15 = `#D8E0D0`（稿值） |
| `PiThemeSpec.pillBg` | 输入 pill 底色；**null ⇒ 画布色**（v1.1.67 多数派默认） | 05 = `#FFFFFF`、17 = `#41144B`（稿值） |

两处使用点：`engine_page.dart` 的 `_workdirCard`、`chat.dart` 的 composer pill —— 都是
`t.spec.X == null ? <原默认> : Color(t.spec.X!)`，**默认行为不变**（仅 3 套取值变化）。

## 3. 真机复验（FACT）

| 项 | 改前 | 改后 | 稿 |
|---|---|---|---|
| **15 工作区框** | `paneAlt #E4ECE0` | **`#D8E0D0`**（竖屏 36 行带 ≈ 30dp ✓；旧值只剩 4 行噪声） | `#D8E0D0` ✓ |
| **05 输入 pill** | `#F5F4F0`（画布） | **`#FFFFFF`** | `#FFFFFF` ✓ |
| **17 输入 pill** | `#28124D`（画布） | **`#41144B`** | `#41144B` ✓ |
| **22 暗变体**（切档后） | — | rail/pane `#171717`、页头/输入 `#212121`、引擎栏页头 `#1E1E1E` **全 Δ0** | 同上 ✓ |

## 4. 官方双变体接线核验（FACT）
- **21**：亮变体 = 稿 **全元素 Δ0**；暗变体 = `_pipocDark` **逐字节** ✓。
- **22**：亮变体 = `_pipogLight` **逐字节** ✓；暗变体 = 稿 **全元素 Δ0**（本轮）。
- **切档方法（已验证，写入工具经验）**：`pick.select(n)` 会因滚动使分段控件坐标失效 ⇒ 正确做法是
  **重开选择器（回到顶部）再点标定坐标**：21 浅色 `(900,458)`、22 深色 `(1032,458)`，随后用 rail 采样校验
  （21 期望 `#F0EEE6` / 22 期望 `#171717`）。

## 5. 闸门
```
dart analyze → No issues found!            ✅
逻辑测试     → 27/27                        ✅
构建         → pipoc 92.3s / pipog 44.1s「√ Built …(68.9MB)」✅
产物哈希     → 双 flavor 与 v1.1.73 均不同   ✅
装机         → versionName=1.1.74 / versionCode=186 ✅
实机复验     → 15 工作区框 / 05·17 输入 pill / 22 暗变体 全部命中 ✅（pipoc）
```

## 6. 仍遗留（如实）
1. **18 aurora 的 motif/glow 强度**：稿与机的 canvas/rail 差异来自极光渐变叠加强度（稿 `#F3F4E6`/rail `#0D101C`、
   机更强）⇒ 若要贴稿需新增「每套 glow/motif 强度」参数（**本轮未做**，属渲染层改动，建议单独一轮）；
2. **19/20 的「页头底」单框疑点**：改 3 框中位复核（预计为假采样）；
3. **markdown 代码块**：已闭环（16 浅黄 codeBg 下 `vsLight` 深色语法 ✓）；
4. **入参条**：已实现，仍无 MCP 端点 ⇒ 未验证；**pipog 未装机**；手机侧延后。

## 7. 证据
`_scratch/ui-plan-{15,21,22}-2026-10-09/`；`_scratch/scheme-sweep-2026-10-08/{15-organic,21-pipoc,22-pipog}/`；
机械脚本 `_scratch/ui-plan-22-2026-10-09/{add_mech.py,verify74.py}`；台账 §15/§21/§22。
"""
open(r'F:\workspace\pi-mobile\pipocket\releases\VERSIONS-v1.1.74.md', 'w', encoding='utf-8',
     newline='\n').write(DELIV)

ROW = ('| **v1.1.74 / 186** | phase-116 | 2026-10-09 | **收尾轮**：新增两个**套级机制** ——'
       '`PiThemeSpec.workdirBg`（null ⇒ `paneAlt`；**15 = `#D8E0D0`**）与 `PiThemeSpec.pillBg`'
       '（null ⇒ 画布色；**05 = `#FFFFFF`、17 = `#41144B`**），使用点各一处、**默认行为不变**；'
       '真机复验：15 工作区框 `paneAlt #E4ECE0 → #D8E0D0`（竖屏 36 行带 ≈30dp ✓）、05 pill `#F5F4F0 → #FFFFFF`、'
       '17 pill `#28124D → #41144B`、**22 暗变体全元素 Δ0**；并核验 **21/22 官方双变体接线**'
       '（21 亮 = 稿 Δ0 / 暗 = `_pipocDark` 逐字节；22 亮 = `_pipogLight` 逐字节 / 暗 = 稿 Δ0）。'
       '切档要点：`pick.select` 滚动后分段坐标失效 ⇒ **重开选择器再点 `(900,458)`/`(1032,458)` + rail 色校验**。'
       '交付记录 `pipocket/releases/VERSIONS-v1.1.74.md` |\n')

ENTRY = """## 时间线（倒序）

### 2026-10-09（二十七期）— 收尾轮：两个套级机制 + 22 暗变体 + 官方双变体核验（v1.1.74 / 186）

**用户指令**：「允许加机制，一轮做完」。

1. **22 暗变体**（此前被工具卡住）：改用「**重开选择器回顶部 → 点 `(1032,458)` 深色档**」⇒
   rail/pane `#171717`、页头/输入 `#212121`、引擎栏页头 `#1E1E1E` **全部 Δ0** ✓（与稿一致）。
2. **机制 `workdirBg`**：15 = `#D8E0D0`（稿值）⇒ 真机竖屏 **36 行带 ≈ 30dp** 命中 ✓（旧 `paneAlt` 仅剩 4 行噪声）。
3. **机制 `pillBg`**：05 = `#FFFFFF`、17 = `#41144B` ⇒ 真机 pill 主色**逐字节命中** ✓。
4. **官方双变体接线**：21 亮 = 稿 **全元素 Δ0**、其暗 = `_pipocDark` 逐字节 ✓；22 亮 = `_pipogLight` 逐字节 ✓、其暗 = 稿 **Δ0** ✓。
5. **仍遗留**：18 的 motif/glow 强度（需渲染层参数，建议单独一轮）；19/20「页头底」单框疑点复核；入参条（无 MCP 端点）。

### 2026-10-09（二十六期）"""

p = r'F:\workspace\pi-mobile\CHANGELOG.md'
s = open(p, encoding='utf-8').read()
s = s.replace('| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n',
              '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n' + ROW, 1)
s = s.replace('## 时间线（倒序）\n\n### 2026-10-09（二十六期）', ENTRY, 1)
open(p, 'w', encoding='utf-8', newline='\n').write(s)

NEW = ('| 收尾轮（v1.1.74） | ✅ 已完成 | **两个套级机制**：`workdirBg`（15=`#D8E0D0`）、`pillBg`'
       '（05=`#FFFFFF`/17=`#41144B`）⇒ 真机逐项命中；**22 暗变体全元素 Δ0**（切档法：重开选择器→`(1032,458)`→rail 校验）；'
       '21/22 官方双变体接线核验通过。**仍遗留**：① 18 的 motif/glow 强度（渲染层参数，单独一轮）；'
       '② 19/20「页头底」3 框中位复核；③ 入参条（需 MCP 端点）；④ pipog 未装机、手机侧延后 |\n')
p2 = r'F:\workspace\pi-mobile\TODO.md'
t = open(p2, encoding='utf-8').read()
m = re.search(r'\| 收口（v1\.1\.72） \| ✅ 已收口四项[^\n]*\n', t)
if m:
    t = t[:m.end()] + NEW + t[m.end():]
else:
    t = t + '\n' + NEW
open(p2, 'w', encoding='utf-8', newline='\n').write(t)
print('docs OK')
