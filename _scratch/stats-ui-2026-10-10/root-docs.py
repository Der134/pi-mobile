import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
miss = []
def rep(fname, old, new):
    p = ROOT / fname
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((fname, old[:50].replace('\n','\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

# ── 当前值 v1.2.12 / 201 ──
rep('CHANGELOG.md',
 "- **代码 HEAD = `675c859`**（2026-10-10：**ISSUE-089 诊断包脱敏漏口修复** + A3 跨供应商/中止样本）；\n  上一里程碑 = `64138d3`（B15 compact 诊断开关 UI 化 + A3 收尾）、",
 "- **代码 HEAD = `33ddb3e`**（2026-10-10：**ISSUE-090 底栏会话统计状态条 + 统计面板**（用户需求））；\n  上一里程碑 = `675c859`（ISSUE-089 诊断包脱敏漏口修复 + A3 跨供应商/中止样本）、")
rep('CHANGELOG.md',
 "  **当前交付产物 = v1.2.11 / 200**（**单包** `pipocket-v1.2.11-arm64-release.apk` · 72,281,410 B · sha256 `D39FDF5D…25F2`，\n  见 [pipocket/releases/VERSIONS-v1.2.11.md](pipocket/releases/VERSIONS-v1.2.11.md)），\n  **构建于工作区状态 = `675c859` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。",
 "  **当前交付产物 = v1.2.12 / 201**（**单包** `pipocket-v1.2.12-arm64-release.apk` · 72,292,054 B · sha256 `87F9375B…8A78`，\n  见 [pipocket/releases/VERSIONS-v1.2.12.md](pipocket/releases/VERSIONS-v1.2.12.md)），\n  **构建于工作区状态 = `33ddb3e` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。")
rep('CHANGELOG.md',
 "- **口径区分**：phase/交付基线 = **phase-128 / v1.2.11 / 200**；**代码基线 = HEAD `675c859`**\n  （历史口径：phase-127 / v1.2.10 / 199 / `64138d3`；",
 "- **口径区分**：phase/交付基线 = **phase-129 / v1.2.12 / 201**；**代码基线 = HEAD `33ddb3e`**\n  （历史口径：phase-128 / v1.2.11 / 200 / `675c859`；phase-127 / v1.2.10 / 199 / `64138d3`；")
rep('CHANGELOG.md', "## 版本总表（当前交付 = **v1.2.11 / 200**）", "## 版本总表（当前交付 = **v1.2.12 / 201**）")
rep('CHANGELOG.md',
 "产物体积（**当前版 = v1.2.11，单包**）：`pipocket-v1.2.11-arm64-release.apk` **72,281,410 B**（sha256 见",
 "产物体积（**当前版 = v1.2.12，单包**）：`pipocket-v1.2.12-arm64-release.apk` **72,292,054 B**（sha256 见")
rep('CHANGELOG.md', "`pipocket/releases/VERSIONS-v1.2.11.md`）；历史各版见", "`pipocket/releases/VERSIONS-v1.2.12.md`）；历史各版见")
rep('CHANGELOG.md', "（v1.2.10 为 72,281,154 B；", "（v1.2.11 为 72,281,410 B；v1.2.10 为 72,281,154 B；")
rep('CHANGELOG.md',
 "| **v1.2.11 / 200** | phase-128 | 2026-10-10 |",
 "| **v1.2.12 / 201** | phase-129 | 2026-10-10 | **ISSUE-090 底栏会话统计状态条 + 统计面板**（**用户需求**，附三张截图：「聊天界面加入图中功能，点开统计数据如图，放在聊天输入框底部，和『Enter发送 Shift+Enter换行……』那一行」）：输入框底部**同一行**加可点状态条 `N 轮 · M 步 · K tok/s` + `X tok · 缓存命中 Y%`，点开面板显示「会话统计」（轮次·步数/工具调用/模型用时/工具调用用时/TTFT/TPS）与「Token 用量」（总量/缓存命中/未缓存输入/缓存读取/缓存写入/输出/费用）。**口径回源 pi TUI**（`dist/modes/interactive/components/footer.js`）：用量按 `usage` 累加、命中率 = `cacheRead/(input+cacheRead+cacheWrite)`；**时延类只能实时观测**（pi 不落时长）⇒ 历史/导入会话显 `—`（不猜）。需求截图自带算术已独立复核（`1,296,748+401,350,400+688,483=403,335,631`、`99.7%`）。实现：新纯模块 `usage_metrics.dart`（36 断言）+ reducer 用量/计时（**新增 `tool_execution_start` 处理**）+ `PiComposer.statsBar` + 面板。真机：历史会话 `4 轮·52 步·—`/`1.6M tok·95.2%`（面板 1,621,621 tok 自洽）；实时会话（1 次真实调用）`1 轮·1 步·4 tok/s`、模型用时 1 秒、TTFT 802 毫秒、TPS 4 tok/s；空会话全 0/—。闸门：analyze 0 / 逻辑测试 **33 文件** / 单包构建 / 产物双次哈希 + zip / 装机 1.2.12；花费 **$0.0002**。交付记录 `pipocket/releases/VERSIONS-v1.2.12.md` |\n| **v1.2.11 / 200** | phase-128 | 2026-10-10 |")

# ── TODO：当前交付行 + 需求项登记 ──
rep('TODO.md', "> 当前交付 = **v1.2.11 / 200**（phase-128），逻辑测试基线 = **32/32 文件**，构建 = **单包**（不再带 `--flavor`）。",
 "> 当前交付 = **v1.2.12 / 201**（phase-129），逻辑测试基线 = **33/33 文件**，构建 = **单包**（不再带 `--flavor`）。")
rep('TODO.md', "3. **闸门全绿**：`dart analyze` 0；逻辑测试 **32/32**（当前基线）；", "3. **闸门全绿**：`dart analyze` 0；逻辑测试 **33/33**（当前基线）；")
rep('TODO.md', "4. 每版必跑：`dart analyze` + 逻辑测试（当前 32/32）+", "4. 每版必跑：`dart analyze` + 逻辑测试（当前 33/33）+")

# ── PROJECT / MEMORY / RESEARCH / TROUBLESHOOTING / LESSONS ──
rep('PROJECT.md',
 "- 当前交付 **v1.2.11 / 200**（phase-128，2026-10-10；**ISSUE-089 诊断包脱敏漏口修复**——`ak-`/`org-`/`wrk_` 标识；\n  上一版 v1.2.10 / 199 = B15 诊断开关 UI 化；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.11.md](pipocket/releases/VERSIONS-v1.2.11.md)）",
 "- 当前交付 **v1.2.12 / 201**（phase-129，2026-10-10；**ISSUE-090 会话统计状态条 + 面板**（用户需求）——\n  真实用量与实时时延上屏；上一版 v1.2.11 / 200 = 诊断包脱敏漏口修复；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.12.md](pipocket/releases/VERSIONS-v1.2.12.md)）")
rep('PROJECT.md',
 "- 代码基线 = HEAD `675c859`（2026-10-10：**ISSUE-089 诊断包脱敏漏口修复** + A3 跨供应商/中止样本 + 升版 v1.2.11/200）；此前 `64138d3`（B15 诊断开关）、",
 "- 代码基线 = HEAD `33ddb3e`（2026-10-10：**ISSUE-090 会话统计状态条 + 面板** + 升版 v1.2.12/201）；此前 `675c859`（ISSUE-089 脱敏漏口）、`64138d3`（B15 诊断开关）、")
rep('PROJECT.md', "**v1.2.11/200 构建于 `675c859` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；",
 "**v1.2.12/201 构建于 `33ddb3e` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；")
rep('PROJECT.md',
 "- 交付装机（2026-10-10 **v1.2.11/200** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.11/200** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；",
 "- 交付装机（2026-10-10 **v1.2.12/201** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.12/201** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；")
rep('PROJECT.md',
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/a3-cross-2026-10-10/`；\n  上一版平板装机 v1.2.10/199 的取证见 `_scratch/a3-diag-2026-10-10/`）",
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/stats-ui-2026-10-10/`；\n  上一版平板装机 v1.2.11/200 的取证见 `_scratch/a3-cross-2026-10-10/`）")
rep('PROJECT.md', "- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **32/32**）", "- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **33/33**）")
rep('MEMORY.md',
 "- 当前交付 **v1.2.11 / 200**（phase-128，2026-10-10，**ISSUE-089 诊断包脱敏漏口修复**——`ak-`/`org-`/`wrk_` 标识；",
 "- 当前交付 **v1.2.12 / 201**（phase-129，2026-10-10，**ISSUE-090 会话统计状态条 + 面板**——真实用量与实时时延上屏；")
rep('MEMORY.md',
 "  上一版 v1.2.10 / 199 = B15 compact 诊断开关 UI 化；v1.2.3/192 为中间构建已删除）；",
 "  上一版 v1.2.11 / 200 = 诊断包脱敏漏口修复（`ak-`/`org-`/`wrk_`）；v1.2.3/192 为中间构建已删除）；")
rep('MEMORY.md',
 "→「v1.2.9 / 198」→「v1.2.10 / 199」→ 现「**v1.2.11 / 200**」（v1.2.3/192 为中间构建，依据",
 "→「v1.2.9 / 198」→「v1.2.10 / 199」→「v1.2.11 / 200」→ 现「**v1.2.12 / 201**」（v1.2.3/192 为中间构建，依据")
rep('MEMORY.md', "**当前三处一致 = v1.2.11 / 200，无漂移（2026-10-10 ISSUE-089 实测：",
 "**当前三处一致 = v1.2.12 / 201，无漂移（2026-10-10 ISSUE-090 实测：")
rep('RESEARCH.md', "> 当前交付 **v1.2.11 / 200**（**单包**；", "> 当前交付 **v1.2.12 / 201**（**单包**；")
rep('TROUBLESHOOTING.md',
 "- `pwsh tools\\run-logic-tests.ps1` 输出 **`逻辑测试：32/32 全部通过`** 且 `exit=0`（2026-10-10 B15 本轮实跑；历史基线 31/31、30/30、29/29",
 "- `pwsh tools\\run-logic-tests.ps1` 输出 **`逻辑测试：33/33 全部通过`** 且 `exit=0`（2026-10-10 ISSUE-090 本轮实跑；历史基线 32/32、31/31、30/30、29/29")
rep('LESSONS.md', "由 `tools/run-logic-tests.ps1` 统一跑（基线 **32/32 文", "由 `tools/run-logic-tests.ps1` 统一跑（基线 **33/33 文")

# MEMORY：统计口径长期知识
rep('MEMORY.md',
 "- **脱敏广度（FACT，2026-10-10 / ISSUE-089）**：",
 """- **会话统计口径（FACT，2026-10-10 / ISSUE-090；回源 pi TUI `footer.js`）**：用量按消息 `usage` 累加（assistant/toolResult/compaction/usage 条目同并一组）；
  **缓存命中 = cacheRead/(input+cacheRead+cacheWrite)**；**时延类只能实时观测**（pi 不落时长）：`message_start→首个 text_delta`=TTFT、
  `message_start→message_end`=模型用时、`tool_execution_start→tool_execution_end`=工具用时 ⇒ **历史/导入会话无时长样本，UI 一律 `—`**。
  实现在 `app/lib/usage_metrics.dart`（纯逻辑，与扫文件的 `session_stats.dart` 职责不同）。
- **脱敏广度（FACT，2026-10-10 / ISSUE-089）**：""")

# ── CHANGELOG 四十五期 ──
tl = """
### 2026-10-10（四十五期）— **ISSUE-090 底栏会话统计状态条 + 统计面板**（用户需求）（v1.2.12 / 201）

**用户指令**（附三张 pi TUI 截图）：「聊天界面加入图中功能，点开统计数据如图，放在聊天输入框底部，
和『Enter发送 Shift+Enter换行……』那一行」。

1. **需求拆解（FACT）**：① 输入框底部、**与提示行同一行**放状态条；② 状态条内容与截图一致
   （`12 轮 938 步 · 291 tok/s` 与 `372M tok · 缓存命中 99.7%`）；③ 点开显示「会话统计」+「Token 用量」两段面板。
2. **口径回源（FACT）**：截图里的数字**不是 RPC 字段**，而是客户端按消息 `usage` 现算 —— 回源随包资产
   `dist/modes/interactive/components/footer.js`：用量按 assistant/toolResult/`usage`/`compaction` 的 `usage` 累加；
   **缓存命中率 = `cacheRead/(input+cacheRead+cacheWrite)`**。需求截图**自带算术可独立复核**：
   `1,296,748 + 401,350,400 + 688,483 = 403,335,631`（总量）与 `401,350,400 / 402,647,148 = 99.7%`（命中）。
3. **时延类的真实来源（FACT，重要限制）**：pi **不把时长写进会话文件** ⇒ 模型用时 / TTFT / TPS **只能由 App 实时观测**：
   `message_start → 首个 text_delta` = TTFT、`message_start → message_end` = 模型用时、
   `tool_execution_start → tool_execution_end` = 工具用时（**该 start 事件此前被 App 完全忽略**，本批新增处理）。
   ⇒ **历史/导入会话一律显示 `—`**（不猜、不编），面板内附文字说明。
4. **实现（FACT）**：新纯模块 `app/lib/usage_metrics.dart`（`UsageTotals`/`LiveStats`/`LiveStatsAccumulator` + 5 个格式化函数，
   时间由调用方传入 ⇒ 可离线单测；与既有 `session_stats.dart`（扫会话文件得条数/费用）**职责不同故另建**）；
   `chat_reducer` 增 `usage`/`liveStats`（轮/步/工具数**从渲染消息数出**，单一事实源）与计时钩子；
   `PiComposer.statsBar`（与 `hintLine` **同一行**：左状态条、右提示；窄屏只留状态条）；
   `chat_page._statsBar()`/`_openStatsPanel()`。新增 `usage_metrics_test.dart`（**36 断言**）⇒ 逻辑测试 **32 → 33 文件**。
5. **真机验证（FACT）**：历史会话（`hi`，128 条真实用量）状态条 `4 轮 · 52 步 · —` + `1.6M tok · 缓存命中 95.2%`，
   面板 总量 `1,621,621 tok` / 未缓存输入 `75,253` / 缓存读取 `1,489,536` / 输出 `56,832` / 费用 `$0.0499`（**算术自洽**）；
   实时会话（新建 + **1 次真实调用**）`1 轮 · 1 步 · 4 tok/s`，模型用时 `1 秒` / **TTFT `802 毫秒`** / TPS `4 tok/s` / 费用 `$0.0002`（自洽）；
   空会话为 `0 轮 · 0 步 · —` / `0 tok`（负例）；横屏三栏下状态条与提示**确证同一行**（dump bounds）。
6. **闸门**：`dart analyze` 0；逻辑测试 **33/33**；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.12/201，数据保留）。**花费：1 次真实调用 ≈ $0.0002**。
7. **未验证（如实）**：「步」的口径 = 助手消息数（模型推进次数），是否要与 pi TUI 更细的定义对齐未定；
   `tool_execution_start` 的配对率未统计（本次实时样本工具调用为 0，未覆盖）；手机窄屏只显示主串（未单独取手机截图）。
8. **设备还原（FACT）**：测试会话删除、搜索框清空、61 个本批临时文件清理、面板关闭。
"""
p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')
a = "## 时间线（倒序）\n"
if a in t:
    p.write_text(t.replace(a, a + tl, 1), encoding='utf-8')
    print('CHANGELOG 时间线已插入（四十五期）')
else:
    print('MISS CHANGELOG anchor')

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])
