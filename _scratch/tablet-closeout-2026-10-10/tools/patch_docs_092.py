import io

# ---- progress.md：追加 phase-132 ----
p = r'F:\workspace\pi-mobile\pipocket\docs\progress.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## phase-132（2026-10-10）— ISSUE-092 修复：**切换会话即同步工作区** + 引擎栏「工作区」卡随之刷新（v1.2.15 / 204）

- **用户拍板**：「解决现有，问题切换会话应同步工作区」⇒ B 选 (a)，并一并修 A（卡片刷新）。
- **问题（FACT）**：① 跨工作区操作后引擎栏「工作区」卡保留启动时旧值（重启才正确）；
  ② `sessions_page._continue → SessionManager.switchSession` 只发 RPC、不同步工作区，而 pi 的 `switch_session`
  采用**目标会话头行 `cwd`** 重建 runtime ⇒ 页头工作区与引擎实际 cwd 可能不一致。
- **修复（4 文件）**：
  ① `session_files.dart` 新增纯函数 `workspaceToSync(headerCwd, currentPath)`（缺失/空白/同值 ⇒ null）；
  ② `session_manager.switchSession()` 在**成功位校验后、`sessionChanged++` 前**调 `_syncWorkspaceForSession(path)`
     （读目标会话头行 cwd → 写 `WorkspaceManager.setCurrentPath` + `EngineService.cwdOverride` + `_enteredPath`）
     ⇒ 单点覆盖会话列表点选 / 克隆分叉前切换 / 重命名流程；
  ③ `importSessionFile` 回执判据改用**切换前**的工作区（否则新同步逻辑会让「（已同步）」永远不显示）+ 幂等兜底；
  ④ `ui/engine_page.dart` 订阅 `sessionChanged`，新增 `refreshWorkspace()`（只重取工作区 + 该工作区会话数），`refresh()` 复用。
- **闸门**：`dart analyze` 0 / 逻辑测试 **34/34**（新增 `session_workspace_sync_test`：9 条纯函数 + 23 条接线契约）/ 单包构建 `√ Built 68.9MB` /
  产物三处同哈希 `383DBD30…0F84` / 装机 1.2.15。
- **真机 A/B（零成本；每阶段断言方向 + 归一化尾两段）**：① `/cd` default ⇒ 页头/卡片均 `pi agent/default` ✅；
  ② `/cd` Download ⇒ 均 `0/Download` ✅；③ **工作区 = Download 时切到 `pi agent/default` 组会话 ⇒ 两处同变 `pi agent/default`** ✅（修复判据）；
  ④ 还原 ✅（`op18`；目视 `op15_03_switch_to_default.png`）。
- **残余（未计 PASS）**：引擎**进程实际 cwd** 无零成本回读手段；`renameSession` 跨工作区瞬时双切未取样；手机侧未装机。
- 证据：`_scratch/tablet-closeout-2026-10-10/README.md` §10 + `shots/op17_*/op18_*.png`；交付记录 `releases/VERSIONS-v1.2.15.md`。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)

# ---- acceptance.md：追加 §38 ----
p2 = r'F:\workspace\pi-mobile\pipocket\docs\acceptance.md'
s2 = io.open(p2, encoding='utf-8').read()
add2 = '''

## 38. ISSUE-092 修复：切换会话即同步工作区（phase-132，2026-10-10，v1.2.15 / 204）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 切会话同步工作区 | 目标会话头行 cwd ≠ 当前工作区 ⇒ 写 `WorkspaceManager.setCurrentPath` + `EngineService.cwdOverride` + `_enteredPath` | ✅ 源码契约 + 真机 |
| 2 | 同屏一致（修复判据） | 聊天页头（`cwdOverride`）与引擎栏「工作区」卡（`currentPath`）尾两段逐字相同 | ✅ `op18` 四阶段 PASS（含「工作区=Download 时切到 default 组会话 ⇒ 两处同变 default」） |
| 3 | `/cd` 与 `/import` 不回归 | `/cd` 双向一致；`/import` 回执仍带「（已同步）」 | ✅ `op18` ①②④；源码契约断言 `curBefore` |
| 4 | 同值不抖 | 纯函数 `workspaceToSync` 对 null/空/同值返回 null（不写、不刷） | ✅ 9 条纯函数断言 |
| 5 | 卡片刷新接线 | 引擎页订阅/退订 `sessionChanged`；`refreshWorkspace()` 重取；`refresh()` 复用 | ✅ 契约断言 |
| 6 | 闸门 | analyze 0 + 逻辑测试 34/34 + 单包构建 + 装机 + 产物三处同哈希 | ✅ `383DBD30…0F84` |
| — | **未验证（不计 PASS）** | 引擎**进程实际 cwd** 的独立回读（缺零成本只读命令）；`renameSession` 跨工作区瞬时双切样本；手机侧装机 | ⚠️ |
'''
io.open(p2, 'w', encoding='utf-8', newline='\n').write(s2.rstrip() + '\n' + add2)
print('progress/acceptance updated')
