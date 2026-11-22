import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')

tl = """
### 2026-10-10（四十期）— **ISSUE-087 工具卡失败态徽标**（渲染层假成功）+ **A12 残余/B11 引擎级验证**（v1.2.8 / 197）

**用户指令**：「按顺序继续」（承接 ①真机复验项 → ②未闭环小项）。本轮做 **② 未闭环小项**：A12 残余 + B11。

1. **方法（零成本，L36 再复用）**：用**设备本地 stdio MCP 服务器**（`server.mjs`，只暴露 `echo_text`）+ 假 key mock
   **驱动真实工具调用**；MCP 配置写在**临时 agent 目录**的 `mcp.json`（**不碰用户的 MCP 配置**），
   再用 F3 的 `/import` 把 pi 产出的**真实会话文件**回放到 App 里看渲染。
2. **引擎级结论（FACT）**：`exposure=direct` ⇒ pi 走完 `initialize → notifications/initialized → tools/list → tools/call`
   （回执 `MCPMOCK:A12PROBE`）；`exposure=hidden` ⇒ 仅 `initialize`、**不再 list/call**，模型调用得到
   `Tool mcp__mcpmock__echo_text not found` + `isError:true`。
   ⇒ **B11「进程级启停」语义坐实**：`hidden` = 从**模型可见面**移除（不是杀进程）⇒ ISSUE-080 该条残余关闭。
3. **App 侧（FACT）**：真实工具名 `mcp__mcpmock__echo_text` 渲染为 `⚡ [MCP] mcpmock · echo_text`
   + **`入参: { "text": "A12PROBE" }`** + 回执正文 ⇒ A13 的 MCP 可读名与**入参条**在真实 MCP 调用下工作正常。
4. **顺带挖出真缺陷 ISSUE-087（FACT）**：那份 `isError:true` 的会话，卡片徽标却是绿色「执行成功 · 0.0s ✓」——
   `ChatReducer` 一直正确记录 `ChatBlock.isError`（历史 + 实时两条路径都有断言），**但 UI 从不读它**：
   `ui/chat.dart` 的 `_badge()` 只有 `aborted`/`running`/**硬编码成功**三分支，`chat_page.dart` 也没把 `isError` 传给卡片。
   ⇒ 失败回执（MCP `not found`、bash 非零退出……）**输出写错误、徽标说成功**（与 A5 同源，但发生在**渲染层**）。
   **修复**：`PiToolCallCard` 增 `isError`，失败分支在成功分支**之前**渲染 `执行失败 · <secs> ✗`（`t.errText`/`t.errBg`）；
   页面传 `isError: b.isError`；新增 `tool_error_badge_test.dart`（**11 条**源码契约断言）⇒ 逻辑测试 **30 → 31 文件**。
5. **真机 A/B（FACT，同一份 hidden 会话）**：**v1.2.7 显示「执行成功 ✓」⇒ v1.2.8 显示「执行失败 ✗」**；
   direct 会话在 v1.2.8 仍显示「执行成功 ✓」（**无回归**）。
6. **闸门**：`dart analyze` 0；逻辑测试 **31/31 文件**；**单包**构建；**产物复核按 AGENTS §5.2**
   （双次读取 sha256 一致 + `zipfile.testzip()` 通过，440 条目）；平板覆盖安装 `Success`（1.2.8/197，数据保留）。
7. **设备还原（FACT）**：4 个探针会话删除（用户会话逐条仍在）、`/sdcard` fixture 删除、mock 进程 kill（复检无 libnode 残留）、
   本轮临时件清理、工作区 `/cd` 切回。
8. **未验证（如实）**：其它失败形态（bash 非零退出 / `read` 不存在文件 / 编辑冲突）**未逐一取样本**（同一 `isError` 通路，属推断同径）；
   折叠态摘要行对失败输出仍按普通文本渲染（是否加错误色**未拍板**）；A12 的 **HTTP 新增**与 **OAuth 登录复制**仍无端点未验；
   「App 实时发起 MCP 调用」完整链路未取真机证据（本轮走导入回放）。
9. **工程纪律教训**：本轮两次因 **PowerShell 引号/续行解析** 让整批文档替换静默失败
   （v1.2.7 的版本表行与 TODO 当前交付行**当时没写进去**，直到本轮复扫才发现）⇒ **文档批量替换一律用 Python 并打印命中/未命中**，
   收尾复扫不能只看“脚本没报错”。已补写并留下痕迹（见下文 L37）。
"""

p = ROOT / 'CHANGELOG.md'
t = p.read_text(encoding='utf-8')
anchor = "## 时间线（倒序）\n"
if anchor in t:
    t = t.replace(anchor, anchor + tl, 1)
    p.write_text(t, encoding='utf-8')
    print('CHANGELOG 时间线已插入')
else:
    print('MISS CHANGELOG anchor')

# LESSONS L37 + 索引
p2 = ROOT / 'LESSONS.md'
t2 = p2.read_text(encoding='utf-8')
idx = "| L36 | 零成本拿「真实产物」：假 key + 本地 mock **驱动工具调用**（不只是回文本），再用 App 自身能力回放做 A/B |"
row = idx + "\n| L37 | 批量改文档别用 PowerShell 引号拼串（解析失败会**静默少改**）；`dart analyze` 通过 ≠ UI 读了这个字段（假成功可能在渲染层） |"
if 'L37' in t2:
    print('LESSONS 索引已有 L37')
elif idx in t2:
    t2 = t2.replace(idx, row, 1)
    print('LESSONS 索引已加 L37')
else:
    print('MISS LESSONS 索引')

section = """

---

## L37 两件事：批量文档替换的静默失败 + 「数据层修好了，渲染层还可能在撒谎」（2026-10-10，v1.2.8）

### 一、批量改文档：别用 PowerShell 拼引号，失败是**静默**的

- **发生了什么（FACT）**：v1.2.7 那轮，「版本总表新增行 + TODO 当前交付行」等 3 处改动写成了一条 PowerShell 数组脚本；
  该命令**整体解析失败**（`ParserError: Missing expression after ','`，中文字符串 + 反引号 + 多行续写混在一起），
  但我当时只看到后面 Python 批次「applied = 18/18」，就以为全改完了。
  ⇒ 直到下一轮**全量复扫**才发现：CHANGELOG 版本表**缺 v1.2.7 行**、TODO 的「当前交付」还停在 v1.2.6。
- **为什么危险**：这属于「口径漂移」家族的**新变体** —— 之前是「改了但漏改某份文档」，这次是「**脚本没跑，却以为跑了**」；
  `AGENTS.md` §5.5 的复扫判据（0 残留）**恰好抓到了它**，但代价是晚了一轮。
- **Rule**：
  ① 文档批量替换**一律用 Python 脚本**（`read_text/write_text` + 逐条 `if old not in t: miss.append(...)`），
     结尾必须打印 `applied = N/M` 与逐条 `MISS`；
  ② **PowerShell 只用于调用脚本与设备命令**，不用于拼多行中文字符串；
  ③ 命令报错（含 ParserError）后，**不得**把同一批次的其它命令的成功输出当作「这批都成了」；
  ④ 收尾复扫要**逐条 grep 当前值**（不是看脚本退出码）。

### 二、假成功有两层：数据层修完，**渲染层**可能还留着一套

- **FACT（ISSUE-087）**：A5 那轮刚在**数据层**把「RPC 失败当成功」修掉（`_ensureRpcOk`）；
  本轮 MCP 探针又发现：`ChatReducer` 一直正确记录 `ChatBlock.isError`，**但 UI 从不读它** ——
  `ui/chat.dart` 的 `_badge()` 硬编码绿色「执行成功 · 0.0s ✓」，于是失败回执**输出写错误、徽标说成功**。
- **为什么难发现**：`dart analyze` 全绿、逻辑测试全绿（字段确实被赋值，单测断言的就是赋值），
  **没有任何静态闸门会发现「赋值了但没人用」**。
- **Rule**：
  ① 修「假成功/静默失败」类缺陷时，**数据层与渲染层分开点验**：数据层过 → 还要问「UI 有没有真的读这个字段」；
  ② 新增布尔状态位（`isError`/`stale`/`degraded`…）时，**必须同时有渲染断言**（本项目用源码契约测试挡回归：断言组件读该字段、且分支顺序正确）；
  ③ 真机验证要**故意制造失败样本**（本轮：`exposure=hidden` 让工具 `not found`）—— 只跑成功路径的「验页」发现不了这类缺陷。
"""
if '## L37' not in t2:
    t2 = t2 + section
    print('LESSONS 正文已加 L37')
p2.write_text(t2, encoding='utf-8')
