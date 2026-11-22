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
ok &= sub('CHANGELOG.md',
          '- **代码 HEAD = `93f3db9`**（2026-10-10：**ISSUE-093 修复——文本模型附图提示 + 一键切视觉模型**（用户拍板方案 A）+ 批次 B 真实失败态/中止取证，**v1.2.16 / 205**）；\n'
          '  上一里程碑 = `2d1dc6a`',
          '- **代码 HEAD = `7618609`**（2026-10-10：**B4 修复——中止类错误不再落兜底** + **批次 C 端到端（codemode / tool_search）**，**v1.2.17 / 206**）；\n'
          '  上一里程碑 = `93f3db9`（**ISSUE-093 修复——文本模型附图提示 + 一键切视觉模型**，**v1.2.16 / 205**）、`2d1dc6a`',
          'CHANGELOG 代码 HEAD')

ok &= sub('CHANGELOG.md',
          '  **当前交付产物 = v1.2.16 / 205**（**单包** `pipocket-v1.2.16-arm64-release.apk` · 72,294,158 B · sha256 `E177810C…B613`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.16.md](pipocket/releases/VERSIONS-v1.2.16.md)），\n'
          '  **构建于 `93f3db9` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          '  **当前交付产物 = v1.2.17 / 206**（**单包** `pipocket-v1.2.17-arm64-release.apk` · 72,294,074 B · sha256 `919C07A0…2C7B`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.17.md](pipocket/releases/VERSIONS-v1.2.17.md)），\n'
          '  **构建于 `7618609` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          'CHANGELOG 当前交付')

ok &= sub('CHANGELOG.md',
          '- **口径区分**：phase/交付基线 = **phase-134 / v1.2.16 / 205**；**代码基线 = HEAD `93f3db9`**\n'
          '  （历史口径：phase-132 / v1.2.15 / 204 / `2d1dc6a`；',
          '- **口径区分**：phase/交付基线 = **phase-135 / v1.2.17 / 206**；**代码基线 = HEAD `7618609`**\n'
          '  （历史口径：phase-134 / v1.2.16 / 205 / `93f3db9`；phase-132 / v1.2.15 / 204 / `2d1dc6a`；',
          'CHANGELOG 口径区分')

ok &= sub('CHANGELOG.md', '## 版本总表（当前交付 = **v1.2.16 / 205**）',
          '## 版本总表（当前交付 = **v1.2.17 / 206**）', 'CHANGELOG 版本总表头')

ok &= sub('CHANGELOG.md', '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n',
          '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n'
          '| **v1.2.17 / 206** | phase-135 | 2026-10-10 | **B4 修复：中止类错误不再落兜底**（用户拍板「现在就修」）+ **批次 C 端到端（codemode / tool_search）**：'
          '① 代码 —— `chat_reducer.friendlyError()` 加 abort/取消类分支（`aborted`/`cancelled`/`canceled`/`terminated`/`已中止`/`已取消`），'
          '正文改「已按你的要求中止，本次回复不完整 → 可直接重发，或继续提问从当前上下文接着走。」；`friendly_error_test` **+16 断言**；'
          '② **真机（FACT）** —— 中止后错误卡 = `⚠ 已中止` + 上述可执行正文 + `原始错误：Request was aborted`，**不再出现 `请求失败。`**；'
          '③ **批次 C（FACT，<$0.01）** —— 内置工具按行主序开 `codemode`/`tool_search` + 重启引擎：'
          '**codemode** 工具卡入参 `{ "code": "return await tools.bash({ command: \\"echo CODEOK\\" … })" }` → 输出 **`CODEOK`**（**模型发起 → 脚本内真调 bash**，F1/U9 缺的端到端证据）；'
          '**tool_search** 真实回执「No matching tools found. The bash tool is already loaded…」；开关已还原 + 引擎重启；'
          '④ 闸门：analyze 0 / 测试 35/35 / 单包构建 `√ Built 68.9MB` / 产物双读 + zip + 镜像一致 / 装机 1.2.17。'
          '**残余**：`httpIdleTimeoutMs` 超时样本（两次定位失败，第二次误触桌面图标已恢复）、steer/followUp 抽样、中止正文「已中断」标记。交付记录 `pipocket/releases/VERSIONS-v1.2.17.md` |\n',
          'CHANGELOG 版本总表新行')

ok &= sub('CHANGELOG.md',
          '产物体积（**当前版 = v1.2.16，单包**）：`pipocket-v1.2.16-arm64-release.apk` **72,294,158 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.16.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.15 为 72,289,214 B；',
          '产物体积（**当前版 = v1.2.17，单包**）：`pipocket-v1.2.17-arm64-release.apk` **72,294,074 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.17.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.16 为 72,294,158 B；v1.2.15 为 72,289,214 B；',
          'CHANGELOG 产物体积')

entry = '''### 2026-10-10（五十五期）— **B4 修复（中止不落兜底）** + **批次 C 端到端（codemode / tool_search）**（**v1.2.17 / 206**）

**用户指令**：B4「现在就修」；其余「都做」（批次 C / 超时样本 / 批次 D / 非付费项）。

1. **B4（FACT，用户拍板）**：`chat_reducer.friendlyError()` 的**分支表没有 abort/取消类** ⇒ 中止落到兜底 `请求失败。`
   （v1.2.16 真机样本：标题 `⚠ 已中止` ✓、正文兜底 ✗）。修复 = 在网络分支之后、兜底之前加 abort/取消分支，
   正文改「**已按你的要求中止，本次回复不完整 → 可直接重发，或继续提问从当前上下文接着走。**」；
   `friendly_error_test` **+16 断言**（7 个关键词 + 原始错误保留 + 5 条顺序回归 + 兜底回归）⇒ 逻辑测试 **35/35**。
   **真机（FACT）**：同样流程再中止 ⇒ `⚠ 已中止` + 上述正文 + `原始错误：Request was aborted`，**无 `请求失败。`**。
2. **批次 C（FACT，花费 <$0.01）**：设置 → 内置工具按**行主序**开 `codemode`（第 5 行左）与 `tool_search`（第 5 行右）
   （开关快照 `[T,T,T,T,T,F,F,F,F,F]` → `[T,T,T,T,T,F,F,F,T,T]`，grep/find/ls 仍关）→ **重启引擎**：
   - **codemode 端到端**：工具卡 `codemode` + `执行成功 · 0.0s ✓` + **入参条**
     `{ "code": "return await tools.bash({ command: \\"echo CODEOK\\", timeout: null });" }` + 输出 **`CODEOK`**；
     统计条 `1 轮 · 2 步 · 5.2k tok` ⇒ **模型发起 → codemode 脚本内真调 bash 工具**（F1「codemode 端到端脚本执行」与 U9「只验了工具入列」的缺口补齐）。
   - **tool_search 端到端**：工具卡 + `执行成功 · 0.0s ✓` + 真实回执
     「No matching tools found. The bash tool is already loaded (available directly as bash), so tool_search has nothing new to return…」。
   - **还原**：两开关回 `F` + 引擎重启 ✓。
3. **方法学（本轮新增，已回写 [LESSONS.md](LESSONS.md) L47）**：**`fresh_app()` 不保证前置成功**——
   本轮脚本在「App 未到前台」时继续按坐标点，**点到了桌面图标并打开了第三方 App（微信）**；
   规则：① 每次 `fresh_app()` 后**必须断言 `mCurrentFocus` 是目标包**，否则视为失败并重试；
   ② 事故后立即 `am force-stop <第三方包>` + 重新拉起目标 App，并检查是否改动过设置（本轮超时设置**未被改动**）。
4. **闸门**：`dart analyze` 0 / 逻辑测试 **35/35** / 单包前台构建 `√ Built …(68.9MB)` EXIT=0 /
   产物**双读一致 + `zipfile.testzip()` + 构建镜像一致** / 装机 **1.2.17**。
5. **残余（未计 PASS）**：`httpIdleTimeoutMs` 真实超时样本（两次定位失败）；steer/followUp 真机抽样；
   中止后已流出正文**无「已中断」标记**（未判定是否要加）；批次 D（MCP HTTP / 导出与会话操作逐项）与非付费项（A9 等）**未开始**。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（五十四期）', entry + '### 2026-10-10（五十四期）', 'CHANGELOG 五十五期')

# ── TODO：B4 结项 + B21 批次 C + 当前交付 ──────────────────────────
ok &= sub('TODO.md',
          '- **B4 abort/取消类映射**：**真机样本已到手（2026-10-10，v1.2.16 批次 B）** —— 长输出流式中点停止 ⇒ 错误卡标题 `⚠ 已中止` ✓，\n'
          '  但**正文仍是兜底 `请求失败。`**（明细 `原始错误：Request was aborted`）⇒ **判据「hero 不再落兜底」未达成**；\n'
          '  建议改法 = 正文写「已按你的要求中止；本次回复不完整」之类（一行文案 + 契约测试）；阻塞=**待拍板**。（ISSUE-071:106-112；`shots/pb5_02_after.png`）',
          '- **B4 abort/取消类映射**：✅ **已修 + 真机验证（2026-10-10，v1.2.17 / 206，用户拍板「现在就修」）** —— `friendlyError` 加 abort/取消分支，\n'
          '  正文 =「已按你的要求中止，本次回复不完整 → 可直接重发，或继续提问从当前上下文接着走。」+ 明细 `原始错误：Request was aborted`；\n'
          '  `friendly_error_test` +16 断言；真机再中止一次**不再出现 `请求失败。`**（`shots/pb6_02_aborted.png`）。（ISSUE-071:106-112）',
          'TODO B4 结项')

ok &= sub('TODO.md', '  ④ **未做**：`httpIdleTimeoutMs` 真实超时样本；\n  证据 `_scratch/paid-batch-a-2026-10-10/README.md` §8。',
          '  ④ **批次 C 已完成**：codemode（模型发起 → 脚本内真调 bash，输出 `CODEOK`）与 tool_search（真实回执）端到端 ✓；\n'
          '  ⑤ **未做**：`httpIdleTimeoutMs` 真实超时样本（两次定位失败）、steer/followUp 抽样；\n'
          '  证据 `_scratch/paid-batch-a-2026-10-10/README.md` §8/§9。',
          'TODO B21 批次C')

ok &= sub('TODO.md', '> 当前交付 = **v1.2.16 / 205**（phase-134），逻辑测试基线 = **35/35 文件**，构建 = **单包**（不再带 `--flavor`）。',
          '> 当前交付 = **v1.2.17 / 206**（phase-135），逻辑测试基线 = **35/35 文件**，构建 = **单包**（不再带 `--flavor`）。',
          'TODO §B 基线')

# ── MEMORY / PROJECT / RESEARCH ────────────────────────────────────
ok &= sub('MEMORY.md',
          '- 当前交付 **v1.2.16 / 205**（phase-134，2026-10-10，**ISSUE-093 修复：文本模型附图提示 + 一键切视觉模型** + 批次 B 真实失败态/中止取证；',
          '- 当前交付 **v1.2.17 / 206**（phase-135，2026-10-10，**B4 修复：中止类错误不再落兜底** + 批次 C 端到端（codemode/tool_search）；'
          '上一版 v1.2.16 / 205 = ISSUE-093 修复（文本模型附图提示 + 一键切视觉模型）+ 批次 B 取证；',
          'MEMORY 当前交付')
ok &= sub('MEMORY.md', '→ 现「**v1.2.16 / 205**」（代码 HEAD `93f3db9`', '→ 现「**v1.2.17 / 206**」（代码 HEAD `7618609`', 'MEMORY 已更正链')
ok &= sub('MEMORY.md', '**当前三处一致 = v1.2.16 / 205，无漂移（2026-10-10 v1.2.16 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          '**当前三处一致 = v1.2.17 / 206，无漂移（2026-10-10 v1.2.17 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          'MEMORY 三处一致')

ok &= sub('PROJECT.md',
          '- 当前交付 **v1.2.16 / 205**（phase-134，2026-10-10；**ISSUE-093 修复——文本模型附图提示 + 一键切视觉模型** + 批次 B 真实失败态/中止取证；',
          '- 当前交付 **v1.2.17 / 206**（phase-135，2026-10-10；**B4 修复——中止类错误不再落兜底** + 批次 C 端到端（codemode/tool_search）；\n'
          '  上一版 v1.2.16 / 205 = ISSUE-093 修复（文本模型附图提示 + 一键切视觉模型）+ 批次 B 取证；',
          'PROJECT 当前交付')
ok &= sub('PROJECT.md', '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.16.md](pipocket/releases/VERSIONS-v1.2.16.md)）',
          '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.17.md](pipocket/releases/VERSIONS-v1.2.17.md)）', 'PROJECT VERSIONS 链接')
ok &= sub('PROJECT.md', '- 代码基线 = HEAD `93f3db9`（2026-10-10：**ISSUE-093 文本模型附图提示 + 一键切视觉模型** + 升版 v1.2.16/205）；此前 `2d1dc6a`',
          '- 代码基线 = HEAD `7618609`（2026-10-10：**B4 中止不落兜底** + 批次 C 端到端 + 升版 v1.2.17/206）；此前 `93f3db9`（ISSUE-093 + v1.2.16/205）、`2d1dc6a`',
          'PROJECT 代码基线')
ok &= sub('PROJECT.md', '- 交付装机（2026-10-10 **v1.2.16/205** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.16/205** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          '- 交付装机（2026-10-10 **v1.2.17/206** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.17/206** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          'PROJECT 装机')
ok &= sub('RESEARCH.md', '> 当前交付 **v1.2.16 / 205**', '> 当前交付 **v1.2.17 / 206**', 'RESEARCH 当前交付')

# ── LESSONS L47 ────────────────────────────────────────────────────
l47 = '''

## L47 `fresh_app()` 不保证前置成功：脚本会点到桌面图标、打开第三方 App（2026-10-10，v1.2.17）

- **FACT**：本轮脚本在**未能把 PiPocket 拉回前台**的情况下继续按坐标点击（`设置`、`引擎` 等 UI 坐标在桌面上落到图标位置），
  结果**打开了微信**（第三方 App，含用户会话数据）；同时「HTTP 空闲超时」设置项定位失败，整段脚本静默跑偏。
  事后处理：`am force-stop com.tencent.mm`（立即关闭，不浏览用户数据）+ 重新拉起 PiPocket；复核确认**超时设置未被改动**。
- **为什么会发生**：`am force-stop` + `monkey LAUNCHER` 之后**没有断言 App 已到前台**就继续按坐标操作；
  uiautomator 定位失败时脚本没有硬失败，而是继续执行下一条点击。
- **Rule**：
  ① `fresh_app()` / 任何切换 App 的动作之后**必须断言 `mCurrentFocus` 含目标包名**，不满足即重试/失败退出（AGENTS §5.3 ②）；
  ② **定位失败要硬失败**（`raise`/`return`），不要带着未知状态继续点击——否则错误会累积成「点了别的 App」；
  ③ 发生误触第三方 App 时：**立即 `force-stop` 该包**（不进入其界面翻看用户数据），再恢复目标 App，并**复核被操作过的设置项**是否仍为原值；
  ④ 涉及第三方 App 的坐标区（桌面 dock/图标网格）**永不作为点击目标**，脚本里显式排除 y 越界/包名不符的场景。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l47)
print('HIT   LESSONS.md     L47')
N[0] += 1

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')
