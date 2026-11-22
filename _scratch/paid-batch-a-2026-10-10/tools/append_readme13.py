import io

p = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\README.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## 13. 第七批（同日）：A9 补齐 —— 会话列表「只看当前工作区」开关（v1.2.20 / 209）

### 13.1 核对（FACT）

**分组早已实现**：`ui/sessions_page.dart:141,245,323` 按 `cwd` 渲染「工作区 · <cwd>」组头（当前会话另有左侧强调条 + 主题高亮底）；
**过滤未实现**（v1.2.19 时的结论，登记为「需拍板」）。用户「都做」⇒ 本轮**补齐**。

### 13.2 实现（默认关 ⇒ 不改变既有行为）

| 文件 | 改动 |
|---|---|
| `lib/session_files.dart` | 纯函数 `filterSessionsByWorkspace(sessions, currentCwd, onlyCurrent)`：关 ⇒ **原样返回同一 List 实例**；开 ⇒ 只留 `cwd` 与当前工作区逐字相同者；当前工作区空/未知 ⇒ **不过滤** |
| `lib/ui/sessions_page.dart` | `_onlyCurrentWs`（**默认 false**，SP key `sessionsOnlyCurrentWorkspace`）；`_reload()` 在搜索后按 `WorkspaceManager.instance.currentPath()` 过滤；搜索行右侧开关（关 = `全部工作区` / 开 = `当前工作区 N/M`） |
| `test/logic/session_workspace_filter_test.dart` | **14 条**（9 纯函数 + 5 接线契约）⇒ 逻辑测试 **38/38** |

### 13.3 真机验证（FACT）

| 步 | 观察 |
|---|---|
| ① 默认（关） | `全部工作区`；**7 条**；组头 3 个（`…/pi agent/default`、`…/Download`、`…/pi agent/default`） |
| ② 打开 | **`当前工作区 6/7`**；**6 条**；**组头 1 个** ⇒ 异工作区那条被剔除 ✓ |
| ③ 关回 | `全部工作区`；7 条 ✓ |
| ④ 开 → **重启 App** | 仍为 `当前工作区 6/7`、6 条 ⇒ **持久化** ✓ |
| ⑤ 复原 | `全部工作区`、7 条 ✓（留在默认关） |
| ⑥ 清理 | 探针会话 + 我在 Download 误产生的空会话已删；剩 **5 条用户会话**；工作区确认 `…/pi agent/default`；自动旋转恢复 |

### 13.4 残余（如实）

1. **组头可能不连续**（与本次改动无关）：列表按 `mtime` 排序、分组只看**相邻**是否同 cwd ⇒ 7 条会话出现 **3 个组头**；
   若要「同工作区聚在一起」需改成**按 cwd 排序再按 mtime**（新取舍，待拍板）。
2. **搜索 ∧ 过滤**：同时开启可能得到空列表（语义未与用户确认）。
3. 「当前工作区未知 ⇒ 不过滤」仅纯函数覆盖（设备上未构造该场景）。
4. 真机步骤 ④ 的第一批截图是**竖屏**（`fresh_app()` 会重置旋转，脚本后半段未再断言方向）——功能判据不受影响，但按 §5.3 纪律应每阶段断言方向，已在脚本层记录为改进点。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('README §13 appended')
