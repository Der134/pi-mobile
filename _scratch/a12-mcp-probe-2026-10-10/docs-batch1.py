import pathlib

ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
PK = ROOT / 'pipocket'
miss = []

def rep(path, old, new):
    p = pathlib.Path(path)
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((str(p.relative_to(ROOT)), old[:60].replace('\n', '\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

def append(path, text):
    p = pathlib.Path(path)
    with p.open('a', encoding='utf-8') as f:
        f.write(text)

# ─────────── ISSUE-087（新缺陷 + 修复） ───────────
(ROOT / 'pipocket' / 'issues' / 'ISSUE-087.md').write_text("""# ISSUE-087 工具卡把**失败回执**渲染成绿色「执行成功」（渲染层假成功）

> **状态**：✅ **已修复 + 真机 A/B 验证（2026-10-10，v1.2.8 / 197；代码 HEAD `8651422E` 之前的工作区同一份 `app/lib`）**。
> **发现方式**：A12/B11 MCP 探针顺带挖出（`_scratch/a12-mcp-probe-2026-10-10/`）——`exposure=hidden` 下模型调用 MCP 工具得到
> `Tool mcp__mcpmock__echo_text not found`（`isError:true`），但卡片徽标显示绿色「执行成功 · 0.0s ✓」。

## 1. 缺陷（FACT）

- `ChatReducer` **一直正确**记录失败位：历史路径 `isError: (m['isError'] as bool?) ?? false`（`chat_reducer.dart:260`）、
  实时路径 `isError: (e['isError'] as bool?) ?? false`（`:477`），并写进 `ChatBlock.isError`（`:87`）。
- **但 UI 从不读它**：`ui/chat.dart` 的 `_badge()` 只有 `aborted` / `running` / **硬编码成功**三个分支
  （`label: widget.dense ? '$secs ✓' : '执行成功 · $secs ✓', fg: t.ok, bg: t.okSoft`）；
  `chat_page.dart` 的块分派也没把 `isError` 传给 `PiToolCallCard`（构造参数里根本没有它）。

⇒ 任何失败的工具回执（MCP `not found`、bash 非零退出、`read` 不存在的文件……）都顶着**绿色成功徽标**。

## 2. 影响

与 A5（ISSUE-075 同族）**同源但不同层**：A5 修的是数据层「把失败当成功」，本项修的是**渲染层**同一类谎报。
用户视角更坏：**输出内容写着错误、徽标却是成功**，两者矛盾。

## 3. 修复（FACT）

| 文件 | 改动 |
|---|---|
| `app/lib/ui/chat.dart` | `PiToolCallCard` 增 `final bool isError`（默认 `false`）；`_badge()` 在 `running` 之后、**成功分支之前**插入失败分支：`执行失败 · <secs> ✗`（`t.errText` / `t.errBg`；密集态 `$secs ✗`） |
| `app/lib/chat_page.dart` | 块分派传 `isError: b.isError` |
| `app/test/logic/tool_error_badge_test.dart`（新） | **11 条源码契约断言**：数据层两条路径记 `isError`、组件有 `isError` 参数与字段、`_badge` 读 `widget.isError` 且**失败分支在成功分支之前**、失败态用错误底色、成功徽标保留、页面确实传参 |

## 4. 真机 A/B（FACT，同两份真实会话文件，仅版本不同）

| 版本 | 会话 | 卡片徽标 | 截图 |
|---|---|---|---|
| v1.2.7 / 196 | hidden（`isError:true`） | ⛔ **执行成功 · 0.0s ✓**（错） | `_scratch/a12-mcp-probe-2026-10-10/b_mcp_card_hidden_error.png` |
| v1.2.8 / 197 | 同一 hidden 会话 | ✅ **执行失败 · 0.0s ✗** | `…/c_after_v128_hidden_failed.png` |
| v1.2.8 / 197 | direct（`isError:false`） | ✅ 执行成功 · 0.0s ✓（**无回归**） | `…/d_after_v128_direct_ok.png` |

## 5. 闸门

`dart analyze` 0；逻辑测试 **31/31 文件**（30 → 31）；单包构建；产物
`pipocket-v1.2.8-arm64-release.apk` 72,280,418 B sha256 `8651422E06D4F025D5A903B60D667B45C34AA85B65CF445580C5D6DD2DCD1B26`
（双次读取一致 + `zipfile.testzip()` 通过 ⇒ AGENTS §5.2）；平板覆盖安装 `Success`（1.2.8/197）。

## 6. 未验证 / 残余（如实）

- **UNKNOWN**：其它失败形态（bash 非零退出 / `read` 不存在文件 / 编辑冲突）在真机上的徽标**未逐一取样本**；
  本次只用 MCP `not found` 一例（同一 `isError` 通路 ⇒ **INFERENCE**：同源同径，但未逐例实测）。
- **UNKNOWN**：折叠态摘要行（`_resultPreview`）对失败输出仍按普通文本渲染（未加错误色）—— 是否要区分，**未拍板**。
""", encoding='utf-8')

# ─────────── ISSUE-080：A12 残余更新 ───────────
append(PK / 'issues' / 'ISSUE-080.md', """

---

## A12 残余收尾进展（2026-10-10，v1.2.8 / 197）

**已验（FACT，设备本地 stdio MCP 服务器 + 假 key mock，零成本；证据 `_scratch/a12-mcp-probe-2026-10-10/`）**：

- **进程级「启停」的语义已坐实**（原 B11 问题）：App 的暴露开关即服务器条目的 `exposure`，pi 侧语义实测为
  - `direct`：`initialize → notifications/initialized → tools/list → tools/call`（工具真的被调用，回执 `MCPMOCK:A12PROBE`）；
  - `hidden`：`initialize` 后**不再 `tools/list` / `tools/call`**，模型调用得到 `Tool … not found` + `isError:true`。
  ⇒ 「hidden = 从模型可见面移除」成立；**不是**杀进程（服务器仍被拉起一次）。
- **MCP 工具有可读名 + 入参条**：真实工具名 `mcp__mcpmock__echo_text` 在 App 里渲染为
  `⚡ [MCP] mcpmock · echo_text` + `入参: { "text": "A12PROBE" }`（A13 交付的能力在真实 MCP 调用下工作正常）。

**仍未验（如实）**：

- **HTTP（Streamable HTTP）新增**：仍**无活的 HTTP 端点** ⇒ 未做（本轮只覆盖 stdio）。
- **OAuth 登录复制**：同上，无端点未验。
- App 侧本轮只回放了**会话文件**（F3 `/import`）；「App 实时发起 MCP 调用」的完整链路未取真机证据（渲染组件同一）。
""")

# ─────────── INDEX：ISSUE-087 行 ───────────
rep(PK / 'issues' / 'INDEX.md', '**明确不做**', """| ISSUE-087 | 工具卡把**失败回执**渲染成绿色「执行成功」（渲染层假成功）（新建，2026-10-10，A12/B11 MCP 探针顺带挖出） | ✅ **已修复 + 真机 A/B（2026-10-10，v1.2.8/197）**。**缺陷**：`ChatReducer` 一直正确记录 `ChatBlock.isError`（`chat_reducer.dart:87,260,477`），但 **UI 从不读它** —— `ui/chat.dart` 的 `_badge()` 只有 aborted/running/硬编码成功三分支，`chat_page.dart` 也没把 `isError` 传给 `PiToolCallCard` ⇒ MCP `not found`、bash 非零退出等失败回执全顶着绿色「执行成功 · 0.0s ✓」（**输出写错误、徽标说成功**，与 A5 同源但发生在渲染层）。**修复**：`PiToolCallCard` 增 `isError`，失败分支在成功分支**之前**渲染 `执行失败 · <secs> ✗`（`t.errText`/`t.errBg`）；页面传 `isError: b.isError`；新增 `tool_error_badge_test.dart`（11 条契约断言，逻辑测试 **30 → 31 文件**）。**真机 A/B**（同一份 hidden 会话）：v1.2.7 显示「执行成功 ✓」⇒ v1.2.8 显示「**执行失败 ✗**」；direct 会话仍「执行成功 ✓」（无回归）。闸门：analyze 0 / 31-31 / 单包构建 / 产物双次哈希 + zip 校验 / 装机 1.2.8。**未验证**：其它失败形态（bash 非零退出等）未逐一取样本；折叠摘要行未加错误色（未拍板）。证据 `_scratch/a12-mcp-probe-2026-10-10/` |

**明确不做**""")

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])
