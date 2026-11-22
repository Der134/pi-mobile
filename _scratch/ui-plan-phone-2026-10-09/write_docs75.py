# -*- coding: utf-8 -*-
"""v1.1.75 收尾：交付记录 + CHANGELOG + TODO（手机线 P-1 部分修复 + 残余登记）。"""
import re

DELIV = """# PiPocket 交付版本清单 — v1.1.75 (187)

> 唯一入库的交付记录（`releases/*.apk` 被 `.gitignore` 排除）。生成：2026-10-09 13:2x。
> 本批 = **手机线（PMA110）首轮修复**：composer pill 高度向稿靠拢（P-1，部分达成）。

## 1. 版本与产物
| 项 | 值 |
|---|---|
| versionName / versionCode | **1.1.75 / 187** |
| pipoc | 72,218,974 B · sha256 `6B2FEAD2E8A8494986C7B678C422B56504EA97A37EE5F5BCB4E606484B14EC37` |
| pipog | 72,207,106 B · sha256 `093D6010BF009A4B4CFFC9E9D73C81FDB442BD8F3F9C4F7EC78585535C62F604` |
| 装机 | **双端均已装 v1.1.75（pipoc）**：平板 `02888C1205441540` + 手机 `3B1647011PA00000`（`Success`） |

## 2. 修复（P-1：手机 composer pill 过高）

**FACT（稿）**：`pipoc_phone_portrait_chat.png` 逐行扫描 ⇒ pill 填充 `#FFFFFF`、边 `#E5E1D6`，**外高 37 dp**（y 716..753）。
**FACT（机，修前）**：`EditText` 高 42 dp + `padding 5×2` ⇒ pill **52 dp**（Δ15）。

| 改动（`chat.dart` composer） | 修前 | 修后 |
|---|---|---|
| `constraints.minHeight`（dense） | 42 | **32** |
| `padding`（dense） | 5 | **2.5** |
| `InputDecoration.contentPadding.vertical`（dense） | 10 | **6** |

**FACT（真机复验）**：手机 `EditText` 仍 42 dp ⇒ **pill 实测 = 47 dp**（`42 + 2×2.5`）⇒ **已达 52→47 的收敛**，
但**未达稿的 37 dp**（`uiautomator` 实测：`InputDecoration.constraints` 封顶无效，42 dp 来自
Material 密集态输入框/圆形按钮的固有尺寸）。

**残余登记（TODO · P-1）**：要再压 10 dp 必须**强制固定高**（`SizedBox`/缩按钮到 27 dp），
代价是**触控目标低于 44 dp 指南**或文字裁切 ⇒ 属「设计保真 vs 可用性」取舍，**需用户拍板**，本轮不擅自做。

## 3. 闸门（全绿）
```
dart analyze → No issues found!            ✅
逻辑测试     → 27/27                        ✅
构建         → pipoc / pipog 均「√ Built …(68.9MB)」✅
产物哈希     → 双 flavor 与 v1.1.74 均不同   ✅
装机         → 平板 + 手机均 v1.1.75（Success）✅
真机验页     → 平板非白比 0.9800（无整页空白）✅；手机 composer 47 dp 实测 ✅
```

## 4. 本轮同时确立的口径（写入证据 ROUND7）
- **chrome 差异**：手机稿**无系统状态栏、无 App 底部导航**，真机两者都有 ⇒ 两边布局**非线性压缩**
  （页头 2 行在机上低 56 dp、composer 在机上高 112 dp）⇒ **禁止整页 1:1 / 单一偏移映射**，
  只做**逐元素各自锚定 + 令牌比对**（同平板 S1 家族）。

## 5. 遗留（如实）
① P-1 残余 10 dp（需拍板）；② P-2「页头第 2 行 +56 dp」待定性（疑 = 状态栏 30 + 设计留白差）；
③ 手机侧 `engine / settings / mcp / landscape` 四视图尚未逐元素比对；④ 入参条（无 MCP 端点）；⑤ pipog 未装机复验。

## 6. 证据
`_scratch/ui-plan-phone-2026-10-09/{README,ROUND4,ROUND5,ROUND6,ROUND7}.md` + `p21_*.png`；台账 §手机线。
"""
open(r'F:\workspace\pi-mobile\pipocket\releases\VERSIONS-v1.1.75.md', 'w', encoding='utf-8',
     newline='\n').write(DELIV)

ROW = ('| **v1.1.75 / 187** | phase-117 | 2026-10-09 | **手机线（PMA110）首轮修复**：composer pill '
       '**52 dp → 47 dp**（稿 37 dp）—— dense 路径 `minHeight 42→32`、`padding 5→2.5`、'
       '`contentPadding.vertical 10→6`；`dart analyze` 0 / 27 测试 / 双 flavor 构建 / **双端装机**（平板+手机）均 ✅。'
       '**确立口径**：手机稿无状态栏、无底部导航 ⇒ 与真机布局**非线性压缩**（页头 +56 dp、composer −112 dp）'
       '⇒ 禁止整页 1:1，只做逐元素锚定 + 令牌比对。残余 10 dp 属「保真 vs 触控目标」取舍，登记待拍板。'
       '交付记录 `pipocket/releases/VERSIONS-v1.1.75.md` |\n')

ENTRY = """## 时间线（倒序）

### 2026-10-09（二十八期）— 手机线首轮修复 + 手机侧比对口径确立（v1.1.75 / 187）

**用户指令**：「继续多轮任务直到达到 UI 可交付并能进行新功能落地的阶段」（已建 Goal，12 轮上限）。

1. **手机侧逐元素比对**：稿 `pipoc_phone_portrait_chat.png`（360×792）与机（1440×3168，21 亮色）同法行特征扫描 ⇒
   稿**无状态栏、无底部导航**，真机两者都有 ⇒ **两边非线性压缩**（页头第 2 行 +56 dp、composer −112 dp）
   ⇒ **禁止整页 1:1 或单一偏移映射**，确立「逐元素各自锚定 + 令牌比对、chrome 差异单列不计缺陷」口径。
2. **P-1 修复**：手机 composer pill 稿 37 dp / 实测 52 dp ⇒ 改 dense 路径三处参数 ⇒ 实测 **47 dp**（收敛 5 dp）；
   再压需强制固定高（触控目标 <44 dp 或裁切）⇒ **登记待拍板**，不擅自做。
3. **闸门全绿**：`dart analyze` 0、27/27、双 flavor 构建、**平板 + 手机双端装机** v1.1.75、平板非白比 0.9800（无空白页）。

### 2026-10-09（二十七期）"""

p = r'F:\workspace\pi-mobile\CHANGELOG.md'
s = open(p, encoding='utf-8').read()
s = s.replace('| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n',
              '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n' + ROW, 1)
s = s.replace('## 时间线（倒序）\n\n### 2026-10-09（二十七期）', ENTRY, 1)
s = s.replace('## 版本总表（当前交付 = **v1.1.74 / 186**）',
              '## 版本总表（当前交付 = **v1.1.75 / 187**）', 1)
s = s.replace('- **代码 HEAD = `83b8f3b`**（2026-10-09：v1.1.74 收尾轮',
              '- **代码 HEAD = v1.1.75（手机线首轮）**；上一里程碑 = `83b8f3b`（2026-10-09：v1.1.74 收尾轮', 1)
open(p, 'w', encoding='utf-8', newline='\n').write(s)

NEW = ('| 手机线（v1.1.75） | ✅ 首轮完成 | 稿/机行特征扫描 + 口径确立（chrome 差异单列）；**P-1** composer 52→47 dp；'
       '双端装机。**P-1 残余 10 dp**（稿 37 dp）需拍板「保真 vs 触控目标」；**P-2** 页头第 2 行 +56 dp 待定性；'
       '手机侧 `engine/settings/mcp/landscape` 四视图待比对 |\n')
p2 = r'F:\workspace\pi-mobile\TODO.md'
t = open(p2, encoding='utf-8').read()
m = re.search(r'\| 收尾轮（v1\.1\.74） \| ✅ 已完成[^\n]*\n', t)
if m:
    t = t[:m.end()] + NEW + t[m.end():]
else:
    t = t + '\n' + NEW
open(p2, 'w', encoding='utf-8', newline='\n').write(t)
print('docs OK')
