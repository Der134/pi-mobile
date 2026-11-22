import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-14s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-14s %s' % (path, tag))
    N[0] += 1
    return True


ok = True

# ── CHANGELOG：代码基线 ────────────────────────────────────────────
ok &= sub('CHANGELOG.md',
          '- **代码 HEAD = `2d1dc6a`**（2026-10-10：**ISSUE-092 修复——切换会话即同步工作区** + 引擎栏「工作区」卡随之刷新，**v1.2.15 / 204**）；\n'
          '  上一里程碑 = `52368e5`',
          '- **代码 HEAD = `93f3db9`**（2026-10-10：**ISSUE-093 修复——文本模型附图提示 + 一键切视觉模型**（用户拍板方案 A）+ 批次 B 真实失败态/中止取证，**v1.2.16 / 205**）；\n'
          '  上一里程碑 = `2d1dc6a`（**ISSUE-092 修复——切换会话即同步工作区**，**v1.2.15 / 204**）、`52368e5`',
          'CHANGELOG 代码 HEAD')

ok &= sub('CHANGELOG.md',
          '  **当前交付产物 = v1.2.15 / 204**（**单包** `pipocket-v1.2.15-arm64-release.apk` · 72,289,214 B · sha256 `383DBD30…0F84`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.15.md](pipocket/releases/VERSIONS-v1.2.15.md)），\n'
          '  **构建于 `2d1dc6a` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          '  **当前交付产物 = v1.2.16 / 205**（**单包** `pipocket-v1.2.16-arm64-release.apk` · 72,294,158 B · sha256 `E177810C…B613`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.16.md](pipocket/releases/VERSIONS-v1.2.16.md)），\n'
          '  **构建于 `93f3db9` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          'CHANGELOG 当前交付')

ok &= sub('CHANGELOG.md',
          '- **口径区分**：phase/交付基线 = **phase-132 / v1.2.15 / 204**；**代码基线 = HEAD `2d1dc6a`**\n'
          '  （历史口径：phase-131 / v1.2.14 / 203 / `52368e5`；',
          '- **口径区分**：phase/交付基线 = **phase-134 / v1.2.16 / 205**；**代码基线 = HEAD `93f3db9`**\n'
          '  （历史口径：phase-132 / v1.2.15 / 204 / `2d1dc6a`；phase-131 / v1.2.14 / 203 / `52368e5`；',
          'CHANGELOG 口径区分')

ok &= sub('CHANGELOG.md', '## 版本总表（当前交付 = **v1.2.15 / 204**）',
          '## 版本总表（当前交付 = **v1.2.16 / 205**）', 'CHANGELOG 版本总表头')

ok &= sub('CHANGELOG.md', '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n',
          '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n'
          '| **v1.2.16 / 205** | phase-134 | 2026-10-10 | **ISSUE-093 修复：文本模型附图提示 + 一键切视觉模型**（用户拍板方案 A）+ **批次 B 真实失败态/中止取证**：'
          '① 代码 —— `attach.dart` 新增纯函数 `modelSupportsImages`（读 pi 目录 `input` 含 `image`；**缺字段保守判不支持**）/`findModel`/`visionModels`（同 provider 优先），'
          '`composePrompt(..., imagesSupported:)` 文案如实（不再无条件写「已作为视觉输入」）；`chat_page._pickAndAttach` 对**图片**附件在体积/类型闸口后弹三选一'
          '（**切换到支持图像的模型** / 仍然添加 / 取消），切换走 `set_model` + 回读 `get_state`；'
          '② 测试 —— `attach_test` +21 断言 + 新增 `vision_fallback_test`（20 条接线契约）⇒ 逻辑测试 **35/35**；'
          '③ **真机（FACT）** —— v4-pro + 附图 ⇒ 弹窗 ✓；取消 ⇒ 不添加 ✓；一键切换 ⇒ 模型键变 `deepseek-flash` 且附件保留 ✓；发送 ⇒ 回复图内唯一串 `PA3VISIONOK` ✓；'
          '④ **批次 B（真实付费 ≈$0.003）** —— `moonshotai-cn/kimi-k3` 真实 **402 余额不足** ⇒ 错误卡 `⚠ 402 · 余额不足` + 「前往供应商设置 →」✓（未计费）；'
          '**真中止**（长输出流式中点停止）⇒ 标题 `⚠ 已中止` ✓ 但**正文仍落兜底 `请求失败。`**（明细 `原始错误：Request was aborted`）⇒ **B4 判据未达成**（新证据，待拍板）；'
          '引擎被停 ⇒ 聊天页 `引擎未运行 · 点击前往引擎页启动` ✓；`httpIdleTimeoutMs` 超时样本**未跑**；'
          '⑤ 闸门：analyze 0 / 测试 35/35 / 单包构建 `√ Built 68.9MB` / 产物双读 + zip + 镜像一致 / 装机 1.2.16。'
          '**残余**：中止正文兜底、超时样本、中断标记、目录取不到时的提示策略。交付记录 `pipocket/releases/VERSIONS-v1.2.16.md` |\n',
          'CHANGELOG 版本总表新行')

ok &= sub('CHANGELOG.md',
          '产物体积（**当前版 = v1.2.15，单包**）：`pipocket-v1.2.15-arm64-release.apk` **72,289,214 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.15.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.14 为 72,292,558 B；',
          '产物体积（**当前版 = v1.2.16，单包**）：`pipocket-v1.2.16-arm64-release.apk` **72,294,158 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.16.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.15 为 72,289,214 B；v1.2.14 为 72,292,558 B；',
          'CHANGELOG 产物体积')

# ── CHANGELOG：五十四期 ────────────────────────────────────────────
entry = '''### 2026-10-10（五十四期）— **ISSUE-093 修复（文本模型附图提示 + 一键切视觉模型）** + **批次 B 真实失败态/中止取证**（**v1.2.16 / 205**）

**用户指令**（接「引擎进程可用付费API测试」）：① ISSUE-093 选 **方案 A**；② 继续跑 **批次 B**（真实失败态与中止映射，≤$0.02）。

1. **ISSUE-093 修复（代码，FACT）**：`attach.dart` 新增纯函数 `modelSupportsImages`（读 pi 模型目录 `input` 含 `image`；
   **缺字段/格式不符 ⇒ 保守判不支持**）、`findModel`、`visionModels`（同 provider 优先）；
   `composePrompt(..., imagesSupported:)` 在不支持时改写文案（不再无条件声称「已作为视觉输入」）；
   `chat_page._pickAndAttach` 对**图片**附件在**体积/类型闸口之后**弹 `piSheet` 三选一：
   **「切换到 <provider/id>（支持图像）」/「仍然添加（模型可能读不到）」/「取消」**，切换走 `set_model` 并回读 `get_state`。
2. **测试（FACT）**：`attach_test` +21 断言（能力判定/查找/候选/文案）；新增 `vision_fallback_test`（20 条接线契约：
   闸口在校验之后、只对图片问、三选项、`set_model`、文案与事实一致、目录未知不打扰）⇒ 逻辑测试 **35/35**。
3. **真机验证（FACT，v1.2.16）**：v4-pro + 附图 ⇒ **弹窗**（标题「当前模型不支持图像输入」+ 正文「模型看不到图」+ 三选项）；
   取消 ⇒ **不添加**；点「切换到 deepseek/deepseek-flash（支持图像）」⇒ **模型键已变且附件保留**；
   随即发送 ⇒ 回复**只存在于图内**的串 **`PA3VISIONOK`**（1 次真实视觉调用 ≈$0.001）。
4. **批次 B（真实付费 ≈$0.003，FACT）**：
   - **402 余额不足**（`moonshotai-cn · kimi-k3` 真实 provider）：错误卡 **`⚠ 402 · 余额不足`** +
     「对应供应商账户余额不足，请充值或更换供应商。」+ 「前往供应商设置 →」；会话 `$0.00`（未计费）
     ⇒ **真实失败被正确归因且可执行**（B2/B3 家族正样本）。
   - **真中止**（长输出流式中点「停止」即 composer 右端圆钮，`ui/chat.dart:981`）：错误卡标题 **`⚠ 已中止`** ✓，
     但**正文是兜底 `请求失败。`**（明细 `原始错误：Request was aborted`）
     ⇒ **B4 判据「正文不落兜底」真机未达成**（abort 已识别，正文缺可执行说明）——登记待拍板（建议「已按你的要求中止；本次回复不完整」一行 + 测试）。
   - **引擎被停**（顺带样本）：聊天页出现 **`引擎未运行 · 点击前往引擎页启动`**；已流出的正文保留显示（**无「已中断」标记**）。
   - **未做**：`httpIdleTimeoutMs` 真实超时样本（批次 B 第三项）。
5. **方法学（本轮新增，已回写 [LESSONS.md](LESSONS.md) L46）**：① 流式期间 `uiautomator dump` 可能**失败/超时**
   ⇒ 停止键要用**标定坐标**点（`composer` 右端圆钮 ≈ `(2300,1940)`@3200×2136），并对 dump 失败做容错；
   ② 「标题对了 ≠ 归因对」——`已中止` 标题下的**正文兜底**只有看截图才发现（dump 文本里两者都在，容易只看关键词就判 PASS）。
6. **闸门**：`dart analyze` 0 / 逻辑测试 **35/35** / 单包前台构建 `√ Built …(68.9MB)` EXIT=0 /
   产物**三处一致**（`releases/` = 构建镜像 = 装机后设备）+ 双读 + zip / 装机 **1.2.16**。
7. **设备还原（FACT）**：5 个探针会话删除（残留 0）、`/sdcard/pa3pic.png` 删除、自动旋转恢复、引擎保持运行。
8. **残余（未计 PASS）**：中止正文兜底（B4）；`httpIdleTimeoutMs` 超时样本；中止后正文「已中断」标记；
   目录取不到（离线/无凭证）时**不提示**的策略。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（五十三期）', entry + '### 2026-10-10（五十三期）', 'CHANGELOG 五十四期')

# ── TODO：B20/B21/B4 + 当前交付 ─────────────────────────────────────
ok &= sub('TODO.md', '- **B20（新，2026-10-10，**待拍板**）文本模型附图静默降级（ISSUE-093）**：做什么=附图时按模型 `input` 能力提示/一键切视觉模型（候选 A/B/C/D）；',
          '- **B20**（2026-10-10）文本模型附图静默降级（ISSUE-093）：✅ **已修 + 真机验证（v1.2.16 / 205，方案 A）** ——\n'
          '  纯函数 `modelSupportsImages`（缺 `input` 保守判不支持）/`findModel`/`visionModels` + `_guardImageCapability` 三选一（切换/仍然添加/取消）\n'
          '  + `composePrompt(imagesSupported:)` 文案如实；真机：弹窗 ✓、取消不添加 ✓、一键切换后附件保留 ✓、发送后回复图内唯一串 `PA3VISIOONOK`→`PA3VISIONOK` ✓。\n'
          '  **残余**：目录取不到（离线/无凭证）时不提示（未构造）。原描述：做什么=附图时按模型 `input` 能力提示/一键切视觉模型（候选 A/B/C/D）；',
          'TODO B20')

ok &= sub('TODO.md', '- **B21（新，2026-10-10）真实 provider 的**失败态与中止映射**未在 v1.2.15 复测**：做什么=真实 429/超时/中止 → hero 卡归因与 `aborted` 映射（B2/B3/B4/C5 同族）；\n'
          '  验收=各有真机样本；阻塞=未做（批次 A 未含；用户只批了 A）。',
          '- **B21**（2026-10-10）真实 provider 的失败态与中止映射：🟡 **批次 B 已跑一半（v1.2.16）** ——\n'
          '  ① **✅ 402 余额不足**（`moonshotai-cn · kimi-k3`）⇒ 错误卡 `⚠ 402 · 余额不足` + 「前往供应商设置 →」（未计费）；\n'
          '  ② **✅ 引擎被停** ⇒ 聊天页 `引擎未运行 · 点击前往引擎页启动`；\n'
          '  ③ **⚠️ 真中止** ⇒ 标题 `⚠ 已中止` 但**正文落兜底 `请求失败。`** ⇒ 见 **B4**（待拍板）；\n'
          '  ④ **未做**：`httpIdleTimeoutMs` 真实超时样本；\n'
          '  证据 `_scratch/paid-batch-a-2026-10-10/README.md` §8。',
          'TODO B21')

ok &= sub('TODO.md', '- **B4 abort/取消类映射**：做什么=把 `Request was aborted`/`terminated` 映射为「已中止」；验收=hero 不再落兜底 `请求失败。`；阻塞=未拍板。（ISSUE-071:106-112）',
          '- **B4 abort/取消类映射**：**真机样本已到手（2026-10-10，v1.2.16 批次 B）** —— 长输出流式中点停止 ⇒ 错误卡标题 `⚠ 已中止` ✓，\n'
          '  但**正文仍是兜底 `请求失败。`**（明细 `原始错误：Request was aborted`）⇒ **判据「hero 不再落兜底」未达成**；\n'
          '  建议改法 = 正文写「已按你的要求中止；本次回复不完整」之类（一行文案 + 契约测试）；阻塞=**待拍板**。（ISSUE-071:106-112；`shots/pb5_02_after.png`）',
          'TODO B4')

ok &= sub('TODO.md', '> 当前交付 = **v1.2.15 / 204**（phase-132），逻辑测试基线 = **34/34 文件**，构建 = **单包**（不再带 `--flavor`）。',
          '> 当前交付 = **v1.2.16 / 205**（phase-134），逻辑测试基线 = **35/35 文件**，构建 = **单包**（不再带 `--flavor`）。',
          'TODO §B 基线')
ok &= sub('TODO.md', '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **34/34**（当前基线）；',
          '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **35/35**（当前基线）；', 'TODO 判据 3')
ok &= sub('TODO.md', '4. 每版必跑：`dart analyze` + 逻辑测试（当前 34/34）',
          '4. 每版必跑：`dart analyze` + 逻辑测试（当前 35/35）', 'TODO 每版必跑')

# ── MEMORY / PROJECT / RESEARCH ────────────────────────────────────
ok &= sub('MEMORY.md',
          '- 当前交付 **v1.2.15 / 204**（phase-132，2026-10-10，**ISSUE-092 修复：切换会话即同步工作区** + 引擎栏「工作区」卡刷新；上一版 v1.2.14 / 203 = 平板端全量交付闭环（三处「实底强调块」按稿整改 + A19 残余收口）；',
          '- 当前交付 **v1.2.16 / 205**（phase-134，2026-10-10，**ISSUE-093 修复：文本模型附图提示 + 一键切视觉模型** + 批次 B 真实失败态/中止取证；'
          '上一版 v1.2.15 / 204 = ISSUE-092 修复（切换会话即同步工作区）；v1.2.14 / 203 = 平板端全量交付闭环；',
          'MEMORY 当前交付')
ok &= sub('MEMORY.md', '→ 现「**v1.2.15 / 204**」（代码 HEAD `2d1dc6a`', '→ 现「**v1.2.16 / 205**」（代码 HEAD `93f3db9`', 'MEMORY 已更正链')
ok &= sub('MEMORY.md', '**当前三处一致 = v1.2.15 / 204，无漂移（2026-10-10 v1.2.15 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          '**当前三处一致 = v1.2.16 / 205，无漂移（2026-10-10 v1.2.16 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          'MEMORY 三处一致')
ok &= sub('MEMORY.md', '- **切换会话必须同步工作区**（2026-10-10 D25，v1.2.15；用户拍板）：',
          '- **附图前先看模型能力**（2026-10-10 ISSUE-093，v1.2.16）：pi 模型目录的 `input` 决定能否读图（`modelSupportsImages`，缺字段 ⇒ 保守判不支持）；\n'
          '  不支持时**必须提示 + 给一键切换**，气泡文案不得谎称「已作为视觉输入」（`chat_page._guardImageCapability`）。\n'
          '- **切换会话必须同步工作区**（2026-10-10 D25，v1.2.15；用户拍板）：',
          'MEMORY 架构约定 ISSUE-093')

ok &= sub('PROJECT.md',
          '- 当前交付 **v1.2.15 / 204**（phase-132，2026-10-10；**ISSUE-092 修复——切换会话即同步工作区** + 引擎栏「工作区」卡刷新；',
          '- 当前交付 **v1.2.16 / 205**（phase-134，2026-10-10；**ISSUE-093 修复——文本模型附图提示 + 一键切视觉模型** + 批次 B 真实失败态/中止取证；\n'
          '  上一版 v1.2.15 / 204 = ISSUE-092 修复（切换会话即同步工作区）；',
          'PROJECT 当前交付')
ok &= sub('PROJECT.md', '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.15.md](pipocket/releases/VERSIONS-v1.2.15.md)）',
          '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.16.md](pipocket/releases/VERSIONS-v1.2.16.md)）', 'PROJECT VERSIONS 链接')
ok &= sub('PROJECT.md', '- 代码基线 = HEAD `2d1dc6a`（2026-10-10：**ISSUE-092 切换会话同步工作区** + 升版 v1.2.15/204）；此前 `52368e5`',
          '- 代码基线 = HEAD `93f3db9`（2026-10-10：**ISSUE-093 文本模型附图提示 + 一键切视觉模型** + 升版 v1.2.16/205）；此前 `2d1dc6a`（ISSUE-092 切换会话同步工作区 + v1.2.15/204）、`52368e5`',
          'PROJECT 代码基线')
ok &= sub('PROJECT.md', '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **34/34**）',
          '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **35/35**）', 'PROJECT 测试基线')
ok &= sub('PROJECT.md', '- 交付装机（2026-10-10 **v1.2.15/204** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.15/204** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          '- 交付装机（2026-10-10 **v1.2.16/205** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.16/205** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          'PROJECT 装机')
ok &= sub('RESEARCH.md', '> 当前交付 **v1.2.15 / 204**', '> 当前交付 **v1.2.16 / 205**', 'RESEARCH 当前交付')

# ── LESSONS L46 ────────────────────────────────────────────────────
l46 = '''

## L46 流式期间 dump 会失败；「标题对了」不等于「归因对」（2026-10-10，v1.2.16 批次 B）

- **FACT**：
  ① **流式输出期间 `uiautomator dump` 可能失败**（本轮 `FileNotFoundError`：dump 没来得及落盘）⇒
     想点「停止生成」这类**只在流式窗口内存在**的控件，必须准备**标定坐标兜底**（实测 = composer 右端圆钮 `(2300,1940)`@3200×2136），
     并对 dump 失败做容错（`try/except` + 重试），否则脚本会在关键那一刻崩掉；
  ② **「标题对了 ≠ 归因对」**：中止后错误卡是 `⚠ 已中止`（标题 ✅）+ **正文 `请求失败。`**（兜底 ✗）+ 明细 `原始错误：Request was aborted`。
     只按关键词（「已中止」）判 PASS 就会漏掉**正文兜底**这个真实缺陷 ⇒ **判据必须包含正文与动作**，不是只看标题关键词。
- **Rule**：
  ① 只在流式窗口存在的控件：**标定坐标 + dump 容错**双保险；dump 失败不要当成「功能不存在」；
  ② 错误卡的验收判据固定为三件套：**标题 / 正文 / 动作**（能否执行下一步），缺一不可；正文是模板句（「请求失败。」）即视为**未归因**；
  ③ 真实失败样本优先用**现成的失败凭证**（本轮 402 余额不足 ⇒ 零计费且真实），比造异常便宜。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l46)
print('HIT   LESSONS.md     L46')
N[0] += 1

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')
