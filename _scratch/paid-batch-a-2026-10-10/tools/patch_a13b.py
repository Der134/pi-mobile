import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def sub(path, old, new, tag):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-16s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
    print('HIT   %-16s %s' % (path, tag))
    N[0] += 1
    return True


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-16s append' % path)
    N[0] += 1


# ① AGENTS §5.3 新增第 ⑤ 条（主题切换自动化规则）
sub('AGENTS.md',
    '  （历史误述「composer 不在 uiautomator 语义树里」已于 2026-10-10 更正，见 T16。）',
    '''  （历史误述「composer 不在 uiautomator 语义树里」已于 2026-10-10 更正，见 T16。）
  ⑤ **切换主题必须「先读分段可点性、再按序操作」**（2026-10-10 A13 抽样立规）：亮度分段「浅色/深色/跟随系统」在
  **当前主题不支持该变体时会 `clickable="false"`**（实测：当前 = 20 号暗-only 时「浅色」不可点）⇒ 只判「节点找到」就点会
  **静默无效**（本轮因此让 22 pipog 与 21 pipoc 各出一张错图：覆盖率 66%/8% 的伪值，修正后均 100%）。
  正确做法：① dump 分段节点读 `clickable`/`selected`；② **官方主题（21/22）必须先选亮度再点卡片**，或**先选卡片再选亮度**并复读；
  ③ 截图后**用已知画布像素自证**（21 亮 ≈ `(250,249,245)`、22 暗 ≈ `(33,33,33)`、20 暗 ≈ `(58,35,18)`），不符即重试。''',
    'AGENTS 5.3 ⑤')

# ② LESSONS L51
l51 = '''

## L51 主题切换自动化：分段控件会「不可点」，判据必须自证（2026-10-10，A13 抽样）

- **FACT**：
  ① 主题选择器的亮度分段在网络/动效之外还有**可点性差异**：当前主题为「20 号·暗-only」时，dump 出
     `浅色 {clickable:false, selected:false}`、`深色 {clickable:true}`、`跟随系统 {clickable:true}`
     ⇒ 我的脚本只判"节点找到"就点，于是**点了没反应却没报错**；
  ② 后果两条：**(a)** 22（pipog）只点卡片不选亮度 ⇒ 主题**不生效**（画布仍 `(250,250,250)`，期望 `#212121`），
     首轮抽样里它的「主色覆盖率 66%」是**伪值**，改用「先深色再点卡片」后变 **100%**；
     **(b)** 21（pipoc）在这轮引擎布局里紧随 20 之后 ⇒ 「浅色」按钮不可点、21 沿用深色 ⇒ 覆盖率 **8%**（缺 `#F8F8F8` 50%），
     重拍（浅色生效、rail=(240,238,231)）后变 **100%**；
  ③ 两次都是「**指标异常 → 回源看截图 → 定位为自动化流程缺陷**」，不是主题/设计的问题。
- **Rule**：
  ① 自动化改设置项时，**判据不能停在"我点了"**：要读**操作前后状态**（`checked`/`selected`/可点性）或用**已知像素自证**；
  ② 有「能力随上下文开关」的控件（本例：亮度分段只在支持变体的主题上可点）⇒ 先读属性再操作，必要时**换序**（先选主题再选亮度）；
  ③ 指标出现**离群值**（如某套 8% / 47%）时，先回源**看原图**，再怀疑"设计不一致" —— 顺序反了会把自动化缺陷记成产品缺陷。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l51)
print('HIT   LESSONS.md       L51')
N[0] += 1

# ③ 证据 §19
app('_scratch/paid-batch-a-2026-10-10/README.md', '''

---

## 19. 第十三批（同日）：A13 抽样**第二张平板布局**（`tablet_wide_engine`）+ 主题切换流程缺陷（设备侧；无版本变更）

### 19.1 覆盖度（FACT）

- 第二布局：`tablet_wide_engine`（宽屏引擎页）× **22 套** ⇒ 累计抽样 **44 项**；
- 平板可比子集 66 项（22 套 × 3 张平板稿）⇒ **覆盖 67%（44/66）**；三期总量 210 ⇒ **约 21%**；
- **第三张（`tablet_portrait`）未抽样**：竖屏下主题选择器/设置页的自动化坐标需重新标定（横竖导航形态不同），本轮未做，
  已在 TODO 如实登记（不是"做过"）。

### 19.2 引擎布局主色覆盖率（22 套，FACT）

**中位 100%**；100% 共 14 套（swiss / exaggerated / softui / oled / hero / feature / story / executive / dense / **pipoc** / pipog 等）；
<90% 共 8 套：**skeuomorphic 47%**（缺 `#482810` **39%**）、bento 74%（缺 `#0050D8` 14%）、glass 78%（缺 `#F8E0F0` 8%、`#F8E8F0` 5%）、
vaporwave 82%（缺 `#000080` 7%）、neubrutalism 83%（缺 `#F8D830` 12%）、flat 85%（缺 `#0088E8` 9%）、memphis 87%、dimensional 88%、aurora 90%。

### 19.3 跨布局稳定候选（FACT + INFERENCE）

两布局均 <90% 的主题 = **skeuomorphic（74%/47%）、bento（88%/74%）、neubrutalism（88%/83%）、flat（90%/85%）、
dimensional（89%/88%）、memphis（90%/87%）、vaporwave（87%/82%）**；glass 仅引擎布局偏低（100%/78%）。
缺失主色集中在**大面积强调色**（9%–39%）⇒ **INFERENCE**：稿里的大色块在真机上可能只用了小面积或根本没画；
**不是结论**，需按结构锚点逐元素复核（判据 Δ≤10）。`skeuomorphic` 缺 `#482810`（深棕）达 15%/39% ⇒ **首选核查对象**。

### 19.4 本轮抓到并修掉的**自动化流程缺陷**（不是产品缺陷，见 LESSONS L51 / AGENTS §5.3 ⑤）

- 分段「浅色/深色」在**当前主题不支持该变体时 `clickable="false"`**（实测 20 号暗-only 时「浅色」不可点）；
- 我原脚本只判"找到节点就点" ⇒ **静默无效**：22 pipog 首轮覆盖率 **66%（伪值）**、21 pipoc 引擎布局 **8%（伪值）**；
- 修正（读可点性 + 先选亮度再点卡片 + 用已知画布像素自证）后，两者均为 **100%**。
''')

# ④ TODO：A13 覆盖度与候选更新
sub('TODO.md',
    '- **本轮覆盖**：布局固定 `tablet_wide_4pane` × **主题全覆盖 22 套** = **22 项** ⇒ 平板可比 **33%**、三期总量 **≈10.5%**（如实）。',
    '- **本轮覆盖（两批）**：`tablet_wide_4pane` × 22 套 + `tablet_wide_engine` × 22 套 = **44 项** ⇒ 平板可比 **67%（44/66）**、三期总量 **≈21%**（如实）。\n'
    '- **第三张平板布局 `tablet_portrait` 未抽样**（竖屏选择器/设置页坐标需重新标定）⇒ 记为残余，不冒称已做。',
    'TODO A13 覆盖度')

app('TODO.md', '''

#### A13-第三期 · 第二布局结果 + 跨布局候选（2026-10-10）
- `tablet_wide_engine` × 22 套：**覆盖率中位 100%**；<90% 八套（见证据 §19）。
- **跨布局稳定候选（两布局 <90%）**：**skeuomorphic（74%/47%）**、bento（88%/74%）、neubrutalism（88%/83%）、
  flat（90%/85%）、dimensional（89%/88%）、memphis（90%/87%）、vaporwave（87%/82%）；glass 仅引擎布局偏低（100%/78%）。
  缺失主色集中在**大面积强调色**（9%–39%）⇒ INFERENCE：稿的大色块在真机可能只用小面积或未画，**须逐元素复核**（判据 Δ≤10）。
- **流程缺陷已修**（LESSONS L51 / AGENTS §5.3 ⑤）：亮度分段在当前主题不支持该变体时 `clickable=false`，只判"找到就点"会静默无效
  （22 pipog 66%→100%、21 pipoc 引擎 8%→100%）。
''')
print('\n共 %d 处' % N[0])
