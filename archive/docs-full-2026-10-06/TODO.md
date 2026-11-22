# TODO.md — 下一步做什么

> **记录什么**：开放 issue、待拍板项、阻塞与验收标准 ｜ **AI 什么时候读**：开始任务时（`standards.txt` 职责表）
> 本文件只写「还没做完的事」；已完成的时间线一律去 [CHANGELOG.md](CHANGELOG.md)（单一权威源，见 [AGENTS.md](AGENTS.md) §5.5）。
> 生成：2026-10-06 ｜ 素材源：`pipocket/issues/INDEX.md`（216 行）、`pipocket/docs/acceptance.md` §6「未闭环项」（`:210-229`）、`pipocket/docs/progress.md`（2419 行）
> 过时/矛盾记录的复核依据：`_scratch/standards-reorg/VERIFY-STALE.md`（v1 冻结，22 条 S1–S7 + A-00~A-14）与 `_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md`（6 条 A-15~A-20）。
> 判定纪律：矛盾记录**以最新且可验证的一方为准**，另一方进 §6「已更正登记」；无法判定的标 `[待核实]`。
> 每条三要素：**【做什么】【验收标准】【被什么阻塞】** + `（来源：…）`。

## 0. 当前阻塞（一句话）

**无唯一外部阻塞。** 历史上的「等用户 API key」已由 phase-39/64/76/81/84 分批解除，设备凭证基线为 3 家（`opencode-go` / `moonshotai-cn` / `deepseek`）；剩余阻塞只有三类：**未拍板**（路线选择）、**未执行的真机复现**（有界原则主动推迟）、**主动降级为可选**。
（来源：`pipocket/issues/INDEX.md:44,46`；`pipocket/docs/acceptance.md:216`（O7）；`_scratch/standards-reorg/VERIFY-STALE.md:84-91`（S5））

## 1. 未修缺陷 / 未闭环机制（按优先级）

> 本节**只含开放项**；已闭环项（含 ISSUE-072）一律在 §6 登记，不得回流到本节（`VERIFY-STALE.md:115-122` A-01）。

### A1｜默认模型被 opencode-go 网关 410 下架（ISSUE-068）【P0 · 未修】
- **【做什么】**三条候选**并列未拍板**：① 资产侧改内置默认表 `defaultModelPerProvider["opencode-go"]`：`kimi-k2.6` → 目录里已有的 `kimi-k2.7-code`，bump `assetVersion` + 重打 APK（顺带整表复核 7 处指向 `kimi-k2.6` 的表项）；② App 侧对 `410 ModelDeprecated` 友好归因 + 一键切到可用模型；③ 设置页显式区分「默认供应商/模型」与「实际生效模型」。
- **【验收标准】**`[ ]` 空会话（开箱默认路径）首条消息不再吃 410，或失败时出中文引导 + 可一键切换；`[ ]` `kimi-k2.7-code` **真机实跑一次成功**（当前只证「在目录里、可见可选」）；`[ ]` 若走资产侧：`assetVersion` 已 bump 且老设备升级提示条按 ISSUE-032 口径出现。
- **【被什么阻塞】**无外部阻塞（发现类）；**卡在未拍板** —— 先重打资产还是先做 App 侧兜底。
- （来源：`pipocket/issues/ISSUE-068.md:1,122-127,133-147,149-160`；`pipocket/issues/INDEX.md:201`；`pipocket/docs/acceptance.md:223`（O13）；「未修」标记经复核**正确**，见 `VERIFY-STALE-ADDENDUM.md:60`）

### A2｜出厂默认模型 `deepseek/deepseek-v4-flash` 不存在（ISSUE-074）【P1 · 未修】
- **【做什么】**改出厂 `app/assets/engine/settings.json` 的 `defaultModel` 为目录中真实存在的 id（`deepseek-flash` 或 `deepseek-v4-pro`），**或**设置页对该行做「解析后回显」/加说明。
- **【验收标准】**`[ ]` 设置页显示的默认值与新建会话 chip 实际生效值一致（或明示差异）；`[ ]` 不改动老设备已被用户改过的值（保持 `_ensurePiHome()` 的 write-if-missing 语义）。
- **【被什么阻塞】**无；已定性「**无功能影响、仅观感**」，**修法未拍板**。
- **【未验证】**解析/回退发生在 App 侧还是 pi 侧；「全新安装」对照未做。
- （来源：`pipocket/issues/ISSUE-074.md:1-5,10-22,24-35,46-52,54-60`；`pipocket/issues/INDEX.md:207`；`pipocket/docs/acceptance.md:227`（O17））

### A3｜compact 大会话 stall 维持「不可判定」（ISSUE-061）【P1 · 未证实/未否定】
- **【做什么】**用 **Phase-4 诊断面**（已实现、默认关：`engine_log.dart:127-138`、`engine_service.dart:268/448/535-547/557-562/596-601`）在 **>20k tokens 大会话**上做 stall 复现与/或跨供应商对照。
- **【验收标准】**`[ ]` 拿到「请求已发出 → 收到响应帧」的端到端时间差，或明确判定 stall/成功；`[ ]` 未完成前**不得**在任何文档写「stall 已解决」。
- **【被什么阻塞】**口径已更正（见 §6 N7）——「Phase-4 诊断版未获批准」是旧口径；phase-86 用户已批准并实现、1% 小会话真机落盘 4 行 PASS。**剩余阻塞 = `>20k` 大会话复现「未执行」**（有界原则），且已知 abort（3 次，3–5 秒客户端中止）在 logcat/诊断包**均无痕**。
- （来源：`pipocket/issues/ISSUE-061.md:7-21`；`pipocket/issues/INDEX.md:194`；`pipocket/docs/acceptance.md:9,212`（O12））

### A4｜内置 npm 的降级修正未随 v1.1.10 交付（ISSUE-078）【P1 · 随下一版】
- **【做什么】**把「npm 解压失败不连累 pi 安装」的降级做进 `extractNpm` 方法体（结构性修复）**随下一版 APK 交付**；并决定是否实施可选瘦身（删 npm 包内 `docs/`+`man/`，省 548,388 B / −16.2%）。
- **【验收标准】**`[ ]` 下一版 APK 内含新写法（`engine_setup.dart:216` 方法体内降级）；`[ ]` 交付说明标注 v1.1.10 内为旧写法、该路径在 `npm.tgz` 存在时**不可达**。
- **【被什么阻塞】**无；**修正发生在 v1.1.10 构建之后**，只能随下一版走。
- **【未验证】**npm 落盘后权限/可写性；修正后的降级路径（需构造「漏打 npm.tgz 的包」）；`git:`/`https:`/`ssh:` 来源仍不可用。
- （来源：`pipocket/issues/INDEX.md:211`；`pipocket/docs/acceptance.md:213`（O8））

### A5｜同族：多个会话 RPC 仍不校验 `success`（ISSUE-075 未修同族）【P2 · 未修】
- **【做什么】**`forkFrom` / `cloneSession` / `exportHtml` / `set_session_name` / `renameCurrent` 补 `_ensureRpcOk` 同口径校验（`session_manager.dart` 已有 `_rpcSucceeded` 机制）。
- **【验收标准】**`[ ]` 任一失败时 UI 有可见反馈（toast/错误卡），不再静默 no-op；`[ ]` 逻辑测试覆盖失败分支。
- **【被什么阻塞】**无；登记为 ISSUE-075 的「未修同族」（主体已于 phase-86 修复并真机 PASS）。
- （来源：`pipocket/issues/INDEX.md:208`；`pipocket/docs/acceptance.md:229`（O19））

### A6｜残余：「prompt 级错误行落盘」新项未立（ISSUE-073 第一部分）【P2 · 登记缺口】
- **【做什么】**按 phase-86 拍板口径，把「prompt 级失败（`stopReason=error` / `errorMessage` / HTTP 状态）不落引擎日志」**另立新项并如实标注「实测未达成」**；并登记 `[未验证]`：非自检类失败（聊天 prompt 失败）是否同样不落盘。
- **【验收标准】**`[ ]` 新 issue 正文含三要素与「实测未达成」标注；`[ ]` ISSUE-034 验收口径已限定为「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」。
- **【被什么阻塞】**无（登记动作）；**代码不改是用户拍板结论**，不得反向改码。
- （来源：`pipocket/issues/ISSUE-073.md:3,13-14,39-45,47-50`；`pipocket/issues/INDEX.md:206`；`pipocket/docs/acceptance.md:226`（O16）；`pipocket/docs/progress.md:2237-2238`（拍板原文））

### A7｜无障碍（TalkBack）全面覆盖 【P2 · 主动降级为可选】
- **【做什么】**自绘控件（`ModelChip` / `ThinkingCard` / 工具卡折叠头 / 状态点）补 `Semantics`/`Tooltip`，并把覆盖面从「关键控件」扩到核心路径全覆盖 + TalkBack 走查。
- **【验收标准】**`[ ]` TalkBack 下「连接 → 建会话 → 提问 → 看工具调用 → 切模型」可朗读可操作；`[ ]` 与 ISSUE-037 已做的关键控件补齐不重复。
- **【被什么阻塞】**主动降级为可选（`docs/acceptance.md` O7），**需拍板做不做**。
- （来源：`pipocket/issues/INDEX.md:153-154`；`pipocket/docs/acceptance.md:216`（O7）；`pipocket/docs/progress.md:563-568`）

### A8｜SAF 单目录授权 【P3 · 降级可选】
- **【做什么】**给不愿开 `MANAGE_EXTERNAL_STORAGE` 的用户提供 SAF 单目录授权路径（需 URI→路径转换；非 primary volume 不可靠）。
- **【验收标准】**`[ ]` 单目录授权下 GUI 入口与 `/cd` 两条入口都能进入该目录且**共用同一个 `enter(path)`**（不得漂移成「按钮能进、命令进不去」）。
- **【被什么阻塞】**主动降级为可选（ISSUE-029 阶段 3）；评审明确「**不为 Play 上架改 SAF**」（当前自签名侧载，`pipocket/docs/app-improvement-plan-2026-09-21.md:312`）。
- （来源：`pipocket/issues/ISSUE-029.md:278,302,454,477`；`pipocket/issues/INDEX.md:51,153`；`pipocket/docs/progress.md:566`）

### A9｜会话列表按当前工作区过滤/分组 【P3 · 未做】
- **【做什么】**会话页按 cwd（会话头行 `header.cwd`）过滤或分组。
- **【验收标准】**`[ ]` 切换工作区后会话列表筛选正确；`[ ]` 不破坏既有「列表/继续/新建/删除/重命名/分叉/克隆/导出」七项操作。
- **【被什么阻塞】**未做（主动降级），**需拍板排期**。
- （来源：`pipocket/issues/ISSUE-029.md:279,302`；`pipocket/docs/progress.md:2218`；`pipocket/issues/INDEX.md:51`）

### A10｜平板横屏展开态死区未测（ISSUE-076 残余）【P3 · 未验证】
- **【做什么】**在平板**横屏 + 日志卡展开态（400dp）**下量化内层滚动死区占比，并取 `wide` 右列 `EnginePane` 的设备侧 `scrollable` 计数。
- **【验收标准】**`[ ]` 给出死区 % 与「页面可正常回顶」判据（对照手机展开态 56.0%、平板竖屏 9.0%、横屏 13.6%）；`[ ]` 结论与本 issue 的 `no-change` 定性不冲突（不得据此改 `ScrollController`/`physics`）。
- **【被什么阻塞】**需真机（非代码问题）；ISSUE-076 已判 **不需要代码修复**。
- （来源：`pipocket/issues/ISSUE-076.md:222-237`；`pipocket/issues/INDEX.md:209`）

## 2. 未验证 / 需补证据（非缺陷，需补齐或明确终态）

| # | 项 | 【做什么】 | 【验收标准】 | 【被什么阻塞】 | 来源 |
|---|---|---|---|---|---|
| B1 | ISSUE-071 F2b 缺 key 大小写 | 构造 `No API key for <provider>/<model>`（小写 k）真机或本地 RPC 场景 | `[ ]` hero 出「未配置 API Key」+「前往供应商设置 →」，不落兜底；或明确登记「单测覆盖即终态」 | **不可验证**：设备 3 家凭证齐全，构造缺 key 需删用户凭证（**禁止操作**） | `INDEX.md:204`；`ISSUE-071.md:18-34` |
| B2 | ISSUE-071 F2c 410 落兜底 | 在真实 410 场景下确认新分支命中 | `[ ]` 410 出「该模型已被供应商下架或不可用 → 到设置·模型改选」而非兜底 | 依赖 **A1 未修** ⇒ 无真机触发场景 | `ISSUE-071.md:35-47` |
| B3 | ISSUE-071 F2d-2 `unknown model` | 保留预防性分支，等真机样本 | `[ ]` 若修 A2 后仍无样本，登记「保留但无真机触发样本」 | 真机无对应场景（task-10/15 两次确认） | `ISSUE-071.md:67-74` |
| B4 | ISSUE-071 附节：abort/取消类映射 | 候选（未拍板）：把 `Request was aborted`/`terminated` 映射为「已中止」 | `[ ]` hero 不再落兜底 `请求失败。`（`原始错误：…` 保留） | **未拍板**；三处 compact abort 已留档 | `ISSUE-071.md:106-112` |
| B5 | ISSUE-077 marker 读写时机 | 用 debug 验证包 + `run-as` 验证 `engine_active` marker 真实读写时机 | `[ ]` 有设备级证据；`[ ]` 静态文案「存在 · 重开自动拉起」不再被当作拉起判据（或改动态） | release 无 `run-as`；文案问题**未修、未单独立项** | `ISSUE-077.md:3-11`；`INDEX.md:210` |
| B6 | ISSUE-077 自愈路径 | 补「引擎运行中被系统杀」路径实测（属 ISSUE-050 域） | `[ ]` 给出该场景下自动恢复判据 | 未测（本轮只做 force-stop 对照实验 Case A/B 各 2 次） | `INDEX.md:210` |
| B7 | ISSUE-067/070/072 手机侧失败态 | 手机侧失败态覆盖路径复测 | `[ ]` 手机档统计条/回执在失败态下的行为有证据 | 手机侧未复测。**注：ISSUE-072 主体已修并真机 PASS（见 §6-N1），本条只指其「手机档未在 v1.1.8 复测」这一残余**，非缺陷未修 | `ISSUE-072.md:170-171`；`INDEX.md:200,203` |
| B8 | ISSUE-065/066 手机侧残余 | 「竖屏 360dp 同卡」已补；剩手机侧清除语义、停引擎清空落点、helper 无 `npm:@foo/bar` 逐字断言 | `[ ]` 三项各有真机证据或明确放弃 | 只有平板证据 | `INDEX.md:198-199` |
| B9 | v1.1.10 的「APK ↔ HEAD」全量对账 | 重做 phase-48/84 那套逐文件 mtime 反查 | `[ ]` 全量对账有结论 | 未做（phase-86 只做了源码冻结校验 + 产物 sha256 复核） | `docs/acceptance.md:222`（O1） |

## 3. 待用户拍板项（判断题，非填空题）

| # | 待拍板 | 候选 | 影响 | 来源 |
|---|---|---|---|---|
| C1 | ISSUE-068 先走哪条路 | ① 重打资产 / ② App 侧兜底 / ③ 设置页区分「默认 vs 实际生效」 | 决定 A1 的开工顺序；三者互不排斥 | `ISSUE-068.md:133-147` |
| C2 | ISSUE-069 已修但**代价是否接受** | 已修（phase-86）：IME 态单击目标 ≈**24dp×20dp**（正常态 44dp×20dp），**低于 Material 48dp 建议值** | 如接受则关闭；如不接受需另行设计紧凑轨道 | `INDEX.md:202`；`acceptance.md:224`（O14） |
| C3 | ISSUE-074 修法 | ① 改出厂 `settings.json` 默认值 / ② 设置页解析后回显 / ③ 保留现状仅加说明 | 仅影响观感一致性 | `ISSUE-074.md:46-52` |
| C4 | 无障碍与 SAF 是否排期 | 做 / 继续降级为可选 | 影响 O7 两项是否长期挂账 | `docs/acceptance.md:216`（O7） |
| C5 | abort 类错误是否改映射 | 做 / 不做（B4） | 影响 compact abort 的文案可读性 | `ISSUE-071.md:106-112` |
| C6 | npm 资产是否瘦身 | 删 `docs/`+`man/`（省 548,388 B / −16.2%） / 不动 | APK 体积 vs 完整体验 | `INDEX.md:211` |

## 4. 工作区结构残余（**非代码缺陷**，与 §1 分开）

> 均为 2026-10-06 实测事实；受「不删任何文件」纪律约束。
> 来源（统一）：Lead shell 实测 + `_scratch/standards-reorg/notes-scribe-plan.md` §5 独立复核 + `VERIFY-STALE.md` A-09/A-12。
> **状态（2026-10-06 结构整理后）**：**D2 / D3 / D4 已办**（用户拍板「建规范根结构 + 归位散落项」，全部为**移动不删**、字节与文件数守恒）；**仍待拍板：D1、D5**。

### 4.1 已办（2026-10-06 —— 移动不删，字节/文件数守恒）

| # | 项 | 处置结果（实测） | 验收 | 来源 |
|---|---|---|---|---|
| **D2** ✅ | 根 `node_modules/` 孤儿目录 | **已移入** `archive/node_modules-orphan-2026-10-06/`（**1 文件 / 62 B**，仅 `.bin/dart.cmd`）；「根目录无 `package.json`」这一事实不变 | `[x]` 归属明确（归档项，非项目资产） | [archive/README.md](archive/README.md):19（A6） |
| **D3** ✅ | 根 `ui-out.txt`（6578 B） | **已归位** `archive/ui-out-2026-09-20.txt`（**6578 B**）；内容为早期 uiautomator dump（含 `package="com.pipocket.pipocket"`、`桥接 v0.1 · pi 0.85.1`） | `[x]` 十文档不做正文引用 | [archive/README.md](archive/README.md):18（A5，批次 B2） |
| **D4** ✅ | 工具目录归属 | `archify-out/` → `docs/architecture/`（**4 文件 / 1,648,523 B**）；`.qoder-credits/` → `.tools/qoder-credits/`（**17 文件 / 2,307,592 B**）；`.pi/pi-agent-ide/`（4 JSON）与 `.workbuddy/memory/`（3 文件）**原地保留**并已在 [PROJECT.md](PROJECT.md):106-108 声明职责 | `[x]` 声明落盘；`[x]` 引用 `docs/architecture/` 产物时按 A-11/A-15 校正 `assetVersion` 5 → **6** | [PROJECT.md](PROJECT.md):106-108；[archive/README.md](archive/README.md) |

### 4.2 仍待拍板

| # | 项 | 【做什么】 | 【验收标准】 | 【被什么阻塞】 |
|---|---|---|---|---|
| D1 | `_scratch/` 实有 **30,029 个文件 / 49 个顶层子目录 / ≈2.07 GB**（2026-10-06 实测；该数随证据新增而**递增**，十文档引用宜写「3 万余」而非硬编码） | 只增不删，仅补索引（`_scratch/README.md` 已是目录地图）；后续是否物理分区/打包 | `[ ]` 十文档引用 `_scratch/` 一律「索引 + 指针」（数字不硬编码）；`[ ]` 若分区，证据链引用仍可达 | **用户拍板**（本轮口径：只增不删） |
| D5 | `pipocket/` 的 git 边界 | 记录事实：工作区根**不是** git 仓库，`pipocket/` 才是 ⇒ 根十文档**不受版本控制** | `[ ]` [PROJECT.md](PROJECT.md) 已写明该边界与后果 | **用户拍板**（「pipocket 零改动」的必然结果） |

> 已更正（2026-10-06）：原记录「根 `ui-out.txt`（6578 B）**无归属**」→ 现「**归属已明确**：根 `项目记忆.md:104-106` 记其为经用户确认保留的一次性工具输出（同批保留项还有 `.gradle-home` 依赖缓存与 npm 的 `git.cmd` 垫片），**不是项目文档**，十文档不做正文引用」（依据：`_scratch/standards-reorg/VERIFY-STALE.md:216-223` A-12）。
> 已更正（2026-10-06）：原记录「A-12 建议不搬入 archive/，如需彻底归档由用户终检拍板」→ 现「用户于结构整理时拍板归位到 archive/（批次 B2）」（依据：用户 2026-10-06 追加要求「所有文件和文件夹也要按 standards 结构整理」）。
> 已更正（2026-10-06）：原记录「`_scratch/**` 1865 个一次性证据」→ 现「**30,029 个文件 / 49 个顶层子目录**（2026-10-06 实测；阶段 0 为 30,024，本会话新增 5 份 `standards-reorg/` 证据后递增）」（依据：Lead 2026-10-06 shell 复测；本轮 glob 独立复核 `Showing 100 of 30029 paths`；`_scratch/standards-reorg/VERIFY-STALE.md:187-196` A-09；`_scratch/README.md`）。原「**42 个顶层子目录**」系 Lead **口述的未实测数字，已作废**（实测 49）。

## 5. 文档体系维护待办

| # | 待办 | 【验收标准】 | 来源 |
|---|---|---|---|
| E1 | 归档后引用核对：`archive/README.md` 来源→去向映射完整，根文档指向 `archive/standards-原文-2026-10-06.txt` 的链接可达 | `[ ]` 十文档互链无死链；`[ ]` 旧文档无丢失 | `_scratch/standards-reorg/00-SPEC.md:24-28,112-113`；`VERIFY-STALE-ADDENDUM.md:18-25`（A-16） |
| E2 | 「已更正」口径回填：ISSUE-072（INDEX 过时）、ISSUE-061（Phase-4 已批准并实现）、ISSUE-024（状态不明 → phase-84 PASS）、ISSUE-073（两项均已处置）、ISSUE-034（INDEX「口径待拍板」→ 已拍板） | `[ ]` 各文档口径一致，无「INDEX 说未修、正文说已修」类矛盾 | 本文件 §6；`VERIFY-STALE-ADDENDUM.md:54-69`（A-20） |
| E3 | 单一权威源纪律：进度只写 [CHANGELOG.md](CHANGELOG.md)（+ `pipocket/docs/progress.md` 过程明细） | `[ ]` TODO 只写开放项与拍板项，不写已完成时间线 | [AGENTS.md](AGENTS.md) §5.5 |
| E4 | 每次任务收尾的 lessons 复盘动作固化（`TROUBLESHOOTING → LESSONS → 是否升级 AGENTS.md`） | `[ ]` 每次收尾按此执行并登记残余到本文件 | [AGENTS.md](AGENTS.md) §5.5；`archive/standards-原文-2026-10-06.txt:215-249,330-332` |
| E5 | `pipocket/docs/rpc-probe.md` 版本口径回填（仍写 pi 0.85.1 / Node 24.21.0；「尚未实测」7 项多数已补齐） | `[ ]` 文档标注实测版本与已补齐项，或明确「历史留档」 | `pipocket/docs/rpc-probe.md:3,66-74`；`VERIFY-STALE.md:178-185`（A-08） |
| E6 | `INDEX.md` 状态标记口径统一为五档（**未修 / 已修 PASS / 已定性非缺陷 / 已证伪 / 不可判定**），消灭「待拍板 / 状态不明」这类无时点标记 | `[ ]` 全文 19 处状态标记逐条落到五档之一 | `VERIFY-STALE-ADDENDUM.md:54-69`（A-20） |

## 6. 已更正登记（**不得**再列为开放项）

> 覆盖面依据（auditor 系统扫描）：`INDEX.md` 全文 **19 处**状态标记中，**真错 2 处**（`:205` ISSUE-072、`:113` ISSUE-024）、**过时 1 处**（`:137` ISSUE-034）、其余 **16 处经对照无误**（`VERIFY-STALE-ADDENDUM.md:54-69` A-20）。

| # | 项 | 最新事实 | 过时记载 | 来源 |
|---|---|---|---|---|
| N1 | **ISSUE-072**（聊天页统计条独立 SP 读方 F3） | ✅ **已修 + 真机 PASS（2026-09-29 phase-85，v1.1.8/120）**：`chat_page.dart` +38/−4，订阅共享 `engineSelfTestReceipt` + 冷启动仅进程内无值时 SP 播种 + 统计条 32 字符截断；七条判据全 PASS；v1.1.10/122 复验不回归 | `INDEX.md:205` 仍记「⚠️ 未修（登记类）」⇒ **唯一一处真矛盾** | `ISSUE-072.md:3,106-160`；`acceptance.md:225`（O15）；`VERIFY-STALE.md:115-122`（A-01） |
| N2 | ISSUE-069（横屏 IME 覆盖左 rail） | ✅ 已修 + 真机 PASS（phase-86；观测版 v1.1.9/121 / 交付版 v1.1.10/122） | `INDEX.md:202` 的历史「未修、未定性」段 | `acceptance.md:224`（O14） |
| N3 | ISSUE-073 两项（F4 / D-C） | ✅ 均已处置：F4 改验收口径、不改代码；D-C 已修 + 21 断言源码契约测试 | `INDEX.md:206`「两项均未修」为**已标注的历史段** | `ISSUE-073.md:3`；`progress.md:2237-2238` |
| N4 | ISSUE-075（会话行点击静默 no-op） | ✅ 已修 + 真机 PASS（phase-86）；**归因更正**：原判据（dump 字节数相同）测不到颜色高亮 | 历史「未修」段落标为历史 | `INDEX.md:208`；`acceptance.md:229`（O19） |
| N5 | ISSUE-076（引擎页无法滚回顶部） | ❌ **已证伪**：真实机制 = 起手点落在日志卡内层滚动区；`Change Necessity: no-change` | 不得再按原结论改 `ScrollController`/`physics` | `INDEX.md:209`；`ISSUE-076.md:222-237` |
| N6 | ISSUE-077（App 重启后引擎未自动拉起） | ✅ **非缺陷**：自动拉起跟随 force-stop 前的引擎状态（Case A 2/2 拉起、Case B 2/2 保持停止） | 原「缺陷」登记为历史 | `ISSUE-077.md:3-11` |
| N7 | ISSUE-061 的「Phase-4 诊断版未获批准」 | ⚠️ **口径过时**：phase-86 已批准并实现 + 真机 PASS（默认关）；仅 stall 定性仍「不可判定」（开放项见 §1-A3） | `ISSUE-071.md:117-118`、`ISSUE-061.md:13` 的「不需要/未批准」口径 | `ISSUE-061.md:17-21`；`INDEX.md:194` |
| N8 | ISSUE-024「外部阻塞一个 API key」 | ⚠️ **已解除**：卡点不在 key 而在供应商目录缺项；phase-84 真机真 key 回归 PASS | `INDEX.md:113-114`「状态不明」；根 `项目记忆.md` 多处 | `INDEX.md:44-46`；`VERIFY-STALE.md:93-100`（S6） |
| N9 | O8 / `npm:` 来源 | ✅ 已实现 + 真机端到端 PASS（v1.1.10/122）；原 `spawn npm ENOENT` 已消除 | 旧口径「`npm:` 不可用」标为历史 | `acceptance.md:213`（O8）；`INDEX.md:211` |
| N10 | ISSUE-022 六项在线回归 | ✅ 已由 phase-64/76/81 分批完成 | 「共 6 个验收项待执行」为历史 | `INDEX.md:110-114` |
| N11 | ISSUE-034「错误行落盘」验收口径 | ✅ **已拍板（2026-09-29 phase-86）**：**改验收口径、不改代码** —— PASS 只指「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」 | `INDEX.md:137` 仍写「口径**待拍板**」 | `pipocket/docs/progress.md:2237-2238`；`VERIFY-STALE-ADDENDUM.md:64-67`（A-20-1） |

> 已更正（2026-10-06）：原记录「ISSUE-072 … ⚠️ **未修**（登记类）」→ 现「**已修 + 真机 PASS**（2026-09-29 phase-85，v1.1.8/120；`chat_page.dart` +38/−4，统计条改订阅共享 `engineSelfTestReceipt` + 32 字符截断，七条判据全 PASS），v1.1.10/122 复验不回归」（依据：`pipocket/docs/acceptance.md:225`（O15）；`pipocket/issues/ISSUE-072.md:3,106-160`；`_scratch/standards-reorg/VERIFY-STALE.md:115-122`）。
> 已更正（2026-10-06）：原记录「Phase 4 诊断版**仍不需要 / 未获批准**，挂起」→ 现「**phase-86 用户已批准并实现** Phase-4 诊断面（compact 请求/响应帧 + pi 侧 `compaction*` 帧，**默认关**）并真机 PASS（一次真实 compact 落盘 4 行）；**但 stall 定性一字未变 —— `>20k` 大会话复现未执行 ⇒ 仍「不可判定」**，不得写成「已解决」」（依据：`pipocket/issues/ISSUE-061.md:17-21`）。
> 已更正（2026-10-06）：原记录「ISSUE-024 自身的真 key 回归仍**状态不明**」→ 现「**已 PASS**：2026-09-28 phase-84 平板真机（v1.1.6/118），设备 3 家凭证，`moonshotai-cn/kimi-k2.6` 发最小消息回复 `OK`（8.5s，无 401）」（依据：`pipocket/issues/INDEX.md:46`；`_scratch/standards-reorg/VERIFY-STALE.md:93-100`）。
> 已更正（2026-10-06）：原记录「ISSUE-034『错误行落盘』口径**待拍板**」→ 现「**已拍板**：F4 **改验收口径、不改代码**；『prompt 级错误行落盘』另立新项并如实标注『实测未达成』」（依据：`pipocket/docs/progress.md:2237-2238`；`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md:64-67`）。

## 规范依据（standards.txt）

本文件的职责定位来自 `standards.txt` 文末职责表：**`TODO.md` = 下一步做什么 / AI 什么时候读：开始任务时**（规范原文已归档为 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt):321；工作区根不再保留同名 `standards.txt`，见 `_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md:27-34` A-17）。配套约束来自同文 §5「踩坑生命周期」——「可复现问题」在走完 TROUBLESHOOTING → LESSONS 后若判定**不会再次发生**，其残余必须「登记 TODO」（原文 `:236-238`），本文件即该登记面；以及 §6 FAILURES.md 的 `Preventive Rule` 精神（原文 `:286-287`）——未闭环项必须留下可验收的判据，而不是只留一句「待办」。本文件与 [PROJECT.md](PROJECT.md)（项目是什么）、[CHANGELOG.md](CHANGELOG.md)（做过哪些修改）、[RESEARCH.md](RESEARCH.md)（外部研究资料）互链，保持单一权威源（进度不在此复述，见 [AGENTS.md](AGENTS.md) §5.5）。
