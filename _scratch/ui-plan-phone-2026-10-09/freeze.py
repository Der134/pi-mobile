# -*- coding: utf-8 -*-
"""用户拍板：P-1 / P-3 均选 (a) 接受 ⇒ 写入 DECISIONS（D21）+ TODO 结项 + CHANGELOG 冻结声明。"""
import re

# ---------- 1) DECISIONS.md：索引 + 正文 ----------
P = r'F:\workspace\pi-mobile\DECISIONS.md'
s = open(P, encoding='utf-8').read()
idx = re.search(r'^\| D20 \| [^\n]*\n', s, re.M)
row = '| D21 | 2026-10-09 | UI 冻结：手机侧两处设计差异**接受为既定取舍**（P-1 composer 高 / P-3 页头密度） |\n'
if '| D21 |' not in s and idx:
    s = s[:idx.end()] + row + s[idx.end():]
SEC = """
---

## D21 —— UI 冻结：手机侧两处设计差异接受为既定取舍（2026-10-09）

### 背景

手机侧（OPPO PMA110，`pipoc_phone_*` 稿 360×792）逐元素比对后余下两处与稿的差异：
**P-1** 手机 composer pill 外高（稿 37 dp / 机 47 dp，已由 52 dp 收敛）、
**P-3** 手机页头密度（两行中心距 38.5 dp vs 稿 19 dp，总占位 74 vs 37 dp）。

### Decision（用户 2026-10-09 拍板：**两项都选 (a)**）

1. **P-1 接受**：维持 47 dp。理由：再压到 37 dp 必须强制固定高（缩圆钮到 27 dp 或裁切文字），
   会破坏 **44 dp 触控目标**；保真让位于可用性。
2. **P-3 接受**：维持现页头密度。理由：手机页头含系统状态栏避让 + 两行语义（标题/路径/团队 + 模型/思考/指标），
   稿的紧凑版未考虑安全区；收紧会牺牲可点区与可读性。

### Impact

- 这两项**不再是「未修缺陷」**，而是**登记在案的既定取舍**（本文件 + [TODO.md](TODO.md) 同步）；
- 手机侧「可比范围内无未解释差异」判据据此成立 ⇒ **UI 正式冻结**（冻结基线 = **v1.1.75 / 187**，代码 HEAD `8b06297`）；
- 后续主题/签名层只做「不改令牌语义」的增量；新功能可在此基线上落地。
- **Rejected**：为贴稿而牺牲触控目标/安全区，或引入「手机专属覆盖」新机制（新机制成本 > 收益）。
"""
if '## D21 —— UI 冻结' not in s:
    s = s.rstrip() + '\n' + SEC
open(P, 'w', encoding='utf-8', newline='\n').write(s)

# ---------- 2) TODO.md：结项 + 冻结状态 ----------
Q = r'F:\workspace\pi-mobile\TODO.md'
t = open(Q, encoding='utf-8').read()
t = t.replace('| 手机线 P-3（页头密度） | ⏳ 待拍板 |',
              '| 手机线 P-3（页头密度） | ✅ 已拍板：选 (a) 接受 |', 1)
t = t.replace('### C. 待用户拍板（决定 UI 是否真正冻结）',
              '### C. 已拍板（2026-10-09：P-1 / P-3 **均选 (a) 接受**，见 DECISIONS D21）', 1)
t = t.replace('### B. 当前状态（2026-10-09，v1.1.75 / 187）',
              '### B. 当前状态（2026-10-09，v1.1.75 / 187 —— **UI 已冻结**）', 1)
t = t.replace('- 判据 1 ✅（平板 05–22 + 手机 5 视图）；2 ✅（唯一残余 = P-1 残余 10 dp、P-3 页头密度，均已登记）；',
              '- 判据 1 ✅（平板 05–22 + 手机 5 视图）；2 ✅（P-1 残余 10 dp 与 P-3 页头密度**已按 D21 接受为既定取舍**）；', 1)
t = t.replace('1. 上述两项拍板后即可**冻结 UI**：此后主题/签名层只做「不改令牌语义」的增量；',
              '1. **UI 已冻结**（冻结基线 v1.1.75 / 187，代码 HEAD `8b06297`；两处取舍见 DECISIONS D21）：'
              '此后主题/签名层只做「不改令牌语义」的增量；', 1)
open(Q, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 3) CHANGELOG：冻结声明（纯文档，不改版本） ----------
C = r'F:\workspace\pi-mobile\CHANGELOG.md'
c = open(C, encoding='utf-8').read()
ENTRY = """## 时间线（倒序）

### 2026-10-09（二十九期）— **UI 冻结**（冻结基线 v1.1.75 / 187，代码 HEAD `8b06297`；纯文档，无代码改动）

**用户指令**：「都选a，写好并全面检查所有文件，我另开对话开始做新功能」。

1. **两项拍板 = 接受**（[DECISIONS.md](DECISIONS.md) D21）：**P-1** 手机 composer pill 维持 47 dp（稿 37 dp）——
   再压需缩圆钮至 27 dp 或裁切，破坏 44 dp 触控目标；**P-3** 手机页头密度维持现状（稿紧凑版未计安全区）。
2. **冻结判据全部成立**（[TODO.md](TODO.md) §UI 冻结判据）：设计稿可见元素全部有据、可比范围内无未解释差异、
   闸门全绿、文档单一权威源同步。
3. **新功能落地前置**：冻结基线上可做 **A1**（默认模型 410 待真机复验）、**A3**（compact stall 不可判定）、
   **A4**（内置 npm 降级修正随下一版）；每版必跑 analyze / 27 逻辑测试 / 双 flavor 构建 / 双端装机 / 截图验页 / 文档同步。

### 2026-10-09（二十八期）"""
if '（二十九期）— **UI 冻结**' not in c:
    c = c.replace('## 时间线（倒序）\n\n### 2026-10-09（二十八期）', ENTRY, 1)
open(C, 'w', encoding='utf-8', newline='\n').write(c)
print('decision/todo/changelog written:',
      'D21' in open(P, encoding='utf-8').read(),
      '已拍板' in open(Q, encoding='utf-8').read(),
      'UI 冻结' in open(C, encoding='utf-8').read())
