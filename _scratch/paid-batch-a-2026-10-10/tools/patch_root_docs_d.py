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
          '- **代码 HEAD = `7618609`**（2026-10-10：**B4 修复——中止类错误不再落兜底** + **批次 C 端到端（codemode / tool_search）**，**v1.2.17 / 206**）；\n'
          '  上一里程碑 = `93f3db9`',
          '- **代码 HEAD = `861a728`**（2026-10-10：**ISSUE-094 冷启动导出报 Bad state** + **ISSUE-095 重命名可见化**，**v1.2.19 / 208**）；\n'
          '  上一里程碑 = `7618609`（**B4 中止不落兜底** + 批次 C 端到端，**v1.2.17 / 206**）、`93f3db9`',
          'CHANGELOG 代码 HEAD')

ok &= sub('CHANGELOG.md',
          '  **当前交付产物 = v1.2.17 / 206**（**单包** `pipocket-v1.2.17-arm64-release.apk` · 72,294,074 B · sha256 `919C07A0…2C7B`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.17.md](pipocket/releases/VERSIONS-v1.2.17.md)），\n'
          '  **构建于 `7618609` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          '  **当前交付产物 = v1.2.19 / 208**（**单包** `pipocket-v1.2.19-arm64-release.apk` · 72,296,306 B · sha256 `A2788CD5…4DC9`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.19.md](pipocket/releases/VERSIONS-v1.2.19.md)；同批 v1.2.18 / 207 见\n'
          '  [VERSIONS-v1.2.18.md](pipocket/releases/VERSIONS-v1.2.18.md)），\n'
          '  **构建于 `861a728` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          'CHANGELOG 当前交付')

ok &= sub('CHANGELOG.md',
          '- **口径区分**：phase/交付基线 = **phase-135 / v1.2.17 / 206**；**代码基线 = HEAD `7618609`**\n'
          '  （历史口径：phase-134 / v1.2.16 / 205 / `93f3db9`；',
          '- **口径区分**：phase/交付基线 = **phase-137 / v1.2.19 / 208**；**代码基线 = HEAD `861a728`**\n'
          '  （历史口径：phase-136 / v1.2.18 / 207 / `861a728`；phase-135 / v1.2.17 / 206 / `7618609`；phase-134 / v1.2.16 / 205 / `93f3db9`；',
          'CHANGELOG 口径区分')

ok &= sub('CHANGELOG.md', '## 版本总表（当前交付 = **v1.2.17 / 206**）',
          '## 版本总表（当前交付 = **v1.2.19 / 208**）', 'CHANGELOG 版本总表头')

ok &= sub('CHANGELOG.md', '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n',
          '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n'
          '| **v1.2.19 / 208** | phase-137 | 2026-10-10 | **ISSUE-095 修复：重命名会话在 UI 上完全不可见** —— '
          '根因 = `listSessions()` 与聊天页 `_sessionTitle` **只取首条用户消息**，而 pi 真的落盘 `session_info.name`（`getSessionName()` 取最后一条）'
          '且 `get_state` 本就回 `sessionName`；修复 = 纯函数 `sessionNameFromLines`/`sessionNameFromTail` + `title` 名字优先（头部 60 行扫不到只读尾部 16KB）'
          '+ `_sessionName` 顶栏显示 + 改名后立刻回读；**真机** = 旧版改的名 `PD-RENAMED3` 在新版**列表与顶栏**均可见 ⇒ 反证 rename RPC 一直成功。'
          '测试 37/37。残余：⋮ 菜单改名当场回读、搜索口径取舍、克隆/分叉结果 |\n'
          '| **v1.2.18 / 207** | phase-136 | 2026-10-10 | **ISSUE-094 修复：冷启动后引擎栏「导出 HTML」报 `Bad state: 当前没有会话文件`** —— '
          '根因 = `currentSessionFile` 只有 switch/new 会写，冷启动后无人写（会话列表同时失去「当前会话」高亮）；'
          '修复 = `syncSessionFile()` + `applyState(data)`（用已有 `get_state` 回执、非空才写），聊天页零额外 RPC、引擎页 refresh 主动同步；'
          '**真机** = 冷启动直点导出从 App 侧 `Bad state:` 变为引擎侧 `Nothing to export yet…`，**有消息时不切会话导出成功**（`已导出 …html`）。测试 36/36 |\n',
          'CHANGELOG 版本总表新行')

ok &= sub('CHANGELOG.md',
          '产物体积（**当前版 = v1.2.17，单包**）：`pipocket-v1.2.17-arm64-release.apk` **72,294,074 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.17.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.16 为 72,294,158 B；',
          '产物体积（**当前版 = v1.2.19，单包**）：`pipocket-v1.2.19-arm64-release.apk` **72,296,306 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.19.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.18 为 72,294,422 B；v1.2.17 为 72,294,074 B；v1.2.16 为 72,294,158 B；',
          'CHANGELOG 产物体积')

entry = '''### 2026-10-10（五十六期）— **批次 D 零成本项**：ISSUE-094（冷启动导出报 Bad state）+ ISSUE-095（重命名不可见）两处真缺陷，各出一版修掉

**背景**：用户「都做」⇒ 批次 D（零成本）逐项做：导出 HTML 回执 / 重命名 / 克隆 / 分叉 / B15 与资源页回归。**逐项真机跑的过程中抓到两个真缺陷**。

1. **导出 HTML（FACT）**：冷启动后直点引擎栏「导出 HTML」⇒ `导出失败：Bad state: 当前没有会话文件`；会话列表也无「当前会话」高亮。
   A/B 判定：先切一次会话再导出 **成功**（`已导出 …/pihome/exports/<id>.html`）⇒ `currentSessionFile` 只有 switch/new 会写 ⇒ 冷启动无人写 ⇒ **ISSUE-094**。
   修复：`syncSessionFile()` + `applyState(data)`（用已有 `get_state` 回执、**非空才写**），聊天页 `_refreshState` 调用（**零额外 RPC**）、引擎页 `refresh` 主动同步；
   **真机（v1.2.18）**：直点导出的错误从 App 侧 `Bad state:` 变为引擎侧 `Nothing to export yet…`（说明请求真的发出），
   冷启动 → 发一条消息 → **不切会话**导出 ⇒ `已导出 …html` ✓。
2. **重命名（FACT）**：重命名对话框**字段回读证明输入生效**（清空→空、输入→`PD-RENAMED3`），但确认后**卡片标题纹丝不动**。
   根因（代码 + engine bundle 对读）：`listSessions()` 与聊天页 `_sessionTitle` **只取首条用户消息**；
   而 pi 的 `set_session_name` → `appendSessionInfo(name)` 真的落盘（`session_info.name`，`getSessionName()` 取最后一条），
   `get_state` **本就回 `sessionName`** —— App 一个字都没用 ⇒ **ISSUE-095**。
   修复：纯函数 `sessionNameFromLines`/`sessionNameFromTail`（最后一条非空、坏行跳过、截断首行丢弃）+ `title` 名字优先
   （头部 60 行扫不到则**只读尾部 16KB**）+ `_sessionName` 顶栏显示 + 改名后立刻回读；
   **真机（v1.2.19）**：旧版改的名 `PD-RENAMED3` 在新版**列表**（`PD-RENAMED3 今天 13:27 · 3 条 · <$0.01`）与**聊天页顶栏**均可见
   ⇒ **反证 rename RPC 一直是成功的**，缺的只是 UI 显示。
3. **批次 D 其余**：B15 诊断开关读写与资源页回归**已在批次 A/B 复核**（诊断包导出成功、开关复读还原）；
   分叉面板可打开且列出正确分叉点（`选择分叉起点` + 首条用户消息）✓，**选点后的结果未证实**；克隆计数未证实；
   重命名对话框的**自动化确认按钮定位**仍不稳（软键盘顶偏布局 ⇒ 每次点击前必须重新 dump，见 LESSONS L48）。
4. **方法学（新增 LESSONS L48）**：① Flutter 对话框里的输入要用**字段回读**证明（清空后 dump、输入后 dump），
   否则「点了没变」无法区分「输入没进去」与「功能不生效」；② 点确认按钮前**必须重新 dump 取坐标**（软键盘弹出会重排布局，旧坐标会点空）。
5. **闸门**：`dart analyze` 0 / 逻辑测试 **36/36 → 37/37**（+`session_file_sync_test` 9 条、+`session_name_test` 14 条）/
   单包前台构建 `√ Built …(68.9MB)` ×2 / 两版产物**双读 + zip + 镜像一致** / 装机 **1.2.18、1.2.19**。
   交付记录：[VERSIONS-v1.2.18.md](pipocket/releases/VERSIONS-v1.2.18.md)、[VERSIONS-v1.2.19.md](pipocket/releases/VERSIONS-v1.2.19.md)。
6. **残余**：批次 D 的 **MCP HTTP 真实端点**未做；非付费项（A9 等）未开始；上面第 3 条的克隆/分叉与对话框定位。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（五十五期）', entry + '### 2026-10-10（五十五期）', 'CHANGELOG 五十六期')

# ── TODO ────────────────────────────────────────────────────────────
ok &= sub('TODO.md', '- **B18（新，2026-10-10）导出-HTML 回执 + rename/clone/fork 端到端**',
          '- **B18**（2026-10-10）导出-HTML 回执 + rename/clone/fork 端到端：🟡 **批次 D 部分完成（v1.2.18/v1.2.19）** ——\n'
          '  ① **导出回执 ✓**：冷启动直点导出报 `Bad state: 当前没有会话文件` ⇒ **ISSUE-094 已修**，真机「有消息时不切会话导出成功」；\n'
          '  ② **重命名 ✓**：字段输入生效但 UI 不可见 ⇒ **ISSUE-095 已修**，真机列表与顶栏均显示会话名；\n'
          '  ③ **分叉**：面板可开且列出正确分叉点 ✓，**选点后的结果未证实**；**克隆**计数未证实；**B15/资源页**已在批次 A/B 复核；\n'
          '  ④ 残余：Flutter 对话框自动化定位（软键盘顶偏）见 LESSONS L48。\n'
          '  原条目：**B18（新，2026-10-10）导出-HTML 回执 + rename/clone/fork 端到端**',
          'TODO B18')

ok &= sub('TODO.md', '> 当前交付 = **v1.2.17 / 206**（phase-135），逻辑测试基线 = **35/35 文件**，构建 = **单包**（不再带 `--flavor`）。',
          '> 当前交付 = **v1.2.19 / 208**（phase-137），逻辑测试基线 = **37/37 文件**，构建 = **单包**（不再带 `--flavor`）。',
          'TODO §B 基线')
ok &= sub('TODO.md', '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **35/35**（当前基线）；',
          '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **37/37**（当前基线）；', 'TODO 判据 3')
ok &= sub('TODO.md', '4. 每版必跑：`dart analyze` + 逻辑测试（当前 35/35）',
          '4. 每版必跑：`dart analyze` + 逻辑测试（当前 37/37）', 'TODO 每版必跑')

# ── MEMORY / PROJECT / RESEARCH ─────────────────────────────────────
ok &= sub('MEMORY.md',
          '- 当前交付 **v1.2.17 / 206**（phase-135，2026-10-10，**B4 修复：中止类错误不再落兜底** + 批次 C 端到端（codemode/tool_search）；',
          '- 当前交付 **v1.2.19 / 208**（phase-137，2026-10-10，**ISSUE-095 重命名可见化** + **ISSUE-094 冷启动导出修复**（v1.2.18 / 207）；'
          '上一版 v1.2.17 / 206 = B4 中止不落兜底 + 批次 C 端到端（codemode/tool_search）；',
          'MEMORY 当前交付')
ok &= sub('MEMORY.md', '→ 现「**v1.2.17 / 206**」（代码 HEAD `7618609`', '→ 现「**v1.2.19 / 208**」（代码 HEAD `861a728`', 'MEMORY 已更正链')
ok &= sub('MEMORY.md', '**当前三处一致 = v1.2.17 / 206，无漂移（2026-10-10 v1.2.17 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          '**当前三处一致 = v1.2.19 / 208，无漂移（2026-10-10 v1.2.19 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          'MEMORY 三处一致')
ok &= sub('MEMORY.md', '- **附图前先看模型能力**（2026-10-10 ISSUE-093，v1.2.16）：',
          '- **会话名是 pi 的一等数据**（2026-10-10 ISSUE-095，v1.2.19）：`set_session_name` 往会话文件追加 `{"type":"session_info",…,"name":…}`，'
          '`getSessionName()` **从后往前取最后一条**；`get_state` 回执里就有 `sessionName` ⇒ **列表/顶栏都必须读名字**（`sessionNameFromLines`/`sessionNameFromTail`），'
          '不能只用「首条用户消息」当标题，否则重命名看起来完全无效。\n'
          '- **冷启动后要补同步会话态**（2026-10-10 ISSUE-094，v1.2.18）：`currentSessionFile` 只有 switch/new 会写；'
          '冷启动（引擎自己恢复会话）后必须由页面刷新补齐（`applyState(get_state回执)` / `syncSessionFile()`），否则导出等入口报 `Bad state`。\n'
          '- **附图前先看模型能力**（2026-10-10 ISSUE-093，v1.2.16）：',
          'MEMORY 架构约定 094/095')

ok &= sub('PROJECT.md',
          '- 当前交付 **v1.2.17 / 206**（phase-135，2026-10-10；**B4 修复——中止类错误不再落兜底** + 批次 C 端到端（codemode/tool_search）；',
          '- 当前交付 **v1.2.19 / 208**（phase-137，2026-10-10；**ISSUE-095 重命名可见化** + **ISSUE-094 冷启动导出修复**（v1.2.18 / 207）；\n'
          '  上一版 v1.2.17 / 206 = B4 中止不落兜底 + 批次 C 端到端（codemode/tool_search）；',
          'PROJECT 当前交付')
ok &= sub('PROJECT.md', '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.17.md](pipocket/releases/VERSIONS-v1.2.17.md)）',
          '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.19.md](pipocket/releases/VERSIONS-v1.2.19.md)）', 'PROJECT VERSIONS 链接')
ok &= sub('PROJECT.md', '- 代码基线 = HEAD `7618609`（2026-10-10：**B4 中止不落兜底** + 批次 C 端到端 + 升版 v1.2.17/206）；此前 `93f3db9`',
          '- 代码基线 = HEAD `861a728`（2026-10-10：**ISSUE-094/095 修复** + 升版 v1.2.18/207、v1.2.19/208）；此前 `7618609`（B4 + 批次 C + v1.2.17/206）、`93f3db9`',
          'PROJECT 代码基线')
ok &= sub('PROJECT.md', '- 交付装机（2026-10-10 **v1.2.17/206** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.17/206** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          '- 交付装机（2026-10-10 **v1.2.19/208** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.19/208** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          'PROJECT 装机')
ok &= sub('RESEARCH.md', '> 当前交付 **v1.2.17 / 206**', '> 当前交付 **v1.2.19 / 208**', 'RESEARCH 当前交付')

# ── LESSONS L48 ─────────────────────────────────────────────────────
l48 = '''

## L48 Flutter 对话框自动化：用「字段回读」区分「输入没进去」与「功能不生效」，点确认前必须重新 dump（2026-10-10，v1.2.19）

- **FACT**：
  ① 会话重命名对话框里，只按坐标点「确定」+ 读卡片标题，得到的是「**没变化**」；
     加上**字段回读**（清空后 dump 一次、输入后 dump 一次）才看清真相：
     **输入确实进了字段**（清空→空、输入→`PD-RENAMED3`），没变的是**列表标题的数据源**（只取首条用户消息）⇒ 真缺陷 ISSUE-095；
  ② 软键盘弹出会**重排对话框布局** ⇒ 用**弹出前**取的坐标点「确定」会点空（本轮第一次尝试即如此），
     每次点击前**重新 dump** 才成功定位；
  ③ 反证一个「功能坏了」的最快方法：**换一条数据通路读同一个事实**。
     本例旧版写进文件的名字，被新版读出来了 ⇒ 立刻证明 `rename` RPC 一直是好的，坏的只是显示。
- **Rule**：
  ① 涉及输入框的 UI 测试，**必须 dump 输入前后两次字段值**并在日志里留证（不能只看最终结果）；
  ② 任何会弹软键盘的界面，**点确认/保存前重新 dump 取坐标**；坐标跨「键盘开合」不可复用；
  ③ 判定「某功能无效」前，先找一条**独立通路**验证底层是否生效（文件内容 / RPC 回执 / 引擎状态），
     区分「后端没做」与「UI 没显示」——两者的修法完全不同。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l48)
print('HIT   LESSONS.md     L48')
N[0] += 1

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')
