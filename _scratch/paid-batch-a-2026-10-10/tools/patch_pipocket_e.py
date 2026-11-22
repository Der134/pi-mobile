import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-28s append' % path)
    N[0] += 1


app('pipocket/docs/progress.md', '''

---

## phase-138（2026-10-10）— A9 补齐：会话列表「只看当前工作区」开关（默认关，v1.2.20 / 209）

- **核对（FACT）**：分组早已实现（`ui/sessions_page.dart:141,245,323` 渲染「工作区 · <cwd>」组头 + 当前会话强调条）；**过滤未实现**。
- **实现**：`session_files.dart` 新增纯函数 `filterSessionsByWorkspace`（`onlyCurrent=false` ⇒ **原样返回同一实例**；`true` ⇒ 只留 cwd 与当前工作区逐字相同者；
  当前工作区空/未知 ⇒ **不过滤**）；`ui/sessions_page.dart` 新增 `_onlyCurrentWs`（**默认 false**，SP key `sessionsOnlyCurrentWorkspace` 持久化）、
  搜索行右侧开关（关 = `全部工作区`，开 = `当前工作区 N/M`）、`_reload()` 在搜索后按 `WorkspaceManager.instance.currentPath()` 过滤；
  新增 `session_workspace_filter_test.dart` **14 条**（9 纯函数 + 5 接线契约）⇒ 逻辑测试 **38/38**。
- **真机（FACT，v1.2.20）**：默认 `全部工作区` 7 条 / 3 组头 → 打开 `当前工作区 6/7` 6 条 / **1 组头**（异工作区被剔除）→ 关回 7 条 →
  **开 → 重启 App 仍为开（持久化 ✓）** → 复原默认关；探针与误产生的空会话已删（剩 5 条用户会话）。
- 闸门：analyze 0 / 测试 38/38 / 单包构建 `√ Built 69.0MB` / 产物三处一致 / 装机 1.2.20。
- **残余**：组头可能不连续（列表按 mtime 排序、分组只看相邻 ⇒ 7 条 3 组头；与本次改动无关，改法待拍板）；搜索与过滤是「与」关系（未与用户确认）。
- 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §13；交付记录 `releases/VERSIONS-v1.2.20.md`。
''')

app('pipocket/docs/acceptance.md', '''

## 44. A9 会话列表按工作区过滤（phase-138，2026-10-10，v1.2.20 / 209）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 默认行为不变 | 关时**同一 List 实例**、列表条数不变 | ✅ 纯函数断言 + 真机 7 条 |
| 2 | 打开只留当前工作区 | 条数减少且只剩一个组头 | ✅ `当前工作区 6/7`、1 组头 |
| 3 | 关回恢复 | 条数恢复原值 | ✅ 7 条 |
| 4 | 持久化 | 开 → 重启 App 仍为开 | ✅ |
| 5 | 当前工作区未知 | 不过滤（保守） | ✅ 纯函数断言（设备未构造） |
| 6 | 既有七项会话操作不受影响 | 列表/继续/新建/删除/重命名/分叉/克隆/导出 | ✅ 本轮仍可长按菜单与删除（清理由此完成） |
| 7 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 装机 | ✅ 38/38；`5A351C90…CCB5` |
| — | **残余** | 组头不连续（mtime 排序 + 相邻分组，与本次改动无关）；搜索∧过滤语义未确认 | ⚠️ |
''')
print('\n共 %d 处' % N[0])
