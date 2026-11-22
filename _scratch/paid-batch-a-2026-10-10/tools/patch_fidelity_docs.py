import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-34s append' % path)
    N[0] += 1


def sub(path, old, new, tag):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-34s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
    print('HIT   %-34s %s' % (path, tag))
    N[0] += 1
    return True


app('pipocket/docs/progress.md', '''

---

## phase-141（2026-10-10）— A13 按稿补绘：18 极光发光 + 04/15 徽标套内专色（v1.2.25 → **v1.2.28 / 217**）

- **用户指令**：拍板「按稿补绘」（P1 18 aurora glow + P2 04/15 徽标专色）。
- **04/15 徽标专色（FACT，v1.2.25 起）**：稿实测 04 = `#FFDC33` 亮黄 + 黑字、15 = `#5D6C30` 深橄榄 + 白字（对照 pipoc/swiss = 各自 accent）；
  `tokens.brandBg/brandFg` 由「pipog 特判 + accent」扩为四值 switch。真机：15 的 π logo `#606838`（对稿 **Δ≈9 ≤10 ✓**）、04 亮黄 ✓。
- **18 极光发光（FACT，v1.2.28 定稿）**：稿卡缘外约 **12px 青晕**（贴边 `#00373C`）、主键贴边 `#00F998`、**危险键无外晕**（实测红色只在键内）。
  根因三条：会话卡是自建 decoration 且**选中卡置空阴影**、aurora **无 `btnShadow`**、原值（`#00D9F5` α25% blur35 spread−5）真机量不到。
  落地：spec 按稿值 + `glowCards`（仅 aurora）+ 选中卡不再置空。真机增量：卡 `(+9,+20,+27)`、主键 `(+32,+110,+40)` ⇒ **存在且与稿同量级**。
- **判据口径修正（FACT）**：18 号主题画布是 **mesh 渐变**（贴卡 `#13222C`）而稿是平色 `#0C101D` ⇒ **背景本身 Δ≈38**，
  故**绝对色 Δ≤10 在该主题不可达**；只能用「发光增量向量」比较（本轮 Δ=28，同量级）。**残余**：是否把画布改平色以对齐稿，待拍板。
- **调参序列（如实登记）**：v1.2.25（晕量不到）→ v1.2.26（过强 +15/+36/+48）→ v1.2.27（过弱 +4/+5/+10）→ **v1.2.28 定稿**。
- 闸门：analyze 0 / 逻辑测试 **41/41**（+`theme_fidelity_test` 15 条）/ 单包构建 ×4 / 产物双读 + zip + 镜像一致 / 装机 1.2.25→1.2.28。
''')

app('pipocket/docs/acceptance.md', '''

## 47. A13 按稿补绘（18 极光发光 + 04/15 徽标专色）（phase-141，2026-10-10，v1.2.28 / 217）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 04 徽标专色 | 稿 `#FFDC33` + 黑字；真机目视/取样亮黄 | ✅ |
| 2 | 15 徽标专色 | 稿 `#5D6C30` + 白字；真机 π logo Δ≤10 | ✅ `#606838`（Δ≈9） |
| 3 | 其余 19 套不回归 | 非 aurora/04/15 主题 `brandBg==accent` | ✅ 契约 15 条 + A/B diff |
| 4 | 18 卡面发光存在 | 贴边增量 > 0 且与稿同量级 | ✅ `(+9,+20,+27)` vs 稿 `(−14,+36,+25)` |
| 5 | 18 主键发光存在 | 绿主导增量 | ✅ `(+32,+110,+40)` |
| 6 | 18 危险键不发光 | 稿实测无外晕 ⇒ 实现也不加 | ✅（未加） |
| 7 | 选中卡也发光 | aurora 下选中卡不置空阴影 | ✅ `glowCards` 契约 |
| 8 | **绝对色 Δ≤10** | 贴边像素对稿 | ⚠️ **不可达**（背景 mesh vs 平色，Δ≈38）⇒ 改用增量向量；是否改画布待拍板 |
| 9 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 装机 | ✅ 41/41；`9C6F03AD…14FB` |
''')
print('\n共 %d 处' % N[0])
