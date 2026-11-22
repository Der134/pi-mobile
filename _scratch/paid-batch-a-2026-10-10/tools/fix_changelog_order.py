import io

P = r'F:\workspace\pi-mobile\CHANGELOG.md'
s = io.open(P, encoding='utf-8').read()

marker = '## 时间线（倒序）'
assert marker in s, 'no timeline marker'
i = s.index(marker) + len(marker)
head, body = s[:i], s[i:]

# 我这三条被 append 到了末尾（应为最新在上）⇒ 从 body 中切出来重排
heads = [
    '### 2026-10-10（六十期）— **补记：`httpIdleTimeoutMs` 真实超时样本（零计费）**（无代码改动）',
    '### 2026-10-10（六十一期）— **A9 余项（组头连续化 + 过滤空态/一键出口）** + **B16 诊断面扩到对话级失败**（**v1.2.21 → v1.2.22 / 211**）',
    '### 2026-10-10（六十二期）— **B5/B6/B14 设备级取证**（debug+release 签名试验包）→ 连带修掉 **ISSUE-096**（v1.2.23 / 212）与 **ISSUE-097**（v1.2.24 / 213）',
]
pos = [body.find(h) for h in heads]
assert all(p >= 0 for p in pos), ('missing', pos)
start = min(pos)
appended = body[start:].rstrip('\n')
rest = body[:start].rstrip('\n')

new = '''### 2026-10-10（六十五期）— **A13 抽样第二布局（`tablet_wide_engine` × 22 套）+ 主题切换流程规则**（零成本；**无代码改动 ⇒ 无版本变更**，交付仍 **v1.2.24 / 213**）

1. **覆盖度（FACT）**：两批合计 **44 项**（`tablet_wide_4pane` × 22 + `tablet_wide_engine` × 22）⇒ 平板可比子集 **67%（44/66）**、
   三期总量 210 的 **≈21%**；**第三张 `tablet_portrait` 未抽样**（竖屏下选择器/设置页坐标需重新标定）⇒ 如实登记，不冒称已做。
2. **引擎布局主色覆盖率（FACT）**：中位 **100%**；<90% 八套 —— **skeuomorphic 47%（缺 `#482810` 39%）**、bento 74%、glass 78%、
   vaporwave 82%、neubrutalism 83%、flat 85%、memphis 87%、dimensional 88%。
3. **跨布局稳定候选（INFERENCE，非结论）**：两布局均 <90% 者 = skeuomorphic / bento / neubrutalism / flat / dimensional /
   memphis / vaporwave；缺失主色集中在**大面积强调色（9%–39%）**⇒ 疑「稿有大色块、实现只用小面积」⇒ 须按结构锚点逐元素复核（Δ≤10）。
4. **流程缺陷（是我的自动化，不是产品）**：亮度分段在当前主题不支持该变体时 **`clickable="false"`**（实测当前=20 号暗-only 时「浅色」不可点），
   原脚本只判「节点找到就点」⇒ 静默无效：22 pipog 首轮 **66%（伪值）**、21 pipoc 引擎布局 **8%（伪值）**，修正后均 **100%**。
   ⇒ 升格为规则 **[AGENTS.md](AGENTS.md) §5.3 ⑤**（读 `clickable`/`selected` + 先选亮度再点卡片 + 已知画布像素自证）与 [LESSONS.md](LESSONS.md) L51。
5. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §19（`pa24.txt`/`pa25.txt`/`pa26.txt`）。

### 2026-10-10（六十四期）— **A13 第三期分层抽样第一批（`tablet_wide_4pane` × 22 套）+ B19 双变体实测**（零成本；**无代码改动 ⇒ 无版本变更**）

1. **口径与覆盖（FACT）**：每套 10 张稿（7 手机 + 3 平板）⇒ 手机端未接不可比；平板可比 **66 项**；本轮 **22 项**（平板可比 33%、总量 ≈10.5%）。
2. **指标改用布局无关的「主色覆盖率」**：稿前 8 主色（各 ≥1%）能在真机直方图找到 Δ≤10 匹配的占比加权 ⇒ 中位 **96%**；
   100%：glass / brutalism / pipog；<90% 六套（skeuomorphic 74% 最差）。
   **作废说明**：首轮用固定采样点逐点比对不成立（真机与稿的列宽比例 26.5% vs 22.3%、场景内容也不同 ⇒ 如 pipog Δmed=376 是伪值）。
3. **B19 双变体实测（FACT，为 P3 选项 A 提供判据①）**：**22 亮**（pipog+浅色）画布 `(250,250,250)`/非白 0.280；
   **21 暗**（pipoc+深色）`(33,31,28)`/非白 0.999 ⇒ 两个「无稿变体」**都不白屏**；判据②③（对比度/白底白字）需专门采样（未做）。
4. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §18。

### 2026-10-10（六十三期）— **A7 语义审计 + B19/C6/A8 取证 + 待拍板口径清单（P1–P6）+ 更正一条项目规则**（零成本；**无代码改动 ⇒ 无版本变更**）

1. **规则更正（FACT）**：composer 节点 = `android.widget.EditText` + **`hint="输入消息，或继续输入命令名…"`**、`clickable`/`focusable` 为 true、
   `text`/`content-desc` 为空 ⇒ 它**在** uiautomator 语义树里；历史误述「不在语义树里」（只匹配 text/content-desc 所致）已更正
   —— [AGENTS.md](AGENTS.md) §5.3 ④ 改写、[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T16 加「已更正」。
2. **A7 审计（FACT）**：4 页共 **73 个可点节点 / 7 个无标签（9.6%）** —— 会话搜索框 1；聊天页 3（composer、`+` 附件键、标题区）；设置页 3（`Switch`）。
3. **C6 量化（FACT）**：npm.tgz 解压 13,208,036 B（`docs` 1,992,304 + `man` 747,418 = 20.8%）；删后重打 **3,389,735 → 2,823,929 B（−565,806 B / −16.69%）**。
4. **B19（FACT）**：`pipoc`/`pipog` 均 `brightnessVariants: true`；稿侧画布 pipog=**(33,33,33)**（暗稿）、pipoc=(250,249,245)（亮稿）；
   22 套 × 约 10 张、官方两套只覆盖**各自默认亮度** ⇒ 「22 亮 / 21 暗」无稿。
5. **A8（FACT，判定不可行）**：`lib/dir_picker.dart:3-11` 明示**有意不用 SAF**（工作区须为真实路径、引擎是子进程做裸 FS I/O，SAF 的内容 URI + 一次性授权**对 `open()` 无效**）
   ⇒ 「SAF 单目录授权」在**现行架构下不可行**（除非改成"拷贝进私有目录"的语义）。
6. **待拍板清单 P1–P6** 已写入 [TODO.md](TODO.md)：18 aurora glow、04/15 徽标专色、B19 亮度变体、C6 npm 瘦身、A7 TalkBack、A8 SAF（后者只需拍板"标注为不可行"），每项带证据与验收判据。
7. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §17。

'''

io.open(P, 'w', encoding='utf-8', newline='\n').write(
    head + '\n\n' + new + appended.rstrip('\n') + '\n\n' + rest.rstrip('\n') + '\n')
print('CHANGELOG 重排 + 三条新条目完成')
print('六十五/六十四/六十三 在时间线顶部；六十/六十一/六十二 紧随其后')
