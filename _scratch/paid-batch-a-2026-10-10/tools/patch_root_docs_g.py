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
          '- **代码 HEAD = `861a728`**（2026-10-10：**ISSUE-094 冷启动导出报 Bad state** + **ISSUE-095 重命名可见化**，**v1.2.19 / 208**）；\n'
          '  上一里程碑 = `7618609`',
          '- **代码 HEAD = `9f7880c`**（2026-10-10：**A9 会话列表「只看当前工作区」开关（默认关）**，**v1.2.20 / 209**）；\n'
          '  上一里程碑 = `861a728`（**ISSUE-094 冷启动导出报 Bad state** + **ISSUE-095 重命名可见化**，**v1.2.19 / 208**）、`7618609`',
          'CHANGELOG 代码 HEAD')

ok &= sub('CHANGELOG.md',
          '  **当前交付产物 = v1.2.19 / 208**（**单包** `pipocket-v1.2.19-arm64-release.apk` · 72,296,306 B · sha256 `A2788CD5…4DC9`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.19.md](pipocket/releases/VERSIONS-v1.2.19.md)；同批 v1.2.18 / 207 见\n'
          '  [VERSIONS-v1.2.18.md](pipocket/releases/VERSIONS-v1.2.18.md)），\n'
          '  **构建于 `861a728` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          '  **当前交付产物 = v1.2.20 / 209**（**单包** `pipocket-v1.2.20-arm64-release.apk` · 72,327,070 B · sha256 `5A351C90…CCB5`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.20.md](pipocket/releases/VERSIONS-v1.2.20.md)；同批 v1.2.19 / 208 见\n'
          '  [VERSIONS-v1.2.19.md](pipocket/releases/VERSIONS-v1.2.19.md)、v1.2.18 / 207 见 [VERSIONS-v1.2.18.md](pipocket/releases/VERSIONS-v1.2.18.md)），\n'
          '  **构建于 `9f7880c` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          'CHANGELOG 当前交付')

ok &= sub('CHANGELOG.md',
          '- **口径区分**：phase/交付基线 = **phase-137 / v1.2.19 / 208**；**代码基线 = HEAD `861a728`**\n'
          '  （历史口径：phase-136 / v1.2.18 / 207 / `861a728`；',
          '- **口径区分**：phase/交付基线 = **phase-138 / v1.2.20 / 209**；**代码基线 = HEAD `9f7880c`**\n'
          '  （历史口径：phase-137 / v1.2.19 / 208 / `861a728`；phase-136 / v1.2.18 / 207 / `861a728`；',
          'CHANGELOG 口径区分')

ok &= sub('CHANGELOG.md', '## 版本总表（当前交付 = **v1.2.19 / 208**）',
          '## 版本总表（当前交付 = **v1.2.20 / 209**）', 'CHANGELOG 版本总表头')

ok &= sub('CHANGELOG.md', '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n',
          '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n'
          '| **v1.2.20 / 209** | phase-138 | 2026-10-10 | **A9 补齐：会话列表「只看当前工作区」开关（默认关，不改变既有行为）** —— '
          '核对结论：分组早已实现（`sessions_page.dart:141,245,323` 渲染「工作区 · <cwd>」组头 + 当前会话强调条），过滤未实现；'
          '实现 = 纯函数 `filterSessionsByWorkspace`（关时**原样返回同一 List 实例**；开时只留 cwd 与当前工作区逐字相同者；当前工作区空/未知⇒**不过滤**）'
          '+ `_onlyCurrentWs`（默认 false，SP key `sessionsOnlyCurrentWorkspace`）+ 搜索行右侧开关（`全部工作区` / `当前工作区 N/M`）；'
          '测试 +14 条（9 纯函数 + 5 接线契约）⇒ **38/38**；**真机** = 默认 7 条/3 组头 → 开 `当前工作区 6/7` 6 条/1 组头 → 关回 7 条 → **开+重启仍为开（持久化）** → 复原默认关。'
          '残余：组头可能不连续（mtime 排序 + 相邻分组，与本次改动无关）；搜索∧过滤语义未与用户确认 |\n',
          'CHANGELOG 版本总表新行')

ok &= sub('CHANGELOG.md',
          '产物体积（**当前版 = v1.2.19，单包**）：`pipocket-v1.2.19-arm64-release.apk` **72,296,306 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.19.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.18 为 72,294,422 B；',
          '产物体积（**当前版 = v1.2.20，单包**）：`pipocket-v1.2.20-arm64-release.apk` **72,327,070 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.20.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.19 为 72,296,306 B；v1.2.18 为 72,294,422 B；',
          'CHANGELOG 产物体积')

entry = '''### 2026-10-10（五十九期）— **A9 补齐：会话列表「只看当前工作区」开关（默认关）**（**v1.2.20 / 209**）

**用户指令**：「都做」⇒ 非付费项 A9（会话列表按工作区过滤/分组）**核对与补齐**。

1. **核对（FACT，v1.2.19）**：**分组早已实现** —— `ui/sessions_page.dart:141,245,323` 按 `cwd` 渲染「工作区 · <cwd>」组头，
   当前会话另有左侧强调条 + 主题高亮底；**过滤未实现**（当时登记为「需拍板」）。
2. **实现（外科手术式；默认关 ⇒ 不改变既有行为）**：
   - `lib/session_files.dart` 新增纯函数 **`filterSessionsByWorkspace(sessions, currentCwd, onlyCurrent)`**：
     关 ⇒ **原样返回同一 List 实例**（零拷贝）；开 ⇒ 只留 `cwd` 与当前工作区**逐字相同**者；当前工作区为空/未知 ⇒ **不过滤**（保守，宁可多显示）。
   - `lib/ui/sessions_page.dart` 新增 `_onlyCurrentWs`（**默认 false**，SharedPreferences key `sessionsOnlyCurrentWorkspace` 持久化）；
     `_reload()` 在搜索之后按 `WorkspaceManager.instance.currentPath()` 过滤（与 AGENTS §5.1 的单一工作区链路同源）；
     搜索行右侧新增开关：关时 **`全部工作区`**、开时 **`当前工作区 N/M`**（N=过滤后条数 / M=过滤前总数）。
   - `test/logic/session_workspace_filter_test.dart` **新增 14 条**（9 纯函数断言 + 5 条接线契约）⇒ 逻辑测试 **38/38**。
3. **真机验证（FACT，v1.2.20）**：默认 `全部工作区` **7 条** / 3 组头 → 打开 **`当前工作区 6/7`、6 条、1 组头**（异工作区那条被剔除）→
   关回 **7 条** → **开 → 重启 App 仍为开**（持久化生效）→ 复原默认关；探针会话与我在 Download 误产生的空会话**均已删除**（剩 5 条全是用户会话），
   工作区确认 `…/pi agent/default`，自动旋转恢复。
4. **残余（如实，不计 PASS）**：① **组头可能不连续**（列表按 `mtime` 排序、分组只看**相邻**是否同 cwd ⇒ 7 条会话出现 3 个组头 default/Download/default；
   与本次改动无关，若要「同工作区聚在一起」需改成按 cwd 排序再按 mtime，属新取舍 ⇒ 待拍板）；② 搜索与过滤是**与**关系（同时开可能空列表，未与用户确认）；
   ③ 「当前工作区未知 ⇒ 不过滤」只由纯函数测试覆盖（设备上未构造该场景）。
5. **闸门**：`dart analyze` 0 / 逻辑测试 **38/38** / 单包前台构建 `√ Built …(69.0MB)` EXIT=0 / 产物**双读 + zip + 镜像一致** / 装机 **1.2.20**。
   交付记录 [VERSIONS-v1.2.20.md](pipocket/releases/VERSIONS-v1.2.20.md)。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（五十八期）', entry + '### 2026-10-10（五十八期）', 'CHANGELOG 五十九期')

# TODO：A9 结项 + §B 基线
ok &= sub('TODO.md', '### A9 会话列表按当前工作区过滤/分组 【🟡 分组 ✅ 已实现 / 过滤 ❌ 未做（P3，待拍板）】',
          '### A9 会话列表按当前工作区过滤/分组 【✅ 分组已实现 + **过滤已补齐（2026-10-10，v1.2.20 / 209）**】',
          'TODO A9 标题')
ok &= sub('TODO.md', '- 阻塞：**过滤部分需拍板排期**（分组部分已完成，2026-10-10 核对）。来源：ISSUE-029:279,302；prog:2218；INDEX:51',
          '- **补齐（FACT，v1.2.20 / 209）**：新增纯函数 `filterSessionsByWorkspace` + 会话页开关 **「只看当前工作区」（默认关，SP 持久化）**；\n'
          '  真机：默认 `全部工作区` 7 条/3 组头 → 开 `当前工作区 6/7` 6 条/**1 组头** → 关回 7 条 → 开+重启仍为开 ✓；测试 38/38。\n'
          '- **残余**：组头可能不连续（列表按 mtime 排序、分组只看相邻 ⇒ 7 条 3 组头；与本改动无关，改法待拍板）；搜索与过滤为「与」关系未确认；"当前工作区未知⇒不过滤"仅纯函数覆盖。\n'
          '- 阻塞：**无**（默认关闭，不改变既有行为）。来源：ISSUE-029:279,302；prog:2218；INDEX:51',
          'TODO A9 结项')

ok &= sub('TODO.md', '> 当前交付 = **v1.2.19 / 208**（phase-137），逻辑测试基线 = **37/37 文件**，构建 = **单包**（不再带 `--flavor`）。',
          '> 当前交付 = **v1.2.20 / 209**（phase-138），逻辑测试基线 = **38/38 文件**，构建 = **单包**（不再带 `--flavor`）。',
          'TODO §B 基线')
ok &= sub('TODO.md', '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **37/37**（当前基线）；',
          '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **38/38**（当前基线）；', 'TODO 判据 3')
ok &= sub('TODO.md', '4. 每版必跑：`dart analyze` + 逻辑测试（当前 37/37）',
          '4. 每版必跑：`dart analyze` + 逻辑测试（当前 38/38）', 'TODO 每版必跑')

# MEMORY / PROJECT / RESEARCH
ok &= sub('MEMORY.md',
          '- 当前交付 **v1.2.19 / 208**（phase-137，2026-10-10，**ISSUE-095 重命名可见化** + **ISSUE-094 冷启动导出修复**（v1.2.18 / 207）；',
          '- 当前交付 **v1.2.20 / 209**（phase-138，2026-10-10，**A9 会话列表「只看当前工作区」开关（默认关）**；'
          '上一版 v1.2.19 / 208 = ISSUE-095 重命名可见化 + ISSUE-094 冷启动导出修复（v1.2.18 / 207）；',
          'MEMORY 当前交付')
ok &= sub('MEMORY.md', '→ 现「**v1.2.19 / 208**」（代码 HEAD `861a728`', '→ 现「**v1.2.20 / 209**」（代码 HEAD `9f7880c`', 'MEMORY 已更正链')
ok &= sub('MEMORY.md', '**当前三处一致 = v1.2.19 / 208，无漂移（2026-10-10 v1.2.19 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          '**当前三处一致 = v1.2.20 / 209，无漂移（2026-10-10 v1.2.20 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          'MEMORY 三处一致')

ok &= sub('PROJECT.md',
          '- 当前交付 **v1.2.19 / 208**（phase-137，2026-10-10；**ISSUE-095 重命名可见化** + **ISSUE-094 冷启动导出修复**（v1.2.18 / 207）；',
          '- 当前交付 **v1.2.20 / 209**（phase-138，2026-10-10；**A9 会话列表「只看当前工作区」开关（默认关）**；\n'
          '  上一版 v1.2.19 / 208 = ISSUE-095 重命名可见化 + ISSUE-094 冷启动导出修复（v1.2.18 / 207）；',
          'PROJECT 当前交付')
ok &= sub('PROJECT.md', '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.19.md](pipocket/releases/VERSIONS-v1.2.19.md)）',
          '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.20.md](pipocket/releases/VERSIONS-v1.2.20.md)）', 'PROJECT VERSIONS 链接')
ok &= sub('PROJECT.md', '- 代码基线 = HEAD `861a728`（2026-10-10：**ISSUE-094/095 修复** + 升版 v1.2.18/207、v1.2.19/208）；此前 `7618609`',
          '- 代码基线 = HEAD `9f7880c`（2026-10-10：**A9 会话列表工作区过滤开关** + 升版 v1.2.20/209）；此前 `861a728`（ISSUE-094/095 + v1.2.18/207、v1.2.19/208）、`7618609`',
          'PROJECT 代码基线')
ok &= sub('PROJECT.md', '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **37/37**）',
          '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **38/38**）', 'PROJECT 测试基线')
ok &= sub('PROJECT.md', '- 交付装机（2026-10-10 **v1.2.19/208** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.19/208** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          '- 交付装机（2026-10-10 **v1.2.20/209** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.20/209** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          'PROJECT 装机')
ok &= sub('RESEARCH.md', '> 当前交付 **v1.2.19 / 208**', '> 当前交付 **v1.2.20 / 209**', 'RESEARCH 当前交付')

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')
