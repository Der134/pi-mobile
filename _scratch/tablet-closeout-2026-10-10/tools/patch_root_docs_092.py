# -*- coding: utf-8 -*-
"""五十二期（v1.2.15/204）十文档回填。每处替换都打印命中/未命中，未命中即停（LESSONS：批量替换必须可核对）。"""
import io
import sys

ROOT = r'F:\workspace\pi-mobile'
HITS = []


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-16s %s' % (path, tag))
        return False
    s = s.replace(old, new, count)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('HIT   %-16s %s' % (path, tag))
    HITS.append(tag)
    return True


ok = True

# ── CHANGELOG：代码基线头 ─────────────────────────────────────────────
ok &= sub('CHANGELOG.md',
          '- **代码 HEAD = `52368e5`（代码里程碑；紧随其后的一次提交仅文档补记，**未触碰 `app/lib`**）**（2026-10-10：**平板端全量交付闭环**——三处「实底强调块」按稿整改 + A19 残余收口，**v1.2.14 / 203**）；',
          '- **代码 HEAD = `2d1dc6a`**（2026-10-10：**ISSUE-092 修复——切换会话即同步工作区** + 引擎栏「工作区」卡随之刷新，**v1.2.15 / 204**）；\n'
          '  上一里程碑 = `52368e5`（**平板端全量交付闭环**——三处「实底强调块」按稿整改 + A19 残余收口，**v1.2.14 / 203**）、'
          '`c3b76e2`（ISSUE-090 收口（手机短副串 + 步口径自述）+ A10 横屏补测）、`33ddb3e`（ISSUE-090 会话统计状态条 + 面板）、`675c859`（ISSUE-089 诊断包脱敏漏口）、`c439849`（ISSUE-088 重复气泡 + B12 图片附件）、`1c43d82`（ISSUE-087 工具卡失败态徽标）、`309a4a8`（A5 会话类 RPC 成功位 + A1 真机收尾）、`a2d2a26`（F6 Pi Packages 选型 + 安全评估）、`a4bd3b8`（F5 输出侧图片渲染）、`dbf2e19`（F4 资源管理 UI）、',
          'CHANGELOG 代码 HEAD')

ok &= sub('CHANGELOG.md',
          '  **当前交付产物 = v1.2.14 / 203**（**单包** `pipocket-v1.2.14-arm64-release.apk` · 72,292,558 B · sha256 `55278AE7…BA75`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.14.md](pipocket/releases/VERSIONS-v1.2.14.md)），\n'
          '  **构建于 `52368e5` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          '  **当前交付产物 = v1.2.15 / 204**（**单包** `pipocket-v1.2.15-arm64-release.apk` · 72,289,214 B · sha256 `383DBD30…0F84`，\n'
          '  见 [pipocket/releases/VERSIONS-v1.2.15.md](pipocket/releases/VERSIONS-v1.2.15.md)），\n'
          '  **构建于 `2d1dc6a` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）。',
          'CHANGELOG 当前交付')

# ── CHANGELOG：口径区分 + 版本总表头 ─────────────────────────────────
ok &= sub('CHANGELOG.md',
          '- **口径区分**：phase/交付基线 = **phase-131 / v1.2.14 / 203**；**代码基线 = HEAD `52368e5`（代码里程碑；紧随其后的一次提交仅文档补记，**未触碰 `app/lib`**）**\n'
          '  （历史口径：phase-130 / v1.2.13 / 202 / `c3b76e2`；',
          '- **口径区分**：phase/交付基线 = **phase-132 / v1.2.15 / 204**；**代码基线 = HEAD `2d1dc6a`**\n'
          '  （历史口径：phase-131 / v1.2.14 / 203 / `52368e5`；phase-130 / v1.2.13 / 202 / `c3b76e2`；',
          'CHANGELOG 口径区分')

ok &= sub('CHANGELOG.md', '## 版本总表（当前交付 = **v1.2.14 / 203**）',
          '## 版本总表（当前交付 = **v1.2.15 / 204**）', 'CHANGELOG 版本总表头')

ok &= sub('CHANGELOG.md', '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n',
          '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n'
          '| **v1.2.15 / 204** | phase-132 | 2026-10-10 | **ISSUE-092 修复：切换会话即同步工作区**（用户拍板「解决现有，问题切换会话应同步工作区」）+ 引擎栏「工作区」卡随之刷新：'
          '① 问题（FACT）—— 跨工作区操作后引擎卡保留启动时旧值（重启才正确）；且 `sessions_page._continue → switchSession` 只发 RPC、不同步工作区，'
          '而 pi 的 `switch_session` 采用**目标会话头行 `cwd`** 重建 runtime ⇒ 页头与引擎实际 cwd 可能不一致；'
          '② 修复（4 文件）—— `session_files.dart` 新增纯函数 `workspaceToSync`（缺失/空白/同值 ⇒ null）；'
          '`switchSession` 在**成功位校验后、`sessionChanged++` 前**调 `_syncWorkspaceForSession`（写 `setCurrentPath`+`cwdOverride`+`_enteredPath`，单点覆盖点选/克隆分叉前切换/重命名）；'
          '`importSessionFile` 回执判据改用**切换前**的工作区 + 幂等兜底；`ui/engine_page.dart` 订阅 `sessionChanged` 并新增 `refreshWorkspace()`；'
          '③ **真机 A/B（零成本，四阶段 PASS）** —— `/cd` default ⇒ 两处 `pi agent/default`；`/cd` Download ⇒ 两处 `0/Download`；'
          '**工作区=Download 时切到 `pi agent/default` 组会话 ⇒ 两处同变 `pi agent/default`**（修复判据）；还原。'
          '闸门：analyze 0 / 逻辑测试 **34/34**（+`session_workspace_sync_test`：9 纯函数 + 23 接线契约）/ 单包构建 `√ Built 68.9MB` / 产物三处同哈希 `383DBD30…0F84` / 装机 1.2.15。'
          '**残余（未计 PASS）**：引擎进程实际 cwd 无零成本回读、`renameSession` 跨工作区瞬时双切样本、手机侧装机。交付记录 `pipocket/releases/VERSIONS-v1.2.15.md` |\n',
          'CHANGELOG 版本总表新行')

# ── CHANGELOG：产物体积 ─────────────────────────────────────────────
ok &= sub('CHANGELOG.md',
          '产物体积（**当前版 = v1.2.14，单包**）：`pipocket-v1.2.14-arm64-release.apk` **72,292,558 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.14.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.13 为 72,292,154 B；',
          '产物体积（**当前版 = v1.2.15，单包**）：`pipocket-v1.2.15-arm64-release.apk` **72,289,214 B**（sha256 见\n'
          '`pipocket/releases/VERSIONS-v1.2.15.md`）；历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`\n'
          '（v1.2.14 为 72,292,558 B；v1.2.13 为 72,292,154 B；',
          'CHANGELOG 产物体积')

# ── CHANGELOG：时间线新条目 ─────────────────────────────────────────
timeline = '''### 2026-10-10（五十二期）— **ISSUE-092 修复：切换会话即同步工作区**（**v1.2.15 / 204**）

**用户指令**：「解决现有，问题切换会话应同步工作区」⇒ 拍板 B 选 (a)（切会话即同步工作区），并一并修 A（引擎栏「工作区」卡刷新）。

1. **问题（FACT）**：① **A 显示陈旧**——跨工作区 `/import` 后聊天页头（`_svc.cwdOverride`）立即变，而**同一屏**引擎栏工作区卡
   （`_ws.currentPath()`，`engine_page.dart`）保留启动时旧值，**重启 App 后**才正确；② **B 口径错误**——
   `sessions_page._continue → SessionManager.switchSession` **只发 RPC**、不同步工作区，而 pi 的 `switch_session`
   会采用**目标会话头行的 `cwd`** 重建 runtime ⇒ 页头显示的工作区与引擎实际 cwd 可能不一致（§5.1 不许漂移）。
2. **修复（4 文件）**：`session_files.dart` 新增**纯函数** `workspaceToSync(headerCwd, currentPath)`
   （缺失/全空白/与当前逐字相同 ⇒ `null`，即不动）；`session_manager.switchSession()` 在**成功位校验之后、`sessionChanged++` 之前**
   调用 `_syncWorkspaceForSession(path)`：读目标会话头行 cwd → 写 `WorkspaceManager.setCurrentPath` + `EngineService.cwdOverride`
   + `_enteredPath`（与 `/import`、`enterWorkspace` **同一口径** ⇒ 单点覆盖会话列表点选 / 克隆分叉前切换 / 重命名流程）；
   `importSessionFile` 回执判据改用**切换前**的工作区（否则新的同步逻辑会让「（已同步）」永远不显示）+ 一次幂等兜底；
   `ui/engine_page.dart` 在 `attach/detach` 订阅/退订 `_sess.sessionChanged`，新增 `refreshWorkspace()`
   （只重取工作区 + 该工作区会话数），`refresh()` 复用它。**设计要点**：判据抽纯函数（可逐值断言）；同步失败不抛（切换本身已成功）；
   不在 `sessions_page` 各自写工作区（避免双写分叉）。
3. **闸门**：`dart analyze` 0 / 逻辑测试 **34/34**（新增 `session_workspace_sync_test`：**9 条纯函数断言 + 23 条接线契约**）/
   单包前台构建 `√ Built …(68.9MB)` EXIT=0 / 产物**三处同哈希**（`releases/` = 构建镜像 = 设备拉回 `base.apk` = `383DBD30…0F84`）+ 双次读取 + zip / 装机 **1.2.15**。
4. **真机 A/B（FACT，零成本；每阶段断言方向 + 归一化尾两段）**：① `/cd` → `pi agent/default` ⇒ 页头/卡片均 `pi agent/default` ✅；
   ② `/cd` → `Download` ⇒ 均 `0/Download` ✅；③ **工作区 = Download 时切到 `pi agent/default` 组的会话 `hi` ⇒ 两处同变 `pi agent/default`** ✅
   （**修复判据**；修复前页头会停在 `Download`、卡片陈旧）；④ 收尾 `/cd` → `pi agent/default` ⇒ 一致 ✅。
   目视证据 `shots/op15_03_switch_to_default.png`（v1.2.15：页头 `hi …/pi agent/default` + 引擎卡同值）。
5. **方法学（本轮新增，已回写 LESSONS L44）**：取值器两次读错节点——**聊天页头是 `…/<尾两段>` 短路径**
   （`SessionManager.shortCwd`）、**引擎卡文本尾部带 ` GUI 与 /cd 共用…` 后缀** ⇒ 判据必须**归一化**（末两段）且正则要覆盖短路径；
   另 `am force-stop` 重启后**方向会按物理姿态重建** ⇒ 每阶段重新 `rotate` + 断言截图尺寸（已进 AGENTS §5.3 ②）。
6. **残余（未计 PASS）**：引擎**进程实际 cwd** 仍无零成本回读手段（本轮判据 = App 侧两处 UI 一致 + pi `switch_session` 采用目标头行 cwd 的既有结论）；
   `renameSession` 跨工作区瞬时双切未取样；手机侧未装机。
7. **设备还原（FACT）**：工作区 `/cd` 回 `pi agent/default`、探针资源页/会话已清理、自动旋转恢复。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（五十一期）', timeline + '### 2026-10-10（五十一期）',
          'CHANGELOG 五十二期')

# ── TODO：A21 / C8 / §B 基线 / 判据 3 / 33→34 ───────────────────────
ok &= sub('TODO.md', '### A21 引擎栏「工作区」卡跨工作区操作后不刷新 【🟡 已定性 · 未修 · **需拍板**（ISSUE-092）】',
          '### A21 引擎栏「工作区」卡跨工作区操作后不刷新 【✅ 已修复（2026-10-10，v1.2.15 / 204；ISSUE-092 结项）】',
          'TODO A21 标题')

ok &= sub('TODO.md',
          '- **选项**：A =（a）引擎页订阅变更后 `refresh()` ／（b）改文案或改数据源；B =（a）切换会话一并 `enterWorkspace` ／（b）明确口径写进文档。',
          '- **用户拍板（2026-10-10）**：「**解决现有，问题切换会话应同步工作区**」⇒ B 选 **(a)**，A 选 **(a)**，两者一并落地：\n'
          '  ① `session_files.dart` 新增纯函数 `workspaceToSync`；② `switchSession` 在成功位校验后、`sessionChanged++` 前调\n'
          '  `_syncWorkspaceForSession`（写 `setCurrentPath` + `cwdOverride` + `_enteredPath`；单点覆盖点选/克隆分叉前切换/重命名）；\n'
          '  ③ `importSessionFile` 回执判据改用切换前的值 + 幂等兜底；④ 引擎页订阅 `sessionChanged` + 新增 `refreshWorkspace()`。\n'
          '  **真机 A/B 四阶段 PASS**（`/cd` 双向一致 + **工作区=Download 时切到 default 组会话 ⇒ 两处同变 default**）；\n'
          '  **残余（未计 PASS）**：引擎进程实际 cwd 无零成本回读、`renameSession` 跨工作区瞬时双切样本、手机侧装机。',
          'TODO A21 处置')

ok &= sub('TODO.md', '- **C8（新，2026-10-10）ISSUE-092：引擎栏「工作区」卡的刷新时机 + 「切换会话是否应同步工作区」**：',
          '- **C8 ✅ 已拍板并落地（2026-10-10，v1.2.15 / 204）**：用户选「**切换会话应同步工作区**」⇒ A(a)+B(a) 已实现并真机 A/B 四阶段 PASS（见 §1 A21）。原判断题文本（保留）：',
          'TODO C8')

ok &= sub('TODO.md', '> 当前交付 = **v1.2.14 / 203**（phase-131），逻辑测试基线 = **33/33 文件**，构建 = **单包**（不再带 `--flavor`）。',
          '> 当前交付 = **v1.2.15 / 204**（phase-132），逻辑测试基线 = **34/34 文件**，构建 = **单包**（不再带 `--flavor`）。',
          'TODO §B 基线')

ok &= sub('TODO.md', '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **33/33**（当前基线）；',
          '3. **闸门全绿**：`dart analyze` 0；逻辑测试 **34/34**（当前基线）；', 'TODO 判据 3')
ok &= sub('TODO.md', '4. 每版必跑：`dart analyze` + 逻辑测试（当前 33/33）',
          '4. 每版必跑：`dart analyze` + 逻辑测试（当前 34/34）', 'TODO 每版必跑')

# ── MEMORY / PROJECT / RESEARCH：当前值 ─────────────────────────────
ok &= sub('MEMORY.md',
          '- 当前交付 **v1.2.14 / 203**（phase-131，2026-10-10，**平板端全量交付闭环** = 三处「实底强调块」按稿整改 + A19 残余收口 + 功能面零成本回归；',
          '- 当前交付 **v1.2.15 / 204**（phase-132，2026-10-10，**ISSUE-092 修复：切换会话即同步工作区** + 引擎栏「工作区」卡刷新；上一版 v1.2.14 / 203 = 平板端全量交付闭环（三处「实底强调块」按稿整改 + A19 残余收口）；',
          'MEMORY 当前交付')
ok &= sub('MEMORY.md', '→ 现「**v1.2.14 / 203**」（代码 HEAD `52368e5`（代码里程碑；其后一次提交仅文档补记，未触碰 `app/lib`）',
          '→ 现「**v1.2.15 / 204**」（代码 HEAD `2d1dc6a`', 'MEMORY 已更正链')
ok &= sub('MEMORY.md', '**当前三处一致 = v1.2.14 / 203，无漂移（2026-10-10 v1.2.14 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          '**当前三处一致 = v1.2.15 / 204，无漂移（2026-10-10 v1.2.15 交付实测：`pubspec.yaml:19` / `app_version.dart:11,14`）**。',
          'MEMORY 三处一致')
ok &= sub('MEMORY.md', '- **实底强调色统一走 `PiTokens.brandBg/brandFg`**（2026-10-10 D24，v1.2.14）：',
          '- **切换会话必须同步工作区**（2026-10-10 D25，v1.2.15；用户拍板）：`SessionManager.switchSession` 内部按**目标会话头行 `cwd`**\n'
          '  同步 `WorkspaceManager.setCurrentPath` + `EngineService.cwdOverride`（判据 = 纯函数 `session_files.workspaceToSync`，同值不动）；\n'
          '  **不要在页面里各自写工作区**（双写会分叉）；引擎页订阅 `sessionChanged` 后调 `refreshWorkspace()` 重取「工作区」卡。\n'
          '- **实底强调色统一走 `PiTokens.brandBg/brandFg`**（2026-10-10 D24，v1.2.14）：',
          'MEMORY 架构约定 D25')

ok &= sub('PROJECT.md',
          '- 当前交付 **v1.2.14 / 203**（phase-131，2026-10-10；**平板端全量交付闭环** = 三处「实底强调块」按稿整改（引擎栏徽标/工具卡徽标/模型键 + PiPoG 暗单色胶囊）+ A19 残余收口 + 功能面零成本回归；',
          '- 当前交付 **v1.2.15 / 204**（phase-132，2026-10-10；**ISSUE-092 修复——切换会话即同步工作区** + 引擎栏「工作区」卡刷新；\n'
          '  上一版 v1.2.14 / 203 = 平板端全量交付闭环（三处「实底强调块」按稿整改（引擎栏徽标/工具卡徽标/模型键 + PiPoG 暗单色胶囊）+ A19 残余收口 + 功能面零成本回归）；',
          'PROJECT 当前交付')
ok &= sub('PROJECT.md', '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.14.md](pipocket/releases/VERSIONS-v1.2.14.md)）',
          '  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.15.md](pipocket/releases/VERSIONS-v1.2.15.md)）',
          'PROJECT VERSIONS 链接')
ok &= sub('PROJECT.md', '- 代码基线 = HEAD `52368e5`（代码里程碑；紧随其后的一次提交仅文档补记，**未触碰 `app/lib`**）（2026-10-10：**平板端全量交付闭环** + 升版 v1.2.14/203）；此前 `c3b76e2`',
          '- 代码基线 = HEAD `2d1dc6a`（2026-10-10：**ISSUE-092 切换会话同步工作区** + 升版 v1.2.15/204）；此前 `52368e5`（平板端全量交付闭环 + v1.2.14/203）、`c3b76e2`',
          'PROJECT 代码基线')
ok &= sub('PROJECT.md', '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **33/33**）',
          '- 测试：`tools/run-logic-tests.ps1`（纯 dart 逻辑测试，基线 **34/34**）', 'PROJECT 测试基线')
ok &= sub('PROJECT.md', '- 交付装机（2026-10-10 **v1.2.14/203** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.14/203** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          '- 交付装机（2026-10-10 **v1.2.15/204** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.15/204** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
          'PROJECT 装机')
ok &= sub('RESEARCH.md', '> 当前交付 **v1.2.14 / 203**', '> 当前交付 **v1.2.15 / 204**', 'RESEARCH 当前交付')

# ── DECISIONS：D25 ─────────────────────────────────────────────────
d25 = '''

---

## D25 —— 切换会话必须同步工作区（2026-10-10，v1.2.15；用户拍板）

**背景（FACT）**：pi 的 `switch_session` 会采用**目标会话文件头行的 `cwd`** 重建 runtime
（与 `enterWorkspace` 的既有注释同源：`core/session-manager.js` 语义，见 `session_manager.dart:355-393`）。
而 App 侧 `sessions_page._continue → SessionManager.switchSession` 此前**只发 RPC**、不同步 `WorkspaceManager.currentPath()` /
`EngineService.cwdOverride` ⇒ 聊天页头（读 `cwdOverride`）与引擎实际 cwd 可能不一致；
同期发现的**引擎栏「工作区」卡**（读 `_ws.currentPath()`）在跨工作区操作后还会保留启动时旧值，**重启 App 才正确**。

**决策（用户 2026-10-10：「解决现有，问题切换会话应同步工作区」）**：

1. **切会话即同步工作区**：`SessionManager.switchSession()` 在**成功位校验之后**、`sessionChanged++` **之前**调用
   `_syncWorkspaceForSession(path)`：读目标会话头行 `cwd`，按**纯函数** `session_files.workspaceToSync(headerCwd, currentPath)`
   判据（缺失/全空白/与当前逐字相同 ⇒ `null` = 不动）写 `WorkspaceManager.setCurrentPath` + `EngineService.cwdOverride` + `_enteredPath`。
   ⇒ 与 `/import`、`enterWorkspace`（`/cd`、GUI 按钮）**同一口径**；页面层**不得**各自写工作区（避免双写分叉）。
2. **卡片随之刷新**：`ui/engine_page.dart` 订阅 `sessionChanged`（`attach/detach` 成对），新增 `refreshWorkspace()`
   只重取「工作区 + 该工作区会话数」，整页 `refresh()` 复用它。
3. **回执口径**：`importSessionFile` 的「（已同步）」判据改用**切换前**的工作区（否则新逻辑会让标记永远不显示），并保留一次幂等兜底。

**代价 / 残留**：① 引擎**进程实际 cwd** 仍无零成本回读手段（判据 = App 侧两处 UI 一致 + pi 采用目标头行 cwd 的既有结论）；
② `renameSession`（切过去改名再切回）在跨工作区场景会**瞬时切两次**工作区，未构造真机样本；
③ 显式 `/cd` 到某目录后，若再点开**别的工作区**的会话，工作区会跟着会话走 —— 这是本决策的**预期行为**（用户拍板）。
'''
p = ROOT + r'\DECISIONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + d25)
print('HIT   DECISIONS.md    D25')
HITS.append('DECISIONS D25')

# ── LESSONS：L44 ───────────────────────────────────────────────────
l44 = '''

## L44 取值器读错节点：短路径 / 尾缀 / 方向（2026-10-10，v1.2.15）

- **FACT**：验证「切换会话同步工作区」时，脚本连报 FAIL，但截图显示功能**正常**。三处都是**度量**的锅：
  ① **聊天页头是短路径**——它走 `SessionManager.shortCwd()`，渲染成 `…/pi agent/default`，而正则只认 `/storage/emulated/...` ⇒ 永远取不到；
  ② **引擎卡文本尾部带后缀**——节点原文是 `工作区 /storage/emulated/0/pi agent/default GUI 与 /cd 共用同一入口…`，
     直接按空格切词会把 `pi agent/default GUI` 当成路径；
  ③ **方向**——`am force-stop` 重启后 App 按**物理姿态**重建，强制横屏失效 ⇒ 用横屏坐标/带区取值的谓词全落空（且静默）。
- **Rule**：
  ① 界面文本与路径的比对**先归一化再比**（本轮 = 取**末两段**：`pi agent/default`、`0/Download`），不要比全路径；
  ② 取值窗口同时覆盖**短路径形态**（`…/`）与**完整路径形态**，并**排除**已知后缀（` GUI`、`工作区`）；
  ③ 每阶段**先断言方向**（截图尺寸）与前台包名，再取值；`rotate` 要放在 `force-stop` **之后**；
  ④ 判据 FAIL 时先按「度量可疑」复核截图（本轮三处 FAIL 全为度量 bug）——**现象为真 ≠ 归因成立**（L28 同族）。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l44)
print('HIT   LESSONS.md      L44')
HITS.append('LESSONS L44')

print('\n共 %d 处命中' % len(HITS))
if not ok:
    print('!! 有未命中项，请人工复核')
    sys.exit(1)
