import pathlib
PK = pathlib.Path(r'F:\workspace\pi-mobile\pipocket')

(PK / 'issues' / 'ISSUE-090.md').write_text("""# ISSUE-090 聊天页底栏「会话统计」状态条 + 点开统计面板（用户 2026-10-10 需求）

> **状态**：✅ **已交付 + 真机验证（2026-10-10，v1.2.12 / 201）**。
> **需求原文**（用户，附三张截图）：「聊天界面加入图中功能，点开统计数据如图，放在聊天输入框底部，
> 和『Enter发送 Shift+Enter换行……』那一行」。

## 1. 需求拆解（对齐后）

| # | 要求 | 实现 |
|---|---|---|
| 1 | 输入框底部、**与提示行同一行**显示状态条 | `PiComposer.statsBar`（左＝状态条，右＝原提示；窄屏只留状态条） |
| 2 | 状态条内容和截图一致 | 主串 `N 轮 · M 步 · K tok/s`；副串 `X tok · 缓存命中 Y%` |
| 3 | 点开显示统计面板 | 弹窗：上半「会话统计」（轮次·步数 / 工具调用 / 模型用时 / 工具调用用时 / TTFT / TPS），下半「Token 用量」（总量 / 缓存命中 / 未缓存输入 / 缓存读取 / 缓存写入 / 输出 / 费用） |

## 2. 数据口径（回源，FACT）

**全部客户端现算，零 token、零额外 RPC。** 口径回源随包资产 `dist/modes/interactive/components/footer.js`：
- 用量累加：assistant 消息 `message.usage`、toolResult `usage`、`usage`/`compaction`/`branch_summary` 条目的 `usage` 并入同一组 totals；
- **缓存命中率 = `cacheRead / (input + cacheRead + cacheWrite)`**（TUI 底栏取**最新一条**；本面板用**会话总计**，
  与需求截图自带算术一致：`401,350,400 / (1,296,748+401,350,400) = 99.7%`，且 `1,296,748 + 401,350,400 + 688,483 = 403,335,631`）；
- 时延类（模型用时 / TTFT / TPS）：pi **不在会话文件里记录时长** ⇒ 只能由 App **实时观测**：
  `message_start → 首个 text_delta` = TTFT；`message_start → message_end` = 本次模型用时；
  `tool_execution_start → tool_execution_end` = 工具用时（**该 start 事件此前被 App 忽略**，本次新增处理）。
  ⇒ 历史/导入会话没有时长样本，一律显示 `—`（**不猜、不编**）。

## 3. 落地（FACT）

| 文件 | 改动 |
|---|---|
| `app/lib/usage_metrics.dart`（新，纯 Dart） | `UsageTotals`/`addUsage`、`LiveStats`（含 `stripPrimary`/`stripSecondary`/`tps`）、`LiveStatsAccumulator`（时间由调用方传入 ⇒ 可测）、格式化 `fmtTokensCompact`/`fmtTokensFull`/`fmtDuration`/`fmtTtft`/`fmtTps` |
| `app/lib/chat_reducer.dart` | 新增 `usage` 累加器 + `liveStats`（轮/步/工具数**从渲染消息数出**，单一事实源避免双计）；`absorbMessage` 收 `usage`；实时计时钩子（`message_start`/首个 `text_delta`/`message_end`）；**新增 `tool_execution_start` 分支**与 `tool_execution_end` 配对计时；`reset()` 一并清统计 |
| `app/lib/ui/chat.dart` | `PiComposer` 增 `statsBar`：与 `hintLine` **同一行**（左状态条 / 右提示；`dense` 时只留状态条） |
| `app/lib/chat_page.dart` | `_statsBar()`（可点芯片，图标 `insights_outlined`）+ `_openStatsPanel()`（面板，含「时长类指标只统计实时观测」的说明） |
| `app/test/logic/usage_metrics_test.dart`（新） | **36 条**断言：截图两处算术恒等式、累加/缺字段容错、TTFT 取平均、TPS=输出÷模型用时、工具用时独立、缺样本一律 `—`、各格式化边界（`403M`/`403,335,631`/`80 分 21 秒`/`2.5 秒`/`292 tok/s`）、`reset()` |

**注意**：与既有 `session_stats.dart`（**扫描会话文件**得条数/费用）**职责不同**，故另建模块而非改动它（避免同名与职责混合）。

## 4. 真机验证（FACT）

| 场景 | 结果 | 证据 |
|---|---|---|
| 历史会话（`hi`，128 条，真实用量） | 状态条 `4 轮 · 52 步 · —` + `1.6M tok · 缓存命中 95.2%`；面板：总量 `1,621,621 tok`、未缓存输入 `75,253`、缓存读取 `1,489,536`、输出 `56,832`、费用 `$0.0499`（**算术自洽**：75,253+1,489,536+56,832=1,621,621） | `_scratch/stats-ui-2026-10-10/a_strip_history.png` / `b_panel_history.png` |
| 实时会话（新建 + **1 次真实调用** `reply with exactly STATSOK`） | 状态条 `1 轮 · 1 步 · 4 tok/s` + `1.8k tok · 缓存命中 93.3%`；面板：模型用时 `1 秒`、**TTFT `802 毫秒`**、TPS `4 tok/s`、总量 `1,786 tok`、输出 `3 tok`、费用 `$0.0002`（**算术自洽**） | `c_strip_live.png` / `d_panel_live.png` |
| 空会话（负例） | 状态条 `0 轮 · 0 步 · —` / `0 tok · 缓存命中 —`；面板全 `0`/`—` | 脚本 `verify-live.ps1` 输出 |
| 版式 | 横屏三栏（会话｜聊天｜引擎）下状态条与提示**同一行**：状态条 `[933,2036][1513,2086]`、提示 `[1533,2041][2398,2081]` | dump 实测 bounds |

## 5. 闸门与花费

`dart analyze` 0；逻辑测试 **32 → 33 文件**（新增 `usage_metrics_test`，36 断言）；单包构建；
产物 `pipocket-v1.2.12-arm64-release.apk` 72,292,054 B sha256 `87F9375B…8A78`（双次哈希 + `zipfile.testzip()`）；
平板覆盖安装 `Success`（1.2.12/201）。**真实调用 1 次 ≈ $0.0002**。

## 6. 未验证 / 残余（如实）

- **UNKNOWN**：「步」的口径取了「助手消息数」（= 模型推进次数）；若用户期望的是 pi TUI 那种更细的步定义，需再对齐（当前口径在文档与面板里都写明）。
- **UNKNOWN**：`tool_execution_start` 的全量配对率未统计（若某些工具不发 start，则该次工具用时不计入 ⇒ 偏小）；本次实时样本工具调用 0 次，未覆盖。
- 历史/导入会话的时延类指标**永远为 `—`**（pi 不落时长）——这是数据源限制，非缺陷。
- 手机窄屏只显示主串（副串进入面板）——依据是版面宽度，未单独取手机截图（平板横/竖已验证）。
""", encoding='utf-8')

(PK / 'releases' / 'VERSIONS-v1.2.12.md').write_text("""# PiPocket 交付版本清单 — v1.2.12 (201)

> 唯一入库的交付记录（`releases/*.apk` 被 `.gitignore` 排除）。生成：2026-10-10 04:0x。
> 本批 = **ISSUE-090 聊天页底栏「会话统计」状态条 + 统计面板**（用户需求，附三张截图）。

## 1. 版本与产物

| 项 | 值 |
|---|---|
| versionName / versionCode | **1.2.12 / 201** |
| 包名 / 应用标签 | `com.pipocket.pipoc` / **PiPocket** |
| 产物 | `releases/pipocket-v1.2.12-arm64-release.apk` |
| 体积 | **72,292,054 B** |
| sha256 | `87F9375BCA9987E09627E261828A488A8871E6DD97522AFA3831BE6B43E58A78` |
| 上一版（交付） | v1.2.11 72,281,410 B sha256 `D39FDF5D…25F2` ⇒ **不同**（+10,644 B） |
| 装机 | **平板** `02888C1205441540` 覆盖安装 `Success`（1.2.12/201，数据保留） |

## 2. 变更

1. **底栏状态条**（与「Enter 发送 · Shift+Enter 换行…」**同一行**）：左＝`N 轮 · M 步 · K tok/s`，副串 `X tok · 缓存命中 Y%`；点击开面板。
2. **统计面板**：上半「会话统计」（轮次·步数 / 工具调用 / 模型用时 / 工具调用用时 / 首 token 平均 TTFT / 输出速度 TPS），
   下半「Token 用量」（总量 / 缓存命中 / 未缓存输入 / 缓存读取 / 缓存写入 / 输出 / 费用）。
3. **口径与 pi TUI 一致**（回源 `dist/modes/interactive/components/footer.js`）：用量按 `usage` 累加；
   缓存命中率 = `cacheRead/(input+cacheRead+cacheWrite)`。**时延类只能实时观测**（pi 不落时长）⇒ 历史/导入会话显示 `—`。
4. 新增 `tool_execution_start` 事件处理（此前完全忽略）⇒ 工具调用用时可测。
5. 纯逻辑模块 `app/lib/usage_metrics.dart`（与既有 `session_stats.dart` **职责不同**：后者扫会话文件得条数/费用）；
   新增 `usage_metrics_test.dart`（**36 断言**，含需求截图自带的两处算术恒等式）。

## 3. 闸门（全绿）

```
dart analyze        → No issues found!                                 ✅
逻辑测试            → 33/33 文件全绿（新增 usage_metrics_test，36 断言）✅
构建                → 单包 √ Built build\\app\\outputs\\flutter-apk\\app-release.apk (68.9MB) ✅
产物复核            → 双次读取 sha256 一致 + zipfile.testzip() 通过（440 条目）✅（AGENTS §5.2）
装机                → 平板 Success；versionName=1.2.12 / versionCode=201 ✅
真机（历史会话）    → `4 轮 · 52 步 · —` + `1.6M tok · 缓存命中 95.2%`；面板 1,621,621 tok（算术自洽）✅
真机（实时会话）    → `1 轮 · 1 步 · 4 tok/s`；模型用时 1 秒 / **TTFT 802 毫秒** / TPS 4 tok/s ✅
```

## 4. 花费

**真实调用 1 次**（`reply with exactly STATSOK`，新会话）⇒ 面板显示 **`$0.0002`**。

## 5. 遗留（如实）

① 「步」口径 = 助手消息数（模型推进次数），若需 pi TUI 的更细定义要再对齐；
② `tool_execution_start` 配对率未统计（若个别工具不发 start，该次工具用时偏小）——本次实时样本工具调用为 0，未覆盖；
③ 历史/导入会话的时延类指标恒为 `—`（数据源限制）；
④ 手机窄屏只显示主串（未单独取手机截图验证）。

## 6. 证据

- ISSUE-090（需求拆解 / 口径 / 落地 / 真机 / 残余）
- `_scratch/stats-ui-2026-10-10/`：历史会话与实时会话的状态条与面板截图、验证与清理脚本
- 源码：`app/lib/usage_metrics.dart`、`app/lib/chat_reducer.dart`、`app/lib/ui/chat.dart`、`app/lib/chat_page.dart`、`app/test/logic/usage_metrics_test.dart`
""", encoding='utf-8')

with (PK / 'docs' / 'progress.md').open('a', encoding='utf-8') as f:
    f.write("""

---

## phase-129（2026-10-10）— ISSUE-090 会话统计状态条 + 统计面板（v1.2.12 / 201）

- **需求**（用户附三张截图）：聊天输入框底部、与「Enter 发送 …」**同一行**加状态条，点开显示会话统计面板。
- **口径**（回源 `dist/modes/interactive/components/footer.js`）：用量按 `usage` 累加；缓存命中 = `cacheRead/(input+cacheRead+cacheWrite)`；
  时延类（模型用时/TTFT/TPS）**只能实时观测**（pi 不落时长）⇒ 历史会话显 `—`。需求截图自带算术已核：
  `1,296,748+401,350,400+688,483 = 403,335,631`、`401,350,400/402,647,148 = 99.7%`。
- **实现**：新纯模块 `usage_metrics.dart`（36 断言）；`chat_reducer` 加 `usage`/`liveStats` + 计时钩子 +
  **新增 `tool_execution_start` 处理**；`PiComposer.statsBar`（与 hintLine 同行）；`chat_page._statsBar()/_openStatsPanel()`。
- **真机（FACT）**：历史会话 `4 轮 · 52 步 · —` + `1.6M tok · 缓存命中 95.2%`，面板 1,621,621 tok 算术自洽；
  实时会话（1 次真实调用）`1 轮 · 1 步 · 4 tok/s`，模型用时 1 秒 / TTFT 802 毫秒 / TPS 4 tok/s；空会话全 0/—。
- 闸门：analyze 0；逻辑测试 32 → **33 文件**；单包构建；产物 72,292,054 B sha256 `87F9375B…8A78`（双次哈希 + zip）；平板装机 1.2.12。
- 花费：**1 次真实调用 ≈ $0.0002**（面板自证）。
- 设备还原：测试会话删除、搜索框清空、61 个临时文件清理。
- 交付记录 `releases/VERSIONS-v1.2.12.md`；证据 `_scratch/stats-ui-2026-10-10/`。
""")

with (PK / 'docs' / 'acceptance.md').open('a', encoding='utf-8') as f:
    f.write("""

## 31. ISSUE-090 会话统计状态条 + 面板（phase-129，2026-10-10，v1.2.12 / 201）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 与提示同行 | 状态条 `[933,2036][1513,2086]` 与提示 `[1533,2041][2398,2081]` 同行（dump 实测） | ✅ |
| 2 | 状态条格式 | `N 轮 · M 步 · K tok/s` + `X tok · 缓存命中 Y%`（缺项 `—`） | ✅ 真机两种会话 |
| 3 | 面板两段内容 | 会话统计（6 项）+ Token 用量（6–7 项）与截图一致 | ✅ 截图 |
| 4 | 口径正确 | 需求截图两处算术恒等式独立成立；缓存命中率公式回源 TUI | ✅ 36 断言 |
| 5 | 缺数据不猜 | 历史/导入会话时延类全 `—`，并有面板说明 | ✅ |
| 6 | 闸门 | analyze 0 / 逻辑测试 **33/33** / 单包构建 / 产物双次哈希 + zip / 装机 1.2.12 | ✅ |
| — | **未验证（不计 PASS）** | 「步」口径是否与 pi TUI 完全一致；`tool_execution_start` 配对率；手机窄屏截图 | ⚠️ |
""")

# INDEX 行
p = PK / 'issues' / 'INDEX.md'
t = p.read_text(encoding='utf-8')
row = ("| ISSUE-090 | 聊天页底栏「会话统计」状态条 + 统计面板（新建，2026-10-10，**用户需求**，附三张截图） | "
       "✅ **已交付 + 真机验证（2026-10-10，v1.2.12/201）**。需求：输入框底部与「Enter 发送…」**同一行**放状态条，点开显示统计面板。"
       "**口径回源** pi TUI（`footer.js`）：用量按 `usage` 累加、缓存命中 = `cacheRead/(input+cacheRead+cacheWrite)`；"
       "时延类只能**实时观测**（pi 不落时长）⇒ 历史/导入会话显 `—`（不猜）。需求截图自带算术已独立复核："
       "`1,296,748+401,350,400+688,483=403,335,631`、`401,350,400/402,647,148=99.7%`。"
       "**实现**：新纯模块 `usage_metrics.dart`（36 断言）+ `chat_reducer` 用量/计时（**新增 `tool_execution_start` 处理**）"
       "+ `PiComposer.statsBar`（与 hintLine 同行）+ `chat_page._statsBar()/_openStatsPanel()`。"
       "**真机**：历史会话 `4 轮 · 52 步 · —`/`1.6M tok · 缓存命中 95.2%`（面板 1,621,621 tok 自洽）；"
       "实时会话（1 次真实调用）`1 轮 · 1 步 · 4 tok/s`、模型用时 1 秒、TTFT 802 毫秒、TPS 4 tok/s；空会话全 0/—。"
       "**未验证**：「步」口径细节、`tool_execution_start` 配对率、手机窄屏截图。 |\n")
if 'ISSUE-090' not in t:
    t = t.replace('**明确不做**', row + '**明确不做**', 1)
    p.write_text(t, encoding='utf-8')
    print('INDEX +ISSUE-090')
else:
    print('INDEX 已有 ISSUE-090')

print('pipocket docs 已写')
