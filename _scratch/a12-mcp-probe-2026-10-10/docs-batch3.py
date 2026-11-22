import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
miss = []

def rep(fname, old, new):
    p = ROOT / fname
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((fname, old[:60].replace('\n', '\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

# ─────────── CHANGELOG ───────────
rep('CHANGELOG.md',
 "- **代码 HEAD = `309a4a8`**（2026-10-10：**A5 会话类 RPC 补成功位校验**（ISSUE-075 同族）+ A1 真机收尾）；\n  上一里程碑 = `a2d2a26`（F6 Pi Packages 选型 + 安全评估）、`a4bd3b8`（F5 输出侧图片渲染）、`dbf2e19`（F4 资源管理 UI）、`dbee316`（F3 会话命令面补齐）、",
 "- **代码 HEAD = `1c43d82`**（2026-10-10：**ISSUE-087 工具卡失败态徽标**（渲染层假成功）+ A12 残余/B11 引擎级验证）；\n  上一里程碑 = `309a4a8`（A5 会话类 RPC 成功位 + A1 真机收尾）、`a2d2a26`（F6 Pi Packages 选型 + 安全评估）、`a4bd3b8`（F5 输出侧图片渲染）、`dbf2e19`（F4 资源管理 UI）、")

rep('CHANGELOG.md',
 "  **当前交付产物 = v1.2.7 / 196**（**单包** `pipocket-v1.2.7-arm64-release.apk` · 72,280,498 B · sha256 `6CE5DA19…B839AE`，\n  见 [pipocket/releases/VERSIONS-v1.2.7.md](pipocket/releases/VERSIONS-v1.2.7.md)），\n  **构建于工作区状态 = `309a4a8` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）；\n  其后 `94045db`（A5/A1 文档回填 + 交付记录）**未触碰 `app/lib`** ⇒ 产物与代码里程碑一致。",
 "  **当前交付产物 = v1.2.8 / 197**（**单包** `pipocket-v1.2.8-arm64-release.apk` · 72,280,418 B · sha256 `8651422E…CD1B26`，\n  见 [pipocket/releases/VERSIONS-v1.2.8.md](pipocket/releases/VERSIONS-v1.2.8.md)），\n  **构建于工作区状态 = `1c43d82` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。")

rep('CHANGELOG.md',
 "- **口径区分**：phase/交付基线 = **phase-124 / v1.2.7 / 196**；**代码基线 = HEAD `309a4a8`**\n  （历史口径：phase-123 / v1.2.6 / 195 / `a2d2a26`；",
 "- **口径区分**：phase/交付基线 = **phase-125 / v1.2.8 / 197**；**代码基线 = HEAD `1c43d82`**\n  （历史口径：phase-124 / v1.2.7 / 196 / `309a4a8`；phase-123 / v1.2.6 / 195 / `a2d2a26`；")

rep('CHANGELOG.md',
 "## 版本总表（当前交付 = **v1.2.7 / 196**）",
 "## 版本总表（当前交付 = **v1.2.8 / 197**）")

rep('CHANGELOG.md',
 "产物体积（**当前版 = v1.2.7，单包**）：`pipocket-v1.2.7-arm64-release.apk` **72,280,498 B**（sha256 见",
 "产物体积（**当前版 = v1.2.8，单包**）：`pipocket-v1.2.8-arm64-release.apk` **72,280,418 B**（sha256 见")

rep('CHANGELOG.md', "`pipocket/releases/VERSIONS-v1.2.7.md`）；历史各版见", "`pipocket/releases/VERSIONS-v1.2.8.md`）；历史各版见")
rep('CHANGELOG.md', "（v1.2.6 为 72,280,350 B；", "（v1.2.7 为 72,280,498 B；v1.2.6 为 72,280,350 B；")

# 版本总表新增行
rep('CHANGELOG.md',
 "| **v1.2.7 / 196** | phase-124 | 2026-10-10 |",
 "| **v1.2.8 / 197** | phase-125 | 2026-10-10 | **ISSUE-087 工具卡失败态徽标**（渲染层假成功）+ **A12 残余/B11 引擎级验证**：`ChatBlock.isError` 一直被 reducer 正确记录，但 **UI 从不读它**（`_badge()` 硬编码成功分支、页面未传参）⇒ MCP `Tool … not found` 等失败回执全顶着绿色「执行成功 · 0.0s ✓」；修复 = `PiToolCallCard` 增 `isError`、失败分支在成功分支**之前**渲染 `执行失败 · <secs> ✗`（`t.errText`/`t.errBg`）、页面传 `isError: b.isError`、新增 `tool_error_badge_test`（11 条契约断言 ⇒ 逻辑测试 **30 → 31 文件**）。真机 A/B（同一 hidden 会话）：v1.2.7「执行成功 ✓」⇒ v1.2.8「**执行失败 ✗**」，direct 仍成功（无回归）。同批零成本验 **B11 进程级启停**（`direct` ⇒ initialize+list+call；`hidden` ⇒ 仅 initialize、调用 `not found`+`isError:true`）与**入参条**（真实 MCP 名 → `[MCP] × · ×` + `入参: {…}`）。闸门：analyze 0 / 31-31 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.8。交付记录 `pipocket/releases/VERSIONS-v1.2.8.md` |\n| **v1.2.7 / 196** | phase-124 | 2026-10-10 |")

# ─────────── TODO ───────────
rep('TODO.md', "> 当前交付 = **v1.2.7 / 196**（phase-124），逻辑测试基线 = **30/30 文件**，构建 = **单包**（不再带 `--flavor`）。",
 "> 当前交付 = **v1.2.8 / 197**（phase-125），逻辑测试基线 = **31/31 文件**，构建 = **单包**（不再带 `--flavor`）。")
rep('TODO.md', "3. **闸门全绿**：`dart analyze` 0；逻辑测试 **30/30**（当前基线）；", "3. **闸门全绿**：`dart analyze` 0；逻辑测试 **31/31**（当前基线）；")
rep('TODO.md', "4. 每版必跑：`dart analyze` + 逻辑测试（当前 30/30）+", "4. 每版必跑：`dart analyze` + 逻辑测试（当前 31/31）+")

rep('TODO.md',
 "- 残余：HTTP 新增与 OAuth 登录复制未真机验（离线无端点）；进程级「启停」首版用 `exposure=hidden` 表达\n  ⇒ 见下方 **B11**。",
 "- 残余：HTTP 新增与 OAuth 登录复制未真机验（离线无端点）；进程级「启停」首版用 `exposure=hidden` 表达\n  ⇒ 见下方 **B11**。\n- ✅ **进程级启停 + 入参条已验（2026-10-10，v1.2.8 同批，零成本）**：用**设备本地 stdio MCP 服务器**（临时 agent 目录，**不碰用户 MCP 配置**）\n  + 假 key mock 驱动真实工具调用 ⇒ `exposure=direct` 走完 `initialize → notifications/initialized → tools/list → tools/call`（回执 `MCPMOCK:A12PROBE`）；\n  `exposure=hidden` 仅 `initialize`、**不再 list/call**，模型调用得到 `Tool … not found` + `isError:true` ⇒ **启停语义 = 从模型可见面移除（不是杀进程）**；\n  真实工具名在 App 里渲染 `⚡ [MCP] mcpmock · echo_text` + `入参: { \"text\": \"A12PROBE\" }`。证据 `_scratch/a12-mcp-probe-2026-10-10/`。\n  顺带挖出并修复 **ISSUE-087**（失败回执顶着绿色「执行成功」，见下）。")

rep('TODO.md',
 "- **B11 MCP 首版三项未验证（ISSUE-080 残余）**：① HTTP 服务器新增（真机未验，离线无可用端点）；\n  ② OAuth 登录「复制 URL + pi 尝试拉起浏览器」真机未验（需真实 OAuth MCP）；\n  ③ 进程级「启停」（首版以 `exposure=hidden` 表达；未接 pi 的 `/mcp` enable/disable 通道）。\n  做什么=接入真实 MCP 端点后逐项复测；验收=三项各有真机证据或明确放弃；阻塞=无可用端点/账号。",
 "- **B11 MCP 首版三项未验证（ISSUE-080 残余）**：① HTTP 服务器新增（真机未验，离线无可用端点）；\n  ② OAuth 登录「复制 URL + pi 尝试拉起浏览器」真机未验（需真实 OAuth MCP）；\n  ③ ~~进程级「启停」~~ ⇒ ✅ **已验（2026-10-10，v1.2.8；见 §A12 上方条目）**：`exposure` 语义 = 从模型可见面移除。\n  剩余：① ②（都需真实端点）——做什么=接入真实 MCP 端点后复测；验收=各有真机证据或明确放弃；阻塞=无可用端点/账号。")

# ─────────── PROJECT / MEMORY / RESEARCH / TROUBLESHOOTING ───────────
rep('PROJECT.md',
 "- 当前交付 **v1.2.7 / 196**（phase-124，2026-10-10；**A5 会话类 RPC 成功位校验**——消五类假成功，ISSUE-075 同族；\n  上一版 v1.2.6 / 195 = F6 Pi Packages 选型 + 安全评估；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.7.md](pipocket/releases/VERSIONS-v1.2.7.md)）",
 "- 当前交付 **v1.2.8 / 197**（phase-125，2026-10-10；**ISSUE-087 工具卡失败态徽标**——渲染层假成功；\n  上一版 v1.2.7 / 196 = A5 会话类 RPC 成功位校验；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.8.md](pipocket/releases/VERSIONS-v1.2.8.md)）")
rep('PROJECT.md',
 "- 代码基线 = HEAD `309a4a8`（2026-10-10：**A5 会话类 RPC 成功位校验** + 升版 v1.2.7/196）；此前 `a2d2a26`（F6 选型+安全评估）、",
 "- 代码基线 = HEAD `1c43d82`（2026-10-10：**ISSUE-087 工具卡失败态徽标** + 升版 v1.2.8/197）；此前 `309a4a8`（A5 会话类 RPC 成功位）、`a2d2a26`（F6 选型+安全评估）、")
rep('PROJECT.md', "**v1.2.7/196 构建于 `309a4a8` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；",
 "**v1.2.8/197 构建于 `1c43d82` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；")
rep('PROJECT.md',
 "→「v1.2.5 / 194」→「v1.2.6 / 195」→ 现「**v1.2.7 / 196**」；代码基线「HEAD `f5133a4`」→「`8b06297`」→「`50ee57b`」→「`4f5290d`」→「`dbee316`」→「`dbf2e19`」→「`a4bd3b8`」→「`a2d2a26`」→ 现「**`309a4a8`**」（依据",
 "→「v1.2.5 / 194」→「v1.2.6 / 195」→「v1.2.7 / 196」→ 现「**v1.2.8 / 197**」；代码基线「HEAD `f5133a4`」→「`8b06297`」→「`50ee57b`」→「`4f5290d`」→「`dbee316`」→「`dbf2e19`」→「`a4bd3b8`」→「`a2d2a26`」→「`309a4a8`」→ 现「**`1c43d82`**」（依据")
rep('PROJECT.md',
 "- 交付装机（2026-10-10 **v1.2.7/196** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.7/196** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；",
 "- 交付装机（2026-10-10 **v1.2.8/197** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.8/197** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；")
rep('PROJECT.md',
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/a5-verify-2026-10-10/README.md`；\n  上一版平板装机 v1.2.6/195 的取证见 `_scratch/f6-verify-2026-10-09/README.md`）",
 "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/a12-mcp-probe-2026-10-10/README.md`；\n  上一版平板装机 v1.2.7/196 的取证见 `_scratch/a5-verify-2026-10-10/README.md`）")
rep('PROJECT.md', "- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **30/30**）", "- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **31/31**）")

rep('MEMORY.md',
 "- 当前交付 **v1.2.7 / 196**（phase-124，2026-10-10，**A5 会话类 RPC 成功位校验**——消五类假成功，ISSUE-075 同族；",
 "- 当前交付 **v1.2.8 / 197**（phase-125，2026-10-10，**ISSUE-087 工具卡失败态徽标**——渲染层假成功；")
rep('MEMORY.md', "  上一版 v1.2.6 / 195 = F6 Pi Packages 选型 + 安全评估；v1.2.3/192 为中间构建已删除）；",
 "  上一版 v1.2.7 / 196 = A5 会话类 RPC 成功位校验；v1.2.3/192 为中间构建已删除）；")
rep('MEMORY.md', "→「v1.2.5 / 194」→「v1.2.6 / 195」→ 现「**v1.2.7 / 196**」（v1.2.3/192 为中间构建，依据",
 "→「v1.2.5 / 194」→「v1.2.6 / 195」→「v1.2.7 / 196」→ 现「**v1.2.8 / 197**」（v1.2.3/192 为中间构建，依据")
rep('MEMORY.md', "**当前三处一致 = v1.2.7 / 196，无漂移（2026-10-10 A5 实测：", "**当前三处一致 = v1.2.8 / 197，无漂移（2026-10-10 ISSUE-087 实测：")

rep('RESEARCH.md', "> 当前交付 **v1.2.7 / 196**（**单包**；", "> 当前交付 **v1.2.8 / 197**（**单包**；")
rep('TROUBLESHOOTING.md',
 "- `pwsh tools\\run-logic-tests.ps1` 输出 **`逻辑测试：30/30 全部通过`** 且 `exit=0`（2026-10-09 F4 本轮实跑；历史基线 29/29",
 "- `pwsh tools\\run-logic-tests.ps1` 输出 **`逻辑测试：31/31 全部通过`** 且 `exit=0`（2026-10-10 ISSUE-087 本轮实跑；历史基线 30/30、29/29")
rep('LESSONS.md', "由 `tools/run-logic-tests.ps1` 统一跑（基线 **30/30 文",
 "由 `tools/run-logic-tests.ps1` 统一跑（基线 **31/31 文")

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])
