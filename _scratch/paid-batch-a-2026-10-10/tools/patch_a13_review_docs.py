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


app('_scratch/paid-batch-a-2026-10-10/README.md', '''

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
''')

app('CHANGELOG.md', '''### 2026-10-10（六十九期）— **A13 继续：候选复核（v1.2.30 新基线 + 结构级/元素级两层）**（零成本；**无代码改动 ⇒ 无版本变更**）

1. **新基线（FACT）**：v1.2.30 重拍 10 套 × 2 布局。主色覆盖率：dense 96/100%、vaporwave 95/82%（较旧基线 **改善**）、
   aurora 94/90%、organic 93/92%、memphis 90/87%、flat 90/85%、dimensional 89/88%、neubrutalism 88/83%、bento 88/74%、
   **skeuomorphic 74/47%（最差）**。**两布局均 <90% 的稳定候选** = bento / flat / dimensional / neubrutalism / skeuomorphic。
2. **结构级复核（在真机图内搜同族色块，Δ≤40）**：**skeuomorphic（Δ11）与 aurora（Δ34）有同族块**（⇒ 背景纹理/渐变色调差，**不是元素缺失**）；
   **bento / flat / dimensional 无同族块**（缺大块强蓝/宝蓝）；neubrutalism / memphis / vaporwave 同族块占比 ~0–0.6%（真机几乎无该大色块）。
3. **元素级复核尝试失败并记录教训（LESSONS L52）**：用「顶部最显著饱和块」当「遥测条首格」比对，
   neubrutalism 出现**稿选黄、真机选品红**（Δ178）——两图三格面积/饱和度排序不同 ⇒ 比的是**不同元素**。
   ⇒ 元素级 Δ **必须先在同一元素上建立锚点**（结构/网格定位）。**同族块足够大时可用**：bento 遥测首格 稿 `#0050D8` ↔ 真机 `#2850C8`（**Δ43**，同族偏暗）⇒ 可辨非缺失。
4. **下一步**：为 5 套稳定候选建**元素锚点表**（遥测三格/hero/日志区/徽标 的 bbox）再逐元素 Δ≤10；skeuomorphic/aurora 归「背景色调差」。
5. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §24（`pxg`–`pxk`）。

''')

l52 = '''

## L52 元素级 Δ 必须**先在同一元素上建立锚点**，不能用「最显著色块」代替（2026-10-10，A13 复核）

- **FACT**：A13 候选复核里，我用「图像顶部 25% 内最显著的饱和色块」当作「遥测条首格」来比稿与真机 ——
  **neubrutalism 得到稿选 `#F8D830`（黄）、真机选 `#E870C0`（品红），Δ178**：两图同一条遥测条的三个格子
  **面积/饱和度排序不同**，启发式选中的根本不是同一个格子。skeuomorphic 也出现「稿占比 40% vs 真机 7.9%」这类
  一看就不对齐的数字。
- **Rule**：
  ① 元素级比对必须**先定位同一元素**（结构锚点：网格/列边界/已知 bbox 表），再量颜色；**不要用「最显著/最饱和色块」当代理**——
     它在两图里可能落在不同元素上，产出看起来"显著不一致"的伪值；
  ② 判断「缺失还是色调差」的稳健做法：**在真机图内搜同族色块（Δ≤40）并比占比**——
     有同族且占比同量级 ⇒ 色调差（如本轮 skeuomorphic Δ11、aurora Δ34）；完全搜不到 ⇒ 才是**元素缺失**（bento/flat/dimensional）；
  ③ 报告里必须区分「**缺失**」「**色调差**」「**无法判定**」三种结论，不能都写成"不一致"。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l52)
print('HIT   LESSONS.md       L52')
N[0] += 1

sub('TODO.md', '#### A13-第三期 · 第二布局结果 + 跨布局候选（2026-10-10）',
    '#### A13-第三期 · 候选复核（2026-10-10，v1.2.30 新基线 + 结构级/元素级）\n'
    '- 新基线（10 套 × 2 布局）：**两布局均 <90% 的稳定候选 = bento / flat / dimensional / neubrutalism / skeuomorphic**'
    '（skeuomorphic 74%/47% 最差）；vaporwave 95%/82% 较旧基线改善。\n'
    '- 结构级：**skeuomorphic（Δ11）/ aurora（Δ34）有同族块 ⇒ 背景色调差**；**bento / flat / dimensional 无同族块 ⇒ 缺大块强调色**；'
    'neubrutalism / memphis / vaporwave 同族块占比 0–0.6%。\n'
    '- **元素级复核方法教训（LESSONS L52）**：「顶部最显著饱和块」当元素锚点 **不成立**（稿选黄、真机选品红 ⇒ 比的是不同元素）。\n'
    '- **下一步**：为 5 套稳定候选建**元素锚点表**（遥测三格 / hero / 日志区 / 徽标 的 bbox）再逐元素 Δ≤10；背景色调差不建议逐像素追。\n'
    '- （原第二布局小节保留）\n'
    '#### A13-第三期 · 第二布局结果 + 跨布局候选（2026-10-10）', 'TODO A13 复核更新')
print('\n共 %d 处' % N[0])
