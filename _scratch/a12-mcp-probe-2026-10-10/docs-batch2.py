import pathlib
PK = pathlib.Path(r'F:\workspace\pi-mobile\pipocket')

with (PK / 'docs' / 'progress.md').open('a', encoding='utf-8') as f:
    f.write("""

---

## phase-125（2026-10-10）— ISSUE-087 工具卡失败态徽标（+ A12 残余/B11 引擎级验证；v1.2.8 / 197）

- **方法（零成本，L36 再复用）**：设备本地 **stdio MCP 服务器**（`server.mjs`，只暴露 `echo_text`）+ 假 key mock 驱动工具调用；
  配置写在**临时 agent 目录**的 `mcp.json`（**不碰用户 MCP 配置**），再用 F3 的 `/import` 把真实会话回放到 App。
- **引擎级结论（FACT）**：`exposure=direct` ⇒ pi 走完 `initialize → notifications/initialized → tools/list → tools/call`（回执 `MCPMOCK:A12PROBE`）；
  `exposure=hidden` ⇒ 仅 `initialize`，**不再 list/call**，模型调用得到 `Tool … not found` + `isError:true`
  ⇒ **B11「进程级启停」语义坐实**（hidden = 从模型可见面移除，不是杀进程）⇒ ISSUE-080 该条残余关闭。
- **App 侧（FACT）**：真实工具名 `mcp__mcpmock__echo_text` 渲染为 `⚡ [MCP] mcpmock · echo_text` + **`入参: { "text": "A12PROBE" }`**。
- **顺带挖出真缺陷 ISSUE-087（FACT）**：那份 `isError:true` 的会话卡片徽标却是绿色「执行成功 · 0.0s ✓」——
  `ChatBlock.isError` 被 reducer 正确记录，但 **UI 从不读它**（`ui/chat.dart` 的 `_badge()` 硬编码成功分支、`chat_page.dart` 未传参）。
  修复：`PiToolCallCard` 增 `isError`，失败分支在成功分支前渲染 `执行失败 · <secs> ✗`（`t.errText`/`t.errBg`）；页面传 `isError: b.isError`；
  新增 `tool_error_badge_test.dart`（11 条契约断言）⇒ 逻辑测试 **30 → 31 文件**。
- **真机 A/B（FACT）**：同一 hidden 会话 v1.2.7 显示「执行成功 ✓」⇒ v1.2.8 显示「**执行失败 ✗**」；direct 会话仍「执行成功 ✓」（无回归）。
- 闸门：analyze 0；逻辑测试 31/31；单包构建；产物 72,280,418 B sha256 `8651422E…CD1B26`（双次哈希 + zip 校验）；平板装机 1.2.8。
- 设备还原：4 个探针会话删除（用户会话仍在）、`/sdcard` fixture 删除、mock kill、临时件清理、工作区切回。
- 交付记录 `releases/VERSIONS-v1.2.8.md`；证据 `_scratch/a12-mcp-probe-2026-10-10/`。
""")

with (PK / 'docs' / 'acceptance.md').open('a', encoding='utf-8') as f:
    f.write("""

## 27. ISSUE-087 工具卡失败态徽标（phase-125，2026-10-10，v1.2.8 / 197）

> 发现方式：A12/B11 MCP 探针顺带挖出（`isError:true` 的回执顶着绿色「执行成功」）。同批完成 A12 残余/B11 的引擎级验证。

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 失败分支存在且顺序正确 | `_badge()` 读 `widget.isError`，失败分支在成功字面量**之前**，用 `t.errBg`/`t.errText`，文案含「执行失败」 | ✅ 11 条契约断言 |
| 2 | 页面接线 | `chat_page.dart` 传 `isError: b.isError` | ✅ 契约断言 |
| 3 | 真机 A/B | 同一 hidden 会话：v1.2.7「执行成功 ✓」⇒ v1.2.8「**执行失败 ✗**」 | ✅ `_scratch/a12-mcp-probe-2026-10-10/b_*.png` / `c_*.png` |
| 4 | 无回归 | direct 会话在 v1.2.8 仍「执行成功 ✓」 | ✅ `d_after_v128_direct_ok.png` |
| 5 | 闸门 | analyze 0 / 逻辑测试 **31/31** / 单包构建 / 产物双次哈希 + zip / 装机 1.2.8 | ✅ |
| 6 | MCP 启停语义（同批） | `direct` ⇒ list+call；`hidden` ⇒ 仅 initialize、调用 `not found` | ✅ 引擎日志 + 会话文件 |
| 7 | 入参条（同批） | 真实 MCP 名渲染 `[MCP] mcpmock · echo_text` + `入参: {…}` | ✅ `a_mcp_card_direct.png` |
| — | **未验证（不计 PASS）** | 其它失败形态（bash 非零退出等）未逐例取样；折叠摘要行未加错误色（未拍板）；HTTP 新增/OAuth 复制无端点未验 | ⚠️ |
""")

print('progress/acceptance 已追加')
