import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-28s append' % path)
    N[0] += 1


# ── progress phase-136 / phase-137 ──────────────────────────────────
app('pipocket/docs/progress.md', '''

---

## phase-136（2026-10-10）— ISSUE-094 修复：冷启动后「导出 HTML」报 `Bad state: 当前没有会话文件`（v1.2.18 / 207）

- **发现（批次 D 真机 A/B，v1.2.17）**：A 冷启动直点引擎栏导出 ⇒ `导出失败：Bad state: 当前没有会话文件`（会话列表也无「当前会话」高亮）；
  B 先切一次会话再导出 ⇒ `已导出 …/pihome/exports/<id>.html` ✓ ⇒ 判据 = `currentSessionFile` 只有 switch/new 会写（`session_manager.dart:155,192,201`）⇒ **冷启动后无人写**。
- **修复**：`session_manager` 新增公开 `syncSessionFile()` + `applyState(data)`（用已有回执、**非空才写**）；
  `chat_page._refreshState()` 调 `applyState(data)`（**零额外 RPC**）；`ui/engine_page.refresh()` 调 `syncSessionFile()`；
  新增 `session_file_sync_test.dart`（9 条接线契约）⇒ 逻辑测试 **36/36**。
- **真机（FACT，v1.2.18）**：冷启动直点导出 ⇒ 错误从 App 侧 `Bad state:` 变为引擎侧 `Nothing to export yet…`（说明 `sessionFile` 已有值、请求真的发出）；
  冷启动 → 发一条消息 → **不切会话**导出 ⇒ `已导出 …2026-10-10T05-21-45-119Z_01a12442….html` ✓。
- 闸门：analyze 0 / 测试 36/36 / 单包构建 68.9MB / 产物三处一致 / 装机 1.2.18。证据 `_scratch/paid-batch-a-2026-10-10/README.md` §10.1。

---

## phase-137（2026-10-10）— ISSUE-095 修复：重命名会话在 UI 上完全不可见（v1.2.19 / 208）

- **发现（批次 D「重命名/克隆/分叉逐项」，v1.2.17）**：重命名对话框**字段回读证明输入生效**（清空→空、输入→`PD-RENAMED3`），
  但点确认后卡片标题不变。根因（代码 + engine bundle 对读）：`listSessions()` 的 title **只取首条用户消息**（`session_manager.dart:86-110`），
  聊天页 `_sessionTitle` 同样（`chat_page.dart:153-162`）；而 pi 的 `set_session_name` → `appendSessionInfo(name)` **真的落盘**
  （`{"type":"session_info",…,"name"}`，`getSessionName()` 从后往前取最后一条），`get_state` **本来就回 `sessionName`** —— App 全都没用。
- **修复**：`session_files.dart` 新增纯函数 `sessionNameFromLines` / `sessionNameFromTail`（**最后一条非空**、坏行跳过、截断首行丢弃）；
  `listSessions()` 头部顺带收集 + **扫不到只读尾部 16KB**（不整份读），`title` = **名字优先**，结果加 `name`；
  `chat_page` 新增 `_sessionName`（来自 `get_state`）、`_sessionTitle` 名字优先、重命名成功后**立刻 `_refreshState()`**；
  新增 `session_name_test.dart`（14 条）⇒ 逻辑测试 **37/37**。
- **真机（FACT，v1.2.19）**：① 上一轮改的名字 `PD-RENAMED3` 在新版**列表**立刻可见（旧版恒显示首条消息）；
  ② 打开该会话，**聊天页顶栏** = `PD-RENAMED3` ✓ ⇒ 反证 **rename RPC 一直是成功的**，缺的只是 UI 显示。
- 闸门：analyze 0 / 测试 37/37 / 单包构建 68.9MB / 产物三处一致 / 装机 1.2.19。证据 `_scratch/paid-batch-a-2026-10-10/README.md` §10.2。
''')

# ── acceptance §42 / §43 ────────────────────────────────────────────
app('pipocket/docs/acceptance.md', '''

## 42. ISSUE-094 修复：冷启动导出（phase-136，2026-10-10，v1.2.18 / 207）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 冷启动直点导出不再报 App 侧 Bad state | 错误语义变为引擎侧 | ✅ `Nothing to export yet…` |
| 2 | 冷启动 → 有消息 → 不切会话导出 | 收到 `已导出 …html` | ✅ `shots/pe2_01_exported.png` |
| 3 | 零额外 RPC 优先 | 聊天页用已有 `get_state` 回执 | ✅ `applyState(data)` |
| 4 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 装机 | ✅ 36/36；`C5B049E8…DDD5` |
| — | **未验证** | 会话列表「当前会话」高亮的像素级确认；聊天页 ⋮ 菜单导出回执 | ⚠️ |

## 43. ISSUE-095 修复：重命名可见化（phase-137，2026-10-10，v1.2.19 / 208）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 列表显示会话名 | 已命名会话的卡片标题 = 名字 | ✅ `PD-RENAMED3 今天 13:27 · 3 条 · <$0.01` |
| 2 | 聊天页顶栏显示会话名 | 顶栏文本 = 名字 | ✅ `PD-RENAMED3` |
| 3 | 与 pi 同口径 | 取**最后一条**非空 `session_info`；坏行/截断不炸 | ✅ 14 条纯函数断言 |
| 4 | 只读尾部（不整份读） | 头部 60 行扫不到才读尾部 16KB | ✅ 代码契约 |
| 5 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 装机 | ✅ 37/37；`A2788CD5…4DC9` |
| — | **未验证** | ⋮ 菜单改名的当场回读；「按首条消息搜索已命名会话」缺失的取舍；克隆/分叉结果 | ⚠️ |
''')

# ── INDEX 追加两行 ──────────────────────────────────────────────────
p = ROOT + r'\pipocket\issues\INDEX.md'
s = io.open(p, encoding='utf-8').read()
rows = ('| ISSUE-094 | 冷启动后引擎栏「导出 HTML」报 `Bad state: 当前没有会话文件`（会话列表也无「当前会话」高亮）（新建，2026-10-10 批次 D 取证） '
        '| ✅ **已修复 + 真机验证（v1.2.18 / 207）**。根因：`currentSessionFile` 只有 `switchSession`/`newSession` 会写，冷启动后无人写。'
        '修复：`syncSessionFile()` + `applyState(data)`（用已有 `get_state` 回执、非空才写）；`chat_page._refreshState` 调用（零额外 RPC）+ `engine_page.refresh` 调用。'
        '真机：冷启动直点导出从 App 侧 `Bad state:` 变为引擎侧 `Nothing to export yet…`；**有消息时不切会话导出成功**（`已导出 …html`）。'
        '残余：列表高亮像素级确认未做。证据 `_scratch/paid-batch-a-2026-10-10/README.md` §10.1 |\n'
        '| ISSUE-095 | **重命名会话在 UI 上完全不可见**（`set_session_name` 生效但两处标题都不读名字）（新建，2026-10-10 批次 D 取证） '
        '| ✅ **已修复 + 真机验证（v1.2.19 / 208）**。根因：`listSessions()` 与聊天页 `_sessionTitle` **只取首条用户消息**；'
        '而 pi 真的落盘（`session_info.name`，`getSessionName()` 取最后一条）且 `get_state` 本就回 `sessionName`。'
        '修复：纯函数 `sessionNameFromLines`/`sessionNameFromTail` + `title` 名字优先（头部 60 行扫不到则只读尾部 16KB）+ `_sessionName` 顶栏显示 + 改名后立刻回读。'
        '真机：旧版改的名字 `PD-RENAMED3` 在新版**列表与聊天页顶栏**均可见 ⇒ 反证 rename RPC 一直成功。'
        '残余：⋮ 菜单改名当场回读、搜索口径取舍、克隆/分叉结果未证实。证据 §10.2 |\n')
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + rows)
print('HIT   pipocket/issues/INDEX.md  ISSUE-094/095')
N[0] += 1
print('\n共 %d 处' % N[0])
