# FAILURES.md —— AI 以前失败过什么

> 记录「AI 做过什么、怎么失败的、根因是什么、以后怎么避免」。
> 分工：经验 → [LESSONS.md](LESSONS.md)；排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)；决策 → [DECISIONS.md](DECISIONS.md)；规则 → [AGENTS.md](AGENTS.md)。
> 规范原文（`standards.txt`）归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
> 每条固定八节 `Task / Agent / Attempt / Failure / Cause / Fix / Lesson / Preventive Rule`。
> **`Agent` 口径**：历史记录普遍未标注执行者 ⇒ 一律写「未标注」并给明细指针，**不虚构模型名**。**只收录已定性的失败**；「未定性/不可判定」如实标注。
> commit 哈希均可在 `pipocket/.git/logs/HEAD`（115 行）复核。

## 索引

| # | Task | 一句话失败 |
|---|---|---|
| F-001 | 修「kimi 无法对话」 | 错误被静默丢弃（空 content 走 `_absorbMessage`） |
| F-002 | 剪贴板导入 key | 无条件 `split('=').last` 截断含 `=` 的合法 key |
| F-003 | ISSUE-021 bash 工具链验收 | 看模型自己的回复就判 PASS，实际 bash 一直坏 |
| F-004 | kimi 401 归因 | 首轮归因错误（真因是缺供应商定义） |
| F-005 | 交付物同步 | release APK 落后代码 3 个 phase |
| F-006 | ISSUE-048 沙盒补 git | NO-GO 全量回滚（三条路全堵死） |
| F-007 | ISSUE-061 compact 大会话 | stall **未定性**（不得写成已解决） |
| F-008 | ISSUE-034「错误行落盘」 | 实测未达成 → 改验收口径 |
| F-009 | ISSUE-058 修 2 资产过期条 | 曾构造不出（FAIL）→ phase-86 已修 |
| F-010 | ISSUE-075 会话行点击静默 | 判据不成立、归因被更正 |
| F-011 | ISSUE-076「回不了顶」 | 已证伪（9/10 次方向就错了） |
| F-012 | 测试体系 | `flutter test` 起不来 + 测试脚本本身是坏的 |
| F-013 | 文档漂移两例（v2 重写 + ISSUE-056 记录） | 上屏丢失；「未做」误记（合并登记） |
| F-014 | 结论未控制前提两例（D8 + ISSUE-077） | 可见性假象；前置状态未控制（合并登记） |
| F-015 | phase-17 提交 | `.gitignore` 漏匹配，54.8MB 备份二进制进 git |
| F-016 | ISSUE-056 扩展信任开关 | 纯 UI 摆设（开关没接线） |
| F-017 | phase-66 compact 回执 | 假成功（不检查 `success` 就显示「完成」） |
| F-018 | phase-69 真机自动化 | 误操作：`/uidemo` 当普通消息发出、真实计费 |
| F-019 | 未修项（如实登记） | ISSUE-068 / 074 仍未修；**ISSUE-072 已修**（见本条更正） |
| F-020 | phase-86 内置 npm 交付 | HEAD ↔ 产物差异（修正晚于构建） |

---

## F-001 修「kimi 无法对话」

### Task 定位并修复「kimi 无法对话、deepseek 可以」。
### Agent 未标注（`项目记忆.md:438-462`；`e2655fe`）。
### Attempt 1（本地复现 → 一次定位）。
### Failure **错误被静默丢弃**：任何供应商的 401/402/429/5xx/网络错误都被吞掉，UI 无任何显示（自评「最严重的 bug」）。
### Cause 失败时 `message_end` 的 `content` 是空数组、错误在 `errorMessage`；而收尾 `if (msg.blocks.isNotEmpty) _msgs.add(msg)` ⇒ blocks 空 ⇒ 整条错误被丢弃。
### Fix 检测 `errorMessage != null || stopReason == 'error'` 构造 `error` 块；`_friendlyError()` 把裸 HTTP 错误映射成可执行下一步，**原始错误附末尾、绝不吞掉**；新增 `_ErrorCard`。
### Lesson 判成败必须读**显式成功位或错误字段**；原始错误必须可见。
### Preventive Rule 任何 RPC 分支先回答「失败长什么样」，并让失败路径有 UI 可见出口。（[AGENTS.md](AGENTS.md) §5.1；[LESSONS.md](LESSONS.md) L1）

---

## F-002 剪贴板导入 key 的截断 bug

### Task 修「粘贴 API key 导入」的解析。
### Agent 未标注（`项目记忆.md:485-538`；`94baa2b`）。
### Attempt 1。
### Failure **修一个 bug 引入另一个**：无条件 `split('=').last` 把含 `=` 的合法 key 改坏（`sk-abc=def` → `def`）。
### Cause 「剥前缀」假设「`=` 只出现一次且在开头」；base64 风格 key 不满足 ⇒ 非法输入的容错变成合法输入的破坏。
### Fix 只剥**明确认识**的前缀（`export ` / 已知键名 + `=`），其余原样返回。
### Lesson 解析要保守优先：不确定就原样返回，让下游报错。
### Preventive Rule 解析器改动先补**反例断言**再改实现。（[LESSONS.md](LESSONS.md) L2/L3）

---

## F-003 ISSUE-021 bash 工具链验收误判 PASS

### Task 验收内置 bash 工具链的端到端闭环。
### Agent 未标注（`项目记忆.md:856-865`；`984c265`）。
### Attempt 1（误判）。
### Failure **误判 PASS**：看到模型回复里有 `Output: hello-pocket-99` 就判闭环成立；实际 bash 一直是坏的，且工具卡实时输出从不上屏。
### Cause 把**模型自己说的话**当成证据；两个缺陷互相掩盖，跨多个 phase 未被发现。
### Fix 修 `libiconv.so` 错命名 + 按 `toolCallId` 回填工具卡输出 + 新增 `check-engine-libs` 守护。
### Lesson 验收要看证据链的源头（工具卡原始输出 / 引擎原始事件 JSON）；模型转述不构成证据。
### Preventive Rule 「工具真的执行了」必须指向一份**非模型生成**的产物。（[LESSONS.md](LESSONS.md) L5/L6；ISSUE-021）

---

## F-004 kimi 401 的首轮归因错误

### Task 定位「kimi 稳定 401」。
### Agent 未标注（`项目记忆.md:542-591`；`4b10c0d`）。
### Attempt 2（首轮归因错误 → 推翻重来）。
### Failure **归因错误**：首轮怀疑「key 含 `=` 被截断」，真因是 `lib/providers.dart` 缺 `moonshotai` / `moonshotai-cn` ⇒ **用户唯一能选的 Kimi 选项就是错的**。
### Cause 先入为主接受了「上一个 bug 的余波」，没先核对「用户实际有哪些选项可选」。
### Fix 补两个供应商（`api.moonshot.cn/v1` / `api.moonshot.ai/v1`）；`kimi-coding` 是会员订阅专用、只认 OAuth Bearer。
### Lesson 「上一个 bug 的余波」是最诱人的错误假设；先核对**用户实际可选集合**。
### Preventive Rule 供应商类问题先走本地 RPC 复现拿原始报文；新增供应商只改 `lib/providers.dart`。（[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T5；ISSUE-024）

---

## F-005 release APK 落后代码 3 个 phase

### Task phase-13/15/16 之后同步交付物。
### Agent 未标注（`项目记忆.md:325-326`、`:344-357`；`478b79d`）。
### Attempt 1（事后发现）。
### Failure `releases/pipocket-v1.0.0-arm64-release.apk` 仍是 phase-12 那份，未随 phase-13/15/16 更新 ⇒ **落后 3 个 phase**。
### Cause 构建完成后没把新产物**覆盖回 `releases/`** —— 交付动作与构建动作分离，且没有对账步骤。
### Fix phase-17 重打并覆盖 `releases/`（前台镜像构建、`assembleRelease` 141.5s、签名 SHA-256 与旧包一致、zipalign 通过）。
### Lesson 「构建成功」不等于「交付物已更新」；交付必须有显式的覆盖 + 对账步骤。
### Preventive Rule 重打后**必须**覆盖 `releases/` 并对账；新命名先查 `.gitignore` 再 `git add -A`。（[AGENTS.md](AGENTS.md) §5.2；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T2）

---

## F-006 ISSUE-048 沙盒补 git —— NO-GO 全量回滚

### Task 按用户拍板在引擎资产里补 git 二进制，让 `pi install git:` 可用。
### Agent 未标注（`项目记忆.md:999-1013`；`a88851e`）。
### Attempt 1（三条路全堵死 → 判 NO-GO）。
### Failure **NO-GO，全量回滚**：真二进制进不了 `jniLibs` 的**确切名**；私有目录里的 wrapper 脚本被 **SELinux 拒 exec**。
### Cause `execve` 检查发生在 **shebang 解析之前**，检查的是**被 exec 的那个文件** ⇒ wrapper 本身先被拒。
### Fix 全量回滚；改用 pi 原生 skills 机制让 archify 装成（showcase 9/9）；UI 文案如实化止损。
### Lesson 平台安全策略的**判定顺序**比「逻辑上应该可行」更重要。
### Preventive Rule 涉及私有目录可执行文件的方案先做**最小真机探针**；bash 里可用 node 靠 shell **函数**转发。（[LESSONS.md](LESSONS.md) L13；ISSUE-048）

---

## F-007 ISSUE-061 compact 大会话长时间无响应

### Task 定性「~20k/30k tokens 会话 compact 后 >10 分钟无响应」。
### Agent 未标注（ISSUE-061；ISSUE-071:91-135）。
### Attempt 多次（phase-66→67→68→74→77→83→84→86，结论有反复）。
### Failure **未定性**：stall 现象为真（两个供应商都 stall 且都先扣费），但 >20k tokens 大会话的 stall 复现**未做**；跨供应商对照在平板侧因 App 主动短路而**不可判定**。**不得写成「stall 已解决」。**
### Cause 机制已定位（摘要请求本身 stall；每次等 `httpIdleTimeoutMs` 300s × `maxRetries=3` ⇒ 最坏 ≈20 分钟），但**单因定性已被否证**（手机侧两供应商都 stall）⇒ 须把 App/引擎侧链路重新纳入排查。反复的根因之一是**对照条件不成立**。
### Fix `httpIdleTimeoutMs` 接入设置页「网络」组（5 分钟默认/30s/1m/2m/禁用，重启引擎生效）；诊断面已实现（**默认关**）并真机 PASS。
### Lesson 「未构成有效对照」必须如实判「不可判定」，而不是挑一个方向写结论。
### Preventive Rule 不得把「不可判定」写成「已解决」。（[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T7；INDEX.md:194）

---

## F-008 ISSUE-034「错误行落盘」验收实测未达成

### Task 验收「失败后诊断包里能查到本次失败行」。
### Agent 未标注（ISSUE-073:11-50）。
### Attempt 2（平板 + 手机各一轮，结论一致）。
### Failure **实测未达成**：诊断包引擎日志段**最后一行只是引擎启动**，无本次失败行（8 类错误串 0 命中）。
### Cause 日志层只保证「引擎 start/exit + 非 JSON 行 + stderr」落盘；`RPC` 层 `success:false` 响应帧**不进日志**。
### Fix **口径已拍板（用户）：收窄验收口径、不改代码** —— PASS **只指**「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」；「prompt 级错误行落盘」另立新项并标注「实测未达成」（不写成 PASS）。
### Lesson 验收项写得太宽会把「部分达成」记成 PASS；**收窄也要显式拍板**。
### Preventive Rule 同一份证据上「脱敏」与「错误行」**必须分别记录**。（[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T8；ISSUE-073）

---

## F-009 ISSUE-058 修 2「运行态资产过期提示条」构造不出

### Task 验证「引擎运行中把 marker 改旧 ⇒ 回前台应出现资产过期提示条」。
### Agent 未标注（ISSUE-073:54-93）。
### Attempt 1（debug 验证包构造 → FAIL）。
### Failure **未复现（FAIL）**：运行中改 marker 后回前台**不出提示条**（hits=0）。
### Cause `assetsNeedsUpdate` **只在 App 初始化算一次**（`engine_service.dart:98-104`），回前台不重算；且**冷启动过期时引擎起不来** ⇒ 「引擎运行中」与「提示条」**无法共存**。
### Fix phase-86 已修：`refreshAssetsStaleness()` 只刷 `assetsNeedsUpdate` + marker 实际版本，`reconcile()` 首行调用；**刻意不改** `assetsReady`/不写 status/不碰 `_proc`。
### Lesson 「构造不出」本身是**有价值的结论**：它暴露了「两个状态无法共存」这个设计缺口。
### Preventive Rule release 上无法构造的场景，判据降级为**代码级 + 源码契约测试**并显式标注（`asset_staleness_test.dart` 21 断言）。（[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T6）

---

## F-010 ISSUE-075 会话行点击静默 —— 判据不成立、归因被更正

### Task 定性「引擎运行中单击会话行无反应且无任何提示」。
### Agent 未标注（ISSUE-075）。
### Attempt 2 轮真机（v1.1.6/118 与 v1.1.7/119 均复现）+ phase-86 更正。
### Failure **原判据不成立**：判据「点击前后 dump 字节数完全相同 ⇒ 确认缺陷」**测不到「当前会话」高亮是否移动**（该标记是纯颜色高亮 + 左侧 accent 边）⇒ 归因不成立。**现象为真**：缺口是成功后**既无文字反馈、也不跳页**。
### Cause 用「dump 字节数」代理「页面状态是否变化」，而真实信号不在 dump 里。
### Fix phase-86 已修：新增 `_rpcSucceeded` / `_ensureRpcOk`，`switchSession` 在同步会话文件**之前**校验成功位、失败抛 `RpcException`；`_continue()` 同会话守卫改 toast、成功路径补 toast（刻意不跳页）。
### Lesson 下结论前先验证**判据本身**：它测的是我想测的东西吗？
### Preventive Rule 必须能回答「如果结论是错的，这个判据会怎么表现？」；**未修同族**：`forkFrom`/`cloneSession`/`exportHtml`/`set_session_name`/`renameCurrent` 仍不校验 `success`。（ISSUE-075:1-33、:88-131；INDEX.md:208；acceptance.md:229；commit `6718864`（phase-86）；[LESSONS.md](LESSONS.md) L7）

---

## F-011 ISSUE-076「引擎页回不了顶」—— 已证伪

### Task 定性「引擎页向下滚动后无法滚回顶部，仅 force-stop 恢复」。
### Agent 未标注（ISSUE-076；`iss076/REPORT.md`）。
### Attempt 2 轮（task-28 首判「真实缺陷」→ task-30 推翻）。
### Failure **已证伪**：正常手势可一路回顶，到顶指纹与启动态**逐字节相同**（9357 B）。真实机制 = 起手点落在日志卡内时拖动被内层 `SingleChildScrollView` 吃掉；且原记录 **10 次尝试中 9 次方向就是错的**，唯一方向正确的 U4 起点实测落在内层滚动区**之内**。
### Cause ① 对 `input swipe` 方向语义的理解反了；② 唯一的正确尝试又落在嵌套滚动区内 ⇒ 按原结论去改**属改错地方**。
### Fix **不需要代码修复**（`Change Necessity: no-change`）；切页签「不复位」= `IndexedStack` 保活语义，**设计如此**。
### Lesson 「脚本没做成某件事」优先怀疑**脚本的输入**（方向、起点、前置态），而不是先怀疑产品缺陷。
### Preventive Rule 手势类复现必须先自证**方向语义与起点归属**（A/B 对照）；强断言要求**可复现的失败序列**。（[LESSONS.md](LESSONS.md) L7；INDEX.md:209）

---

## F-012 测试体系：`flutter test` 起不来 + 测试脚本本身是坏的

### Task 给纯逻辑（聊天状态机 / key 解析 / 工作区路径）建立单测。
### Agent 未标注（`项目记忆.md:426-427`、`:962-966`）。
### Attempt 2（先试 `flutter test` → 失败；再改纯 dart 路线）。
### Failure ① `flutter test` 在本机**起不来**（`Unable to connect to flutter_tester process`）；② 更严重：`tools/run-logic-tests.ps1` **一直是坏的**（UTF-8 无 BOM，PS 5.1 按 GBK 解析成 ParserError）⇒ 此前「逻辑测试全绿」其实都是**手动逐文件跑**的。
### Cause ① 环境限制（tester WebSocket 建不起来）；② 脚本编码与 PS 5.1 默认解码假设不一致。
### Fix 把要断言的逻辑抽成**不 import flutter** 的纯 dart 文件（`app/test/logic/`），由 `tools/run-logic-tests.ps1` 统一跑；phase-45 补 BOM 修好。
### Lesson 「绿灯」也要问一句：**是谁在跑、跑的是不是同一份东西**。
### Preventive Rule 测试入口脚本本身要纳入验证（能报出总数与 `exit=0`）。（`项目记忆.md:426-427`、`:962-966`；commit `9fb0687`（phase-32）、`bcee9c8`（phase-45）；acceptance.md:99；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T4；[LESSONS.md](LESSONS.md) L8）

---

## F-013 文档漂移两例：v2 重写丢上屏 + 「未做」误记

> 合并登记：两例同属「文档/记录没跟着代码与资产走」。

### Task ① phase-72~74 v2 UI 重写；② 维护 ISSUE-056 记录准确性。
### Agent 未标注（ISSUE-065；ISSUE-056）。
### Attempt ① 1（回归引入 → phase-79 发现）；② 1（文档更正提交）。
### Failure ① **上屏回显丢失**：`setTitle`/`setStatus`/`setWidget` 实际**不上屏**（v1.1.0~v1.1.2），而文档记「上屏成立」；② **误记**：「值导入包别名 shim 未做」，实际**已随 phase-61 的 `assetVersion` 5 进资产**（`pi.tgz` 内 4 项）。
### Cause ① 重写时接线被丢掉，且**文档沿用了重写前的结论**；② 资产升级了，issue 里的「未做」没被回头清理 —— 负面记录**不会自己过期**。
### Fix ① phase-79 修复（v1.1.3 平板 / phase-81 手机复验 PASS）；② `cbfe9d8` 更正记录。
### Lesson 重写/升级之后**所有「此前成立」的结论都自动作废**，必须重新验证。
### Preventive Rule 大范围重写后强制重跑既有验收项；bump `assetVersion` 时回头核对所有「未做/待做」记录。（INDEX.md:198、:189；ISSUE-065；commit `47ed993`（phase-79）、`cbfe9d8`；[LESSONS.md](LESSONS.md) L16）

---

## F-014 结论未控制前提两例：可见性假象 + 前置状态

> 合并登记：两例同属「观测/结论缺一个前提条件」。

### Task ① 核对 `kimi-k2.6` 是否还在可选列表、能否从 picker 切回（ISSUE-063 D8）；② 定性「App 重启后引擎未自动拉起」（ISSUE-077）。
### Agent 未标注（ISSUE-063；ISSUE-077）。
### Attempt ① 1（未滚到底就下结论）；② 2（task-28 判「未拉起」→ task-30 更正）。
### Failure ① **误记**：实为返回 **32 项**、`kimi-k2.6` 是**第 13 行**，而手机竖屏 picker **单屏只显示 7 行** ⇒ 它在第 3 屏；② **说法被更正**：自动拉起**跟随 force-stop 之前的引擎状态**（Case A 2/2 拉起、Case B 2/2 保持停止）⇒ 属预期、**非缺陷**。
### Cause ① **没滚到底就判「不在列表」**（把「视口里没看到」当成「列表里没有」）；② 单次观测未控制**前置状态**。
### Fix ① phase-81 逐屏滚到底重新枚举并实际选中切回；② 不需代码修复；**次要发现**：`engine_active 标记 存在 · 重开自动拉起` 是**静态文案**，不能当拉起判据。
### Lesson 结论必须带上它依赖的**前提**：枚举类要说明范围与终止条件，状态类要说明前置状态。
### Preventive Rule 枚举结论必须说明**枚举范围与终止条件**；状态结论必须标注**前置状态**与重复次数。（[LESSONS.md](LESSONS.md) L11、候补 L20）

---

## F-015 phase-17 提交：`.gitignore` 漏匹配把 54.8MB 二进制提交进 git

### Task phase-17 提交（release APK 重打追平 + 沙盒残留清理）。
### Agent 未标注（`项目记忆.md:366-369`）。
### Attempt 1（提交后自查发现）。
### Failure `.gitignore` 的 `releases/*.apk` **不匹配** `*.apk.phase12.bak` ⇒ `git add -A` 把 **54.8MB 备份二进制**提交进 git。
### Cause 忽略规则按「交付物命名」写，而备份命名多了一层后缀 ⇒ 规则没覆盖到实际出现的文件名。
### Fix `git rm --cached` 撤销 + 补 `releases/*.bak`、`releases/*.apk.*` 规则（`19d19f2`）。
### Lesson `.gitignore` 规则要按**实际会出现的文件名**验证，不能只按「标准命名」写。
### Preventive Rule `releases/` 下任何新命名先查 `.gitignore` 再 `git add -A`。（[AGENTS.md](AGENTS.md) §5.2）

---

## F-016 ISSUE-056 扩展信任开关：纯 UI 摆设

### Task 实现扩展加载的信任开关（`--approve` / `--no-approve`）。
### Agent 未标注（INDEX.md:189；commit `56a61a0`（phase-58）；ISSUE-056）。
### Attempt 1（本地对照实验揭穿）。
### Failure **纯 UI 摆设**：开关只写了 UI、**没有接线** —— 对照实验证实无 `--approve` 时扩展**根本不加载**。
### Cause 先做了「用户看得见的那一半」（开关渲染 + 持久化），没做「真正生效的那一半」（把值传进引擎启动参数）。
### Fix phase-58 真实写 `--approve` / `--no-approve`；引擎页新增扩展可见性卡；phase-59 E2E 真机全通。
### Lesson 一个开关的「存在」不等于「生效」；UI 完成度会伪装成功能完成度。
### Preventive Rule 开关类改动必须配一个**能证伪的对照实验**（开/关各跑一次）。（[LESSONS.md](LESSONS.md) L5）

---

## F-017 phase-66 compact 回执「假成功」

### Task 让 compact 回执显示真实 token 差值。
### Agent 未标注（`项目记忆.md:1368-1374`、`:1397-1398`）。
### Attempt 1。
### Failure **假成功**：回执显示「压缩完成：~1626 → ~1626」（零收益），实为 pi 返回 `success=false`（`Nothing to compact`）而旧代码**不检查 `success`** 就显示「完成」。
### Cause compact 分支只读 `r['data']`、不检查成功位 —— 与 F-001 同一类错误的**重复出现**。
### Fix phase-67：`success=false` 显示真实错误；`Nothing to compact` 给友好文案「会话太小，无需压缩（未调用模型）」。
### Lesson 同一个「不检查 `success`」的错误出现了**至少两次** ⇒ 它已经不是偶然，而是模式。
### Preventive Rule 所有 RPC 调用一律校验成功位（`r['success'] != true` 即失败）。（`项目记忆.md:1368-1374`、`:1397-1398`；ISSUE-061:32-34、:104-105；acceptance.md:211；commit `f72bfb1`（phase-67）；[LESSONS.md](LESSONS.md) L1；本文件 F-010）

---

## F-018 phase-69 真机自动化误操作：把 `/uidemo` 当普通消息发出

### Task phase-69 真机自动化验证（compact 相关）。
### Agent 未标注（`项目记忆.md:1440-1441`）。
### Attempt 1（误操作后立即中止并说明）。
### Failure **误操作事故**：自动化把 `/uidemo` 当**普通消息**发出，触发一次**真实回合**（bash `grep`），会话 +8 条 ≈ **+$0.005**。
### Cause 本地命令（`/` 开头）本应被 App 拦截、永不发给模型；脚本在错误的输入态下把斜杠命令当正文投递。
### Fix 已中止并向用户说明；费用如实登记。
### Lesson 真机自动化脚本可能**产生真实副作用与真实费用** —— 它不是一个只读探针。
### Preventive Rule 自动化前先确认输入态；涉及真实模型调用的步骤要显式标价并限定次数。（[AGENTS.md](AGENTS.md) §5.1）

---

## F-019 未修项（如实登记，不粉饰）

### Task 登记「已定性但未修」的开放缺陷。
### Agent 未标注（INDEX.md）。
### Attempt 登记类（非单次尝试）。
### Failure 仍未修：① **ISSUE-068** 默认模型 `opencode-go/kimi-k2.6` 被**网关**下架 → 手机空会话首条消息 410（$0.00 不计费）；**最终归因**：同 id 在 `moonshotai-cn` 正常回 `OK` ⇒ 网关侧下架，真因是随包资产内置默认表过期。② **ISSUE-074** 出厂默认模型 `deepseek/deepseek-v4-flash` 在官方目录中**不存在**；已定性**无功能影响**（解析为 `deepseek-v4-pro`、正常回复），只剩观感不一致。③ **ISSUE-075 同族**：`forkFrom`/`cloneSession`/`exportHtml`/`set_session_name`/`renameCurrent` 仍不校验 `success`。
### Cause ① 候选处置**未拍板**；② 属观感问题、优先级低；③ phase-86 只覆盖了 `switchSession`/`newSession`/`_continue` 三处。
### Fix 未修（待拍板 / 待排期）。**不得**写成「已解决」。
### Lesson 「未修」必须显式登记并带**最终归因** —— 否则下一个人会从零重新排查一遍。
### Preventive Rule 开放项一律登记到 [TODO.md](TODO.md)，注明「未修 + 归因 + 候选处置」。
> 已更正：原「ISSUE-072 未修」→ 现「**已修 + 真机 PASS（phase-85，v1.1.8/120）**」（INDEX.md:205；`progress.md:1946`）

---

## F-020 phase-86 内置 npm 交付：HEAD ↔ 产物差异

### Task phase-86 交付 v1.1.10/122（含内置 npm，O8）。
### Agent 未标注（INDEX.md:211）。
### Attempt 1（如实登记差异）。
### Failure **HEAD ↔ 产物差异**：`extractNpm` 的**降级修正**发生在 v1.1.10 构建**之后** ⇒ 交付的 v1.1.10 APK 内仍是旧写法（该路径在包内 `npm.tgz` 存在时不可达），随**下一版**交付。
### Cause 「构建 → 发现结构性缺陷 → 修 → 但没重打」的时序错位；交付物一旦冻结，其后的源码修正就不在包里。
### Fix 结构性修复（降级移入 `extractNpm` 方法体，所有调用点自动继承）；差异**如实登记**。
### Lesson 构建完成后的任何源码修正，都必须显式回答：**「这个修正进包了吗？」**
### Preventive Rule 构建后的修正要么重打、要么登记「随下一版交付」。（INDEX.md:211；acceptance.md:99、:213；commit `9539fde`（phase-86）；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T2、T10）

---

## 规范依据（standards.txt）

模板与定位来自 `standards.txt` §6「甚至可以加一个 FAILURES.md」（原文 `:253-305`）：小节名 `### Task / ### Agent / ### Attempt / ### Failure / ### Cause / ### Fix / ### Lesson / ### Preventive Rule` **逐字取自该节示例**（原文 `:263-287`），条目编号沿用 `## F-001` 形式（原文 `:263`）。
Harness 闭环 = `Task → Failure → Diagnosis → Fix → Lesson → Rule → Future Agent automatically avoids it`（原文 `:289-305`）。
文末职责表中本文件一行 = 「FAILURES.md ｜ AI以前失败过什么 ｜ Agent复盘时」（原文 `:320`）；三者关系树中与 [LESSONS.md](LESSONS.md)、[TROUBLESHOOTING.md](TROUBLESHOOTING.md) 并列，共同指向 [DECISIONS.md](DECISIONS.md) 与 [AGENTS.md](AGENTS.md)（原文 `:150-164`、`:198-210`）。
