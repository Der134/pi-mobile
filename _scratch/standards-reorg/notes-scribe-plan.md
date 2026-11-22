# notes-scribe-plan（T4 阶段一只读侦察笔记）

> owner：`scribe-plan` ｜ task：`task-4` ｜ 阶段：**阶段一（只读侦察，T1 未完成）** ｜ 生成：2026-10-06
> 依据：`_scratch/standards-reorg/00-SPEC.md`（冻结规范）｜ 写盘边界：本文件 + 阶段二才写的 `TODO.md` / `RESEARCH.md`
> 纪律：只读侦察，**未写任何根目录文档**；`pipocket/**` 零改动。

---

## 0. 本阶段结论速览

1. 根目录当前**尚无** `TODO.md` / `RESEARCH.md`（`glob *.md` 全量 145 条已核），两份为新建。
2. TODO 的「当前阻塞」结论：**无唯一外部阻塞**——「等用户 API key」已被 phase-39/64/76/81/84 分批解除（`00-SPEC.md:88` S5）；
   phase-24/46/83 的凭证基线为「已配置 3 家」（`opencode-go` / `moonshotai-cn` / `deepseek`）。
3. **发现一处 INDEX ↔ issue 正文矛盾（重要）**：`pipocket/issues/INDEX.md:205` 记 ISSUE-072「⚠️ 未修」，
   而 `ISSUE-072.md:3` 与 `docs/acceptance.md` §6 O15（`:225`）均记 **已修 + 真机 PASS（v1.1.8/120）**。
   ⇒ 按 SPEC §2.5「以最新且可验证的一方为准」，**ISSUE-072 不得列入 TODO 开放项**，只作「已更正」登记。
4. 同类需按最新方判定的还有 ISSUE-061 的「Phase-4 诊断版未获批准」——该口径**已过时**（phase-86 已批准并实现 + 真机 PASS），
   stall 定性仍为「不可判定」。详见 §1-A3。

---

## 1. TODO 开放项清单（三要素 + 状态 + 来源）

### A. 未修缺陷 / 未闭环机制（按优先级）

#### A1｜ISSUE-068 默认模型被 opencode-go 网关 410 下架 【P0，未修】
- **做什么**：三候选（并列未拍板）——① 资产侧改内置默认表 `defaultModelPerProvider["opencode-go"]`：`kimi-k2.6` → 目录里已有的 `kimi-k2.7-code`，并 bump `assetVersion` + 重打 APK（顺带整表复核 7 处指向 `kimi-k2.6` 的表项）；② App 侧对 `410 ModelDeprecated` 友好归因 + 一键切到可用模型；③ 设置页显式区分「默认供应商/模型」与「实际生效模型」。
- **验收标准**：`[ ]` 空会话（开箱默认路径）首条消息不再吃 410，或失败时出中文引导 + 可一键切换；`[ ]` `kimi-k2.7-code` 真机实跑一次成功（当前只证「在目录里、可见可选」）；`[ ]`（若走资产侧）`assetVersion` 已 bump 且老设备升级提示条按 ISSUE-032/073 口径出现。
- **被什么阻塞**：无外部阻塞（发现类）；**卡在未拍板**——先重打资产还是先做 App 侧兜底。
- **来源**：`ISSUE-068.md:1,20,53-65,133-147,149-160`；`INDEX.md:201`；`docs/acceptance.md:223`（O13）。

#### A2｜ISSUE-074 出厂默认模型 `deepseek/deepseek-v4-flash` 不存在 【P1，未修】
- **做什么**：改出厂 `app/assets/engine/settings.json` 的 `defaultModel` 为目录中真实存在的 id（`deepseek-flash` / `deepseek-v4-pro`），**或**设置页对该行做「解析后回显」/加说明。
- **验收标准**：`[ ]` 设置页显示的默认值与新建会话 chip 实际生效值一致（或明示差异）；`[ ]` 不改动老设备已被用户改过的值（保持 `_ensurePiHome()` 的 write-if-missing 语义）。
- **被什么阻塞**：无；**已定性「无功能影响、仅观感」**，修法未拍板。
- **未验证**：解析/回退发生在 App 侧还是 pi 侧；「全新安装」对照未做。
- **来源**：`ISSUE-074.md:1-5,10-22,24-35,46-60`；`INDEX.md:207`。

#### A3｜ISSUE-061 compact 大会话 stall 维持「不可判定」 【P1，未证实/未否定】
- **做什么**：用 **Phase-4 诊断面**（已实现、默认关：`engine_log.dart:127-138`、`engine_service.dart:268/448/535-547/557-562/596-601`）在 **>20k tokens 大会话**上做 stall 复现与/或跨供应商对照。
- **验收标准**：`[ ]` 拿到「请求已发出 → 收到响应帧」的端到端时间差，或明确判定 stall/成功；`[ ]` 未完成前**不得**在任何文档写「stall 已解决」。
- **被什么阻塞**：⚠️ **口径已更正**——「Phase-4 诊断版未获批准」是旧口径（`ISSUE-071.md:117-118`）；phase-86 用户已批准并实现、1% 小会话真机落盘 4 行 PASS（`ISSUE-061.md:17-21`）。剩余阻塞 = **>20k 大会话复现未执行**（有界原则），且已知 abort（3 次，3–5 秒客户端中止）在 logcat/诊断包**均无痕**（`ISSUE-071.md:102-115`）。
- **来源**：`ISSUE-061.md:7-21`；`INDEX.md:194`；`ISSUE-071.md:91-132`；`docs/acceptance.md` O12。

#### A4｜ISSUE-078 内置 npm 的降级修正未随 v1.1.10 交付 【P1，随下一版】
- **做什么**：把「npm 解压失败不连累 pi 安装」的降级做进 `extractNpm` 方法体（结构性修复）**随下一版 APK 交付**；并决定是否实施可选瘦身（删 npm 包内 `docs/`+`man/`，省 548,388 B / −16.2%）。
- **验收标准**：`[ ]` 下一版 APK 内含新写法（`engine_setup.dart:216` 方法体内降级）；`[ ]` 交付说明标注 v1.1.10 内为旧写法、该路径在 `npm.tgz` 存在时不可达。
- **被什么阻塞**：无；**修正发生在 v1.1.10 构建之后**，只能随下一版走。
- **未验证**：npm 落盘后权限/可写性；修正后的降级路径（需构造「漏打 npm.tgz 的包」）；`git:`/`https:`/`ssh:` 来源仍不可用。
- **来源**：`INDEX.md:211`；`docs/acceptance.md:213`（O8）。

#### A5｜ISSUE-075 同族：多个会话 RPC 仍不校验 `success` 【P2，未修同族】
- **做什么**：`forkFrom` / `cloneSession` / `exportHtml` / `set_session_name` / `renameCurrent` 补 `_ensureRpcOk` 同口径校验（`session_manager.dart` 已有 `_rpcSucceeded` 机制）。
- **验收标准**：`[ ]` 任一失败时 UI 有可见反馈（toast/错误卡），不再静默 no-op；`[ ]` 逻辑测试覆盖失败分支。
- **被什么阻塞**：无；登记为 ISSUE-075 的「未修同族」。
- **来源**：`INDEX.md:208`（ISSUE-075 段末）。

#### A6｜ISSUE-073 残余：「prompt 级错误行落盘」新项未立 【P2，登记缺口】
- **做什么**：按 phase-86 拍板口径，把「prompt 级失败（`stopReason=error` / `errorMessage` / HTTP 状态）不落引擎日志」**另立新项并如实标注「实测未达成」**；并登记 `[未验证]`：非自检类失败（聊天 prompt 失败）是否同样不落盘。
- **验收标准**：`[ ]` 新 issue 正文含【做什么】【验收标准】【被什么阻塞】三要素与「实测未达成」标注；`[ ]` ISSUE-034 验收口径已限定为「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」。
- **被什么阻塞**：无（登记动作）；**代码不改是用户拍板结论**，不得反向改码。
- **来源**：`ISSUE-073.md:3,13-14,39-50`；`INDEX.md:206`；`docs/acceptance.md:137`。

#### A7｜无障碍全面覆盖 【P2，主动降级为可选】
- **做什么**：自绘控件（`ModelChip` / `ThinkingCard` / 工具卡折叠头 / 状态点）补 `Semantics`/`Tooltip`，并把覆盖面从「关键控件」扩到核心路径全覆盖 + TalkBack 走查。
- **验收标准**：`[ ]` TalkBack 下「连接 → 建会话 → 提问 → 看工具调用 → 切模型」可朗读可操作；`[ ]` 与 ISSUE-037 已做的关键控件补齐不重复。
- **被什么阻塞**：**主动降级为可选**（`docs/acceptance.md` O7），需拍板做不做。
- **来源**：`INDEX.md:153-154`；`docs/acceptance.md:216`（O7）；`docs/progress.md:568`；`ISSUE-037.md:10-11`；`app-improvement-plan-2026-09-21.md:245-247`。

#### A8｜SAF 单目录授权 【P3，降级可选】
- **做什么**：给不愿开 `MANAGE_EXTERNAL_STORAGE` 的用户提供 SAF 单目录授权路径（需 URI→路径转换；非 primary volume 不可靠）。
- **验收标准**：`[ ]` 单目录授权下 GUI 入口与 `/cd` 两条入口都能进入该目录且**共用同一个 `enter(path)`**（不得漂移成「按钮能进、命令进不去」）。
- **被什么阻塞**：主动降级为可选（ISSUE-029 阶段 3）；`app-improvement-plan` §5 明确「**不为 Play 上架改 SAF**」（当前自签名侧载）。
- **来源**：`INDEX.md:51,153`；`ISSUE-029.md:278,302,477`；`app-improvement-plan-2026-09-21.md:312`。

#### A9｜会话列表按当前工作区过滤/分组 【P3，未做】
- **做什么**：会话页按 cwd（会话头行 `header.cwd`）过滤或分组。
- **验收标准**：`[ ]` 切换工作区后会话列表筛选正确；`[ ]` 不破坏既有「列表/继续/新建/删除/重命名/分叉/克隆/导出」七项操作。
- **被什么阻塞**：未做（主动降级），需拍板排期。
- **来源**：`ISSUE-029.md:302`；`progress.md:2218`；`INDEX.md:51`。

#### A10｜平板横屏展开态死区未测 【P3，未验证】
- **做什么**：在平板**横屏 + 日志卡展开态（400dp）**下量化内层滚动死区占比，并取 `wide` 右列 `EnginePane` 的设备侧 `scrollable` 计数。
- **验收标准**：`[ ]` 给出死区 % 与「页面可正常回顶」判据（对照手机展开态 56.0%、平板竖屏 9.0%、横屏 13.6%）；`[ ]` 结论与本 issue 的 `no-change` 定性不冲突（不得据此改 `ScrollController`/`physics`）。
- **被什么阻塞**：需真机（非代码问题）；ISSUE-076 已判 **不需要代码修复**。
- **来源**：`ISSUE-076.md:222-235`；`INDEX.md:209`。

### B. 未验证 / 需补证据（非缺陷，但需补齐或明确终态）

| # | 项 | 做什么 | 验收标准 | 被什么阻塞 | 来源 |
|---|---|---|---|---|---|
| B1 | ISSUE-071 F2b 缺 key 大小写 | 构造 `No API key for <provider>/<model>`（小写 k）真机或本地 RPC 场景 | `[ ]` hero 出「未配置 API Key」+「前往供应商设置 →」，不落兜底；或明确登记「单测覆盖即终态」 | **不可验证**：设备 3 家凭证齐全，构造缺 key 需删用户凭证（**禁止操作**） | `ISSUE-071.md:18-34`；`INDEX.md:204` |
| B2 | ISSUE-071 F2c 410 落兜底 | 在真实 410 场景下确认新分支命中 | `[ ]` 410 出「该模型已被供应商下架或不可用 → 到设置·模型改选」而非兜底 | 依赖 **A1（ISSUE-068）未修** ⇒ 无真机触发场景 | `ISSUE-071.md:35-47` |
| B3 | ISSUE-071 F2d-2 `unknown model` | 保留预防性分支，等真机样本 | `[ ]` 若修 F5（A2）后仍无样本，登记「保留但无真机触发样本」 | 真机无对应场景（task-10/15 两次确认） | `ISSUE-071.md:67-74` |
| B4 | ISSUE-071 附节：abort/取消类映射 | 候选（未拍板）：把 `Request was aborted`/`terminated` 映射为「已中止」 | `[ ]` hero 不再落兜底 `请求失败。`（`原始错误：…` 保留） | **未拍板**；三处 compact abort 已留档（3–5s 客户端中止） | `ISSUE-071.md:106-107,110-112` |
| B5 | ISSUE-077 marker 读写时机 | 用 debug 验证包 + `run-as` 验证 `engine_active` marker 真实读写时机 | `[ ]` 有设备级证据；`[ ]` 静态文案「存在 · 重开自动拉起」不再被当作拉起判据（或改动态） | release 无 `run-as`；文案问题**未修、未单独立项** | `ISSUE-077.md:3-11`；`INDEX.md:210` |
| B6 | ISSUE-077 自愈路径 | 补「引擎运行中被系统杀」路径实测（属 ISSUE-050 域） | `[ ]` 给出该场景下自动恢复判据 | 未测（本轮只做 force-stop 对照实验 Case A/B 各 2 次） | `INDEX.md:210` |
| B7 | ISSUE-076 逐次 swipe 记录 | 补齐更细的逐次 swipe 记录（起点命中节点、每步 dump 对照） | `[ ]` 回填 ISSUE-076 相应节 | 待 task-30 D 补齐 | `ISSUE-076.md:168` |
| B8 | ISSUE-067/070/072 手机侧失败态 | 手机侧失败态覆盖路径复测（读侧反向覆盖见 ISSUE-070） | `[ ]` 手机档统计条/回执在失败态下的行为有证据 | 手机侧未复测；ISSUE-072 手机档在 v1.1.8 未复测 | `INDEX.md:200,203`；`ISSUE-072.md:170-171` |
| B9 | ISSUE-065/066 手机侧残余 | 「竖屏 360dp 同卡」已补；剩手机侧清除语义、停引擎清空落点、helper 无 `npm:@foo/bar` 逐字断言 | `[ ]` 三项各有真机证据或明确放弃 | 只有平板证据 | `INDEX.md:198-199` |

### C. 待用户拍板项（判断题，非填空题）

| # | 待拍板 | 候选 | 影响 | 来源 |
|---|---|---|---|---|
| C1 | ISSUE-068 先走哪条路 | ① 重打资产（改内置默认表 + bump assetVersion）/ ② App 侧兜底（410 友好归因 + 一键切）/ ③ 设置页区分「默认 vs 实际生效」 | 决定 A1 的开工顺序；三者互不排斥 | `ISSUE-068.md:133-147` |
| C2 | ISSUE-069 已修但**代价是否接受** | 已修（phase-86）：IME 态单击目标 ≈**24dp×20dp**（正常态 44dp×20dp），**低于 Material 48dp 建议值**；无动效、键盘开合布局跳变 | 如接受则关闭；如不接受需另行设计紧凑轨道 | `INDEX.md:202`；`ISSUE-069.md:3` |
| C3 | ISSUE-074 修法 | ① 改出厂 `settings.json` 默认值 / ② 设置页解析后回显 / ③ 保留现状仅加说明 | 仅影响观感一致性 | `ISSUE-074.md:46-52` |
| C4 | 无障碍与 SAF 是否排期 | 做 / 继续降级为可选 | 影响 O7 两项是否长期挂账 | `docs/acceptance.md:216` |
| C5 | abort 类错误是否改映射 | 做 / 不做（B4） | 影响 compact abort 的文案可读性 | `ISSUE-071.md:106-107` |
| C6 | npm 资产是否瘦身 | 删 `docs/`+`man/`（省 548,388 B / −16.2%） / 不动 | APK 体积 vs 完整体验 | `INDEX.md:211` |

### D. 文档体系维护待办（本次整理后的收尾）

| # | 待办 | 验收标准 | 来源 |
|---|---|---|---|
| D1 | 归档后引用核对：`archive/README.md` 的来源→去向映射完整，根文档指向 `archive/standards-原文-2026-10-06.txt` 的链接可达 | `[ ]` 十文档互链无死链；`[ ]` 旧文档无丢失 | `00-SPEC.md:24-28,112-113` |
| D2 | `_scratch` 留存策略：新增 `_scratch/README.md`（一次性证据区，**只增不删**），并说明 `standards-reorg/` 各笔记的去向 | `[ ]` `_scratch/README.md` 存在且写明纪律 | `00-SPEC.md:29`；`AGENTS.md` §5.6 |
| D3 | 后续每次任务末尾的 lessons 复盘动作固化：自问「Review this task for reusable lessons…」，走完 `TROUBLESHOOTING → LESSONS → 是否升级 AGENTS.md` 生命周期 | `[ ]` AGENTS.md §5.5 已含该条；`[ ]` 每次任务收尾按此执行并登记残余到 TODO | `AGENTS.md` §5.5；`standards.txt:215-249,330-332` |
| D4 | 单一权威源纪律：进度只写 CHANGELOG.md（+ `pipocket/docs/progress.md` 过程明细），**不在 TODO/RESEARCH 里复制进度** | `[ ]` TODO 只写开放项与拍板项，不写已完成时间线 | `AGENTS.md` §5.5 |
| D5 | 本次新增的「已更正」口径回填：ISSUE-072（INDEX 过时）、ISSUE-061（Phase-4 已批准并实现）、ISSUE-068（表内 7 处默认值）、ISSUE-069（已修） | `[ ]` 各文档口径一致，无「INDEX 说未修、正文说已修」类矛盾 | `00-SPEC.md:57-59`；本文件 §2 |

---

## 2. 不得列入 TODO 开放项（已闭环 / 已更正，对照用）

| # | 项 | 最新事实 | 过时记载（须改写或标注） | 来源 |
|---|---|---|---|---|
| N1 | **ISSUE-072**（聊天页统计条 SP 旧回执 F3） | ✅ **已修 + 真机 PASS（v1.1.8/120）**：改为订阅共享 `engineSelfTestReceipt` + 冷启动仅进程内无值时 SP 播种 + 统计条 32 字符截断；七条判据全 PASS；溢出回归 `logcat` 283,828 行 0 命中 | `INDEX.md:205` 仍记「⚠️ **未修**（登记类）」⇒ **矛盾，按正文/acceptance 判为已闭环** | `ISSUE-072.md:3,106-160`；`docs/acceptance.md:225`（O15） |
| N2 | ISSUE-069（横屏 IME 覆盖左 rail） | ✅ 已修 + 真机 PASS（2026-09-29 phase-86；手机观测版 v1.1.9/121，交付版 v1.1.10/122） | `ISSUE-069.md:4-5` 的历史「未修、未定性」须标注为历史 | `ISSUE-069.md:3`；`INDEX.md:202` |
| N3 | ISSUE-073 两项（F4 / D-C） | ✅ 均已处置：F4 改验收口径（不改代码）；D-C 已修 + 21 断言源码契约测试（变异验证会 FAIL） | 正文开头「均未修」为历史留档 | `ISSUE-073.md:3`；`INDEX.md:206` |
| N4 | ISSUE-075（会话行点击静默 no-op） | ✅ 已修 + 真机 PASS（phase-86，平板）；并**更正归因**：原判据（dump 字节数相同）测不到颜色高亮 | 历史「未修」段落须标为历史 | `INDEX.md:208` |
| N5 | ISSUE-076（引擎页无法滚回顶部） | ❌ **已证伪**：「回不了顶」不成立；真实机制 = 起手点落在日志卡内层滚动区被吃掉；`Change Necessity: no-change` | 不得再按原结论改 `ScrollController`/`physics` | `INDEX.md:209`；`ISSUE-076.md:222-235` |
| N6 | ISSUE-077（App 重启后引擎未自动拉起） | ✅ **非缺陷**：自动拉起跟随 force-stop 前的引擎状态（Case A 2/2 拉起、Case B 2/2 保持停止） | 原「缺陷」登记为历史 | `ISSUE-077.md:3-11` |
| N7 | ISSUE-061 的「Phase-4 诊断版未获批准」 | ⚠️ **口径过时**：phase-86 已批准并实现诊断面 + 真机 PASS（默认关）；仅 **stall 定性**仍「不可判定」 | `ISSUE-071.md:117-118`、`ISSUE-061.md:13` 的「不需要/未批准」口径 | `ISSUE-061.md:17-21`；`INDEX.md:194` |
| N8 | ISSUE-024「外部阻塞一个 API key」 | ⚠️ **已解除**：卡点不在 key 而在供应商目录缺项；phase-84 真机真 key 回归 PASS | 根 `项目记忆.md` 多处「待用户 key 回归」 | `INDEX.md:44-46,105-108`；`00-SPEC.md:88`（S5） |
| N9 | O8 / `npm:` 来源 | ✅ 已实现 + 真机端到端 PASS（v1.1.10/122）；原 `spawn npm ENOENT` 已消除 | 旧口径「`npm:` 不可用」须标注为历史 | `INDEX.md:211`；`docs/acceptance.md:213` |
| N10 | ISSUE-022 六项在线回归 | ✅ 已由 phase-64/76/81 分批完成 | 「共 6 个验收项待执行」为历史 | `INDEX.md:110-114`；`docs/acceptance.md` |

---

## 3. RESEARCH 条目清单（来源 + 核实结论 → 对本项目影响）

### R1｜pi 官方文档四篇的核实要点
- **来源**：`pi.dev/docs/latest/providers`、`/models`、`/settings`、`/rpc`（MEMORY「外部事实依据」节逐条登记）；`pipocket/docs/rpc-probe.md`（本机实测对照）。
- **结论**：① **providers**：凭证存 `auth.json`，形如 `{type:'api_key',key,env?}`，权限 0600；② **models**：自定义端点走 `models.json` 的 `providers.<id>.baseUrl`；③ **settings**：settings.json 全量键以官方 settings 文档为准；④ **rpc**：RPC 命令以官方 rpc 文档为名，但**字段细节与实测有 7 处差异**（见 R3）。
- **影响**：本项目「配置写入必须走 `SettingsManager`」「新增供应商只改 `providers.dart`」两条架构纪律的规范依据；任何 JSON 键名争议一律以实测为准（`rpc-probe.md` §二）。
- **来源行**：`MEMORY.md:41-43`；`rpc-probe.md:54-65`。

### R2｜RPC 命令集与能力边界
- **来源**：pi 0.87.1 随包资产（`chunk-JVUZSMYM.js` 的 switch）；`MEMORY.md:44-46`；`docs/rpc-probe.md`；`ISSUE-026/029`。
- **结论**：RPC 共 **33 个命令**；**没有任何 attach 或「设 cwd」的命令**；`fork` 需 `entryId`（配 `get_fork_messages`）；`clone` 无参；`compact` 可带 `customInstructions`；**流式中发 `prompt` 必须带 `streamingBehavior`（`steer`/`followUp`）**；`prompt` **只支持 `images`（base64）**，无通用 file attachment 字段；`@file` 写法在 RPC 模式被**显式拒绝**。协议本体是 **JSONL over stdin/stdout**（非 WebSocket / 非 HTTP，无端口）。
- **影响**：PiPocket 的 `/cd` 与工作区切换只能靠「种 session 头行 + `switch_session`」；附件只能走 `prompt.images` / 文本内联 / `bash cat` 三通道；`rpc()` 收敛在 `EngineService` 一个函数里（未来换传输层可控）。
- **来源行**：`MEMORY.md:44-46,56-60`；`rpc-probe.md:3-5`；`archify-facts.md:205-207`。

### R3｜RPC 实测与官方文档的 7 处差异（以实测为准）
- **来源**：`pipocket/docs/rpc-probe.md`（实测时间 2026-09-20，pi 0.85.1 / Node v24.21.0 / Win11；原始日志 `_scratch/rpc-log.jsonl`）。
- **结论**：① `get_commands` 命令对象字段实为 `sourceInfo:{path,source,scope,origin}`（文档写顶层 `location`/`path`）；② DeepSeek usage 多出 `reasoning`（思考 token 数）；③ **`contextUsage.percent` 是「百分数单位的小数」**（`0.1671` = 0.1671%），**非 0~1 比例**（前端直接以 `%` 显示、进度条再 clamp）；④ `--no-session` 下 `get_state.data` **无** `sessionFile`；⑤ AssistantMessage 多出 `responseId`/`rawStopReason`/`thinkingSignature`；⑥ thinking 档位受 `thinkingLevelMap` 限制（`deepseek-v4-pro` 只映射 high/max，设 low 返回 success 但静默忽略）；⑦ 默认 `steeringMode` 实测为 `one-at-a-time`（文档示例 `"all"`）。
- **影响**：文档说的 7 档 thinking 不等于所有模型都有 7 档；上下文百分比实现必须按「百分数小数」处理；会话文件字段缺失分支要兼容。
- **来源行**：`rpc-probe.md:54-65`；`MEMORY.md:65`。
- **⚠️ 版本注意**：该实测是 **pi 0.85.1 / Node 24.21.0**；当前资产为 **pi 0.87.1 / Node 26.4.0**（虽 `rpc-probe.md` 顶部版本尚未更新，`rpc-probe.md:66-74` 的「尚未实测」多数已由后续 phase 补齐）。

### R4｜文件进对话能力矩阵
- **来源**：`ISSUE-026.md`（查证结论）、`ISSUE-028.md`、`docs/rpc-probe.md`、`INDEX.md:79-90`。
- **结论**：
  | 文件类型 | 能否进对话 | 通道 |
  |---|---|---|
  | 图片 jpg/png/gif/webp/bmp | ✅ 视觉输入 | `prompt.images` base64（或放工作目录让 `read` 读） |
  | 纯文本/代码/CSV/JSON | ✅ | 内联 `prompt.message` / `read` / `bash cat` |
  | PDF / Office / 压缩包 | ❌ | pi 无解析器，UI 必须明说做不到 |
  | `@file` 写法 | ❌ | RPC 模式显式拒绝（源码印证） |
- **补充**：RPC 的 `bash` 命令**默认把输出写进对话上下文**（`excludeFromContext:false`），输出落为 `role:"bashExecution"` 会话条目 ⇒ `bash cat <文件>` 是 RPC 侧「把文件内容送进对话」的正规通道；`excludeFromContext:true` 时仍写盘但加标记（= 交互式 `!!cmd`）。
- **影响**：附件 UI 的分流与拒绝文案由此矩阵决定；`prompt.images` 通道已真机成立（phase-78/82/83）。
- **来源行**：`INDEX.md:79-90`；`MEMORY.md:56-60`。

### R5｜工作区 = cwd（pi 没有工作区抽象）
- **来源**：`ISSUE-026.md` / `ISSUE-029.md`（`_scratch/probe-cd-switch.mjs` 实测）；`MEMORY.md:47-55`。
- **结论**：① pi **没有「工作区」抽象**，等价物是**工作目录 cwd**；sessions 按 cwd 分组存储在 `~/.pi/agent/sessions/`；② **pi 没有 `/cd`**（内置斜杠命令 23 个），终端里换目录靠 `cd /path && pi`（cwd 进程启动时定死）；③ **`switch_session` 会采用目标 session 文件头行的 `cwd`** 并重建 runtime —— 实测：种最小 session 头行 → `switch_session` → `success`，新会话也落在该目录的 sessions 下；目标目录不存在报 `MissingSessionCwdError` 且不崩；④ `new_session` **改不了** cwd。
- **Android 拦路虎**：引擎做**裸文件系统 I/O**，SAF 选出的 URI **不能当 cwd**；要支持任意文件夹必须 `MANAGE_EXTERNAL_STORAGE`（权限引导已验证可直达 `Settings$AppManageExternalStorageActivity`）⇒ 实现路线改为「所有文件访问 + 自建目录浏览器」（`Directory(path).listSync()`，无需原生代码）。
- **影响**：`/cd` 与 GUI 按钮**共用同一个 `enter(path)`**；引擎页写死的 `/storage/emulated/0/Documents` 卡片不补权限即便接线也不可用。
- **来源行**：`INDEX.md:54-77,92-103`；`MEMORY.md:47-55`。

### R6｜设备端安卓开发路线（Termux + 四档探针）
- **来源**：`pipocket/ondevice-android/README.md`；`issues/ISSUE-051/052/053/054/055.md`；`项目记忆.md`（phase-50~55 段）。
- **结论**（四档，全部真机验证）：
  | 档 | 内容 | 结论 |
  |---|---|---|
  | 轻量 Java | `android-build.sh`（aapt→javac→d8→zipalign→apksigner） | ✅ 端到端 PASS（AI 写的 App 装机运行） |
  | 档 1 Kotlin | `kotlinc` + API36 `android.jar` + `core-lambda-stubs` | ✅ PASS（Kotlin/Java 双回归）；混编只支持 Kotlin 调 Java；30~120s |
  | 档 3 Gradle/AGP | gradle 9.7.1 + 伪 SDK + AGP 9.1.0 + androidx | ✅ 探针与产品化 PASS（`setup-gradle-sdk.sh` + `gradle-build.sh` + `template-gradle`） |
  | Compose | AGP 内置 Kotlin 2.2.10 + compose 插件 2.2.10 + UI 1.11.4 + material3 1.4.0 | ✅ 探针与 `template-compose` PASS（构建 18~19s + 装机渲染） |
- **限制（如实）**：无 Gradle 时仅 Java/Kotlin + 框架 API；Gradle 路线**NDK / 多模块 / release 签名未验证**；Gradle 需 VPN 放行回环；Termux 需保持运行（MIUI/HyperOS 不允许外部冷启动）；安装需用户点确认；设备上读不到别的 App 的 logcat。
- **影响**：PiPocket 侧依赖 `TermuxBridgeReceiver`（广播替代 `am startservice`）+ FileProvider 安装桥；`com.termux.permission.RUN_COMMAND` 需 `pm grant`。
- **来源行**：`ondevice-android/README.md:5-7,11-23,33-56,75-88`。

### R7｜dsh（DeepSeek Harness）平板版本状态
- **来源**：根 `项目记忆.md:1308-1343`（2026-09-2x 平板实测段；T2 归档后指向 `CHANGELOG.md`）。
- **结论**：① npm `next` **0.1.7-rc.1 不可行** —— 新增原生依赖 `node-addon-require-builtin` 在 npm 上**无 android-arm64 产物**（可选平台包只覆盖 darwin/linux/win），包内无源码可编译 ⇒ `dsh web` 启动即 `MODULE_NOT_FOUND`（node-addon-native-custom-loader 找不到 `napi-v9-android-arm64`）；② 按用户约定**回退 npm latest `0.1.5-rc.3`**，FunnelCakes `setup.sh` 原样重跑（硬链接/附件/子进程/sharp/wrapper/前端补丁全部通过）；③ **rc.3 认证坑**：dsh web cookie 写死 `SameSite=Strict`（`dsh-client-connection/lib/index.js:293`），从外部 App（Chrome intent / termux-open-url）打开 token URL 时顶层跨站导航不带 cookie ⇒ 永远 "authentication required"；打补丁 `Strict→Lax` 后正常（**升级 dsh 后需重跑** `~/dsh/fix-dsh-samesite.sh`，因为 setup.sh 会覆盖 node_modules）；④ 现状：`dsh --version` = 0.1.5-rc.3，服务 `127.0.0.1:3080`；⑤ `start_dsh.sh` 已加固（硬编码 `HOME/PREFIX/DSH_HOME` + 用 cookie jar 探活判失效）以修「3080 上跑的是另一个 DSH_HOME 实例 ⇒ token 对不上」。
- **影响**：设备端「能跑什么 Node 应用」的边界证据 —— **原生依赖无 android-arm64 预编译产物即不可行**（与 ISSUE-048「真二进制进不了 jniLibs」同族教训）；dsh 是平板上的独立服务，与 PiPocket 无代码耦合。
- **来源行**：`项目记忆.md:1310-1326,1330-1343`。

### R8｜archify skill 的安装路径机制
- **来源**：`issues/ISSUE-049.md`（真机验收 PASS，2026-09-22，小米平板）；`ISSUE-047/048`（`pi install git:…` 不可用）。
- **结论**：archify 本来就是 **Agent Skill**，pi 原生支持 `settings.json` 的 **`skills` 数组直接指路径**，于是**绕开 git 与 npm**：① 本机 `git clone --depth 1 --filter=blob:none --sparse` + `sparse-checkout set archify`（只取 skill 子目录，219 文件 / 8.3MB）；② `adb push` 到 `/sdcard/pipocket-skills/archify`；③ 设置页「扩展与技能 → skills（本地技能路径）」填该路径并保存；④ 重启引擎。真机结果：模型能复述 skill 名与 description、按 SKILL.md 流程执行、产物经官方 `validate --quality showcase` **9/9 全过**。
- **发现的 gap 及其修复**：设备 bash 环境里**没有 `node`**（`node: command not found`）⇒ 依赖 node 的 skill 工具链（archify renderer/validator）跑不了。**修法（已实施，phase-80/v1.1.4）**：启动引擎时写 `<support>/bash_env.sh` 并注入 `BASH_ENV` + `PIPOCKET_NODE_BIN=<nativeLibraryDir>/libnode.so`，脚本内定义 shell 函数 `node() { "$PIPOCKET_NODE_BIN" "$@"; }`（**不带 `exec`** —— 带 exec 会换掉 shell、同一会话第二次调用就没机会；**不做 `which`/PATH 垫片** —— App 私有目录文件被 SELinux 拒 exec）。真机判据：bash 里 `node -v` → `v26.4.0`。
- **已知边界**：只对 bash（含嵌套 bash）生效；`sh -c node …` 或 Python `subprocess` 直接 `execve("node")` 仍找不到；`npm`/`npx` 仍不可用（另见 O8/A4，其路径是 pi 的 `npmCommand` 注入、不是 PATH 垫片）。
- **来源行**：`ISSUE-049.md:10-19,21-33,35-70`；`INDEX.md:165`。

### R9｜评审报告的三批次路线结论（`app-improvement-plan-2026-09-21.md`）
- **来源**：`pipocket/docs/app-improvement-plan-2026-09-21.md`（基线 git `78eec28` = phase-28；数据 = release APK 实际解包统计 + 真机实测 + 源码通读）。
- **一句话结论**：**功能广度已经领先，工程健壮性明显落后** ⇒ 先停止加功能，做「可信 + 底座」两批，再回头补体验缺口。
- **三批次与落地情况（本项目已执行）**：
  | 批次 | 内容 | 落地 |
  |---|---|---|
  | **A「可信」P0** | A1-L1 返回键 `moveTaskToBack` + fg Service 与引擎真实状态绑定；A2/A3 `WidgetsBindingObserver` resumed 对账 + 崩溃指数退避自愈；C3 引擎资产版本号 + 升级提示 | ✅ phase-29/30/31（ISSUE-030/031/032 真机 PASS） |
  | **B「底座 + 观感」P1** | B1 抽 `EventHandler`/`chat_reducer` + 收编 verify 脚本进 `app/test/logic/` + 一键脚本；B2 拆 `chat_page.dart`；B3 引擎日志落盘 + 诊断导出（脱敏）；C1 应用名/图标/闪屏/通知图标；C2 edge-to-edge 逐页确认；B4/B5 删死代码 + 收紧 lint | ✅ phase-32/33/34（ISSUE-033~036） |
  | **C「功能缺口」P1/P2** | D1 文件插入（三通道）；D3 复制消息/重新生成；D4 长会话渲染优化；D6 一键连通性自检；D5/D7 会话搜索/无障碍 | ✅ phase-35 完成 D1/D3/D4/D6/D5；**D7 无障碍仍为降级可选**（见 A7） |
- **评审给出的关键量化事实（可复用）**：APK 解压 126.8MB 中**引擎资产（node + ICU + pi + 依赖库）占 ≈90%**，Flutter 本体 <8MB ⇒ **在 Flutter 层做瘦身收益 <1MB，性价比极低**；设备端落盘推算 ≈278MB；`chat_page.dart` 当时 49KB/~1400 行已到拆分临界点；`targetSdk 36` ⇒ Android 15+ **强制 edge-to-edge**。
- **评审的 4 道判断题的最终选择（已由后续 phase 落实）**：① 生命周期做到 **L1+L2**（L3 原生 Service 托管留作架构演进，`EngineService` 已把 RPC 收敛在 `rpc()` 一个函数里，换传输层可控）；② **先稳定性后功能**；③ `/` 命令走**两段路由**（本地命令表 → 未命中查 `get_commands`（本地 RPC 零费用）→ 仍未命中才回本地提示，误发风险为零）；④ **做**一键连通性自检（每次点击一次极小额调用，ISSUE-039 真机 PASS 0.9s）。
- **明确不做（及理由）**：Flutter 层硬砍包体；**为 Play 上架改 SAF 单目录授权**（当前自签名侧载，`MANAGE_EXTERNAL_STORAGE` 合法且已在用）；引入 `file_picker` 等第三方插件（保持自写 MethodChannel 风格）；现做多会话并行（pi 单 runtime 不支持，UI 应明示「同时只有一个活跃会话」）；大改主题系统。
- **来源行**：`app-improvement-plan-2026-09-21.md:10-20,25-40,64,183-206,251-316`。

### R10｜供应商/凭证排查与 pi CLI 的两个反直觉行为
- **来源**：`MEMORY.md`「某供应商不能用」的排查套路 + 「外部事实依据」；`issue/ISSUE-024`、`ISSUE-047/048`、`ISSUE-078`。
- **结论**：① **假 key 即可复现绝大多数问题**（会拿到规范错误 JSON），不需要用户提供真 key —— 步骤：解 APK 内 `pi.tgz` 拿到真 pi → 用 managed node 起 RPC（`PI_CODING_AGENT_DIR=<临时home>` + `auth.json`）→ 发 `get_state`/`get_available_models`/`set_model`/`prompt` 读原始事件 JSON（脚本 `_scratch/probe-kimi.mjs` 可复用）；② pi 失败时 `message_end` 的 `content` 是**空数组**，错误在 `errorMessage` + `stopReason:'error'` ⇒ App 必须专门处理，否则错误被静默丢弃（phase-19 最严重 bug 的根因）；③ `pi install <source>` **来源必须带前缀**（`npm:` / `git:` / `https://` / `ssh://` / `./`），裸名字报 `Path does not exist`；④ **pi 参数错误时退出码仍是 0** ⇒ 判成败看输出文本而不是 exitCode；⑤ `--mode rpc` 属非交互模式 ⇒ `defaultProjectTrust=ask` 的实际行为是**忽略项目级资源**（`ask` ≡ `never`，不弹框），只有 `always` 才加载 `.pi/settings.json` 与项目扩展，要信任需 `--approve`；⑥ Kimi 三条产品线 key 不通用：ID 必须含 `moonshotai-cn`（api.moonshot.cn/v1，中国站）/ `moonshotai`（国际站），`kimi-coding` 是**会员订阅专用**（只认 OAuth Bearer），填开放平台 key 必然 401。
- **影响**：TODO/DECISIONS 中「先本地复现，别瞎猜」的方法论来源；`pi install` 的两个反直觉行为是 ISSUE-047/066 的记录依据。
- **来源行**：`MEMORY.md:61-64,120-134`；`INDEX.md:105-108`。

---

## 4. 阶段二执行清单（待 Lead 发「T1 完成」后）

1. `team_task_get task-4` → `claim`（带 expected_revision）。
2. 读 `_scratch/standards-reorg/VERIFY-STALE.md`，逐条对照本文件 §2，把过时状态改写为「已更正」标注格式：
   `> 已更正（2026-10-06）：原记录「…」→ 现「…」（依据：…）`
3. 写 `TODO.md`（根）：顶部「当前阻塞」一句话 + A/B/C/D 四组 + 末尾 `## 规范依据（standards.txt）`。
4. 写 `RESEARCH.md`（根）：R1~R10 条目（来源 → 结论 → 影响）+ 末尾 `## 规范依据（standards.txt）`。
5. 自检：① 两份存在、非空、UTF-8；② TODO 每条三要素 + 状态；③ RESEARCH 每条有来源；④ 无已闭环项被写成待办；⑤ 单文档 ≤500 行；⑥ 互链可达。
6. `team_task_update complete` → `send_message` 给 `lead`（路径 + 行数 + 条数 + 遗留）。

### 需向 Lead 确认的口径（3 条）
- **Q1**：`INDEX.md:205` 的 ISSUE-072「未修」与正文/acceptance「已修 PASS」矛盾 —— 按 SPEC §2.5 我们取**已修**并作「已更正」登记；若 VERIFY-STALE 另有判定，以 VERIFY-STALE 为准。
- **Q2**：TODO 是否收录 ISSUE-061 的「>20k 大会话 stall 复现」为开放项（我们倾向收录，标注为「未执行/不可判定」，而非「未获批准」）。
- **Q3**：B 组「未验证项」（ISSUE-071 F2b/F2c/F2d-2、ISSUE-077 marker、ISSUE-076 逐次 swipe）是否全部进 TODO 开放项，还是只保留可执行项、其余指向 issue 正文。

---

# 阶段一补强（2026-10-06 第二轮：Lead 追加口径 + 独立核实）

> 本节起为第二轮追加内容；§0~§4 的原有素材**全部保留**，与之冲突处以本节为准（已逐条标注）。

## 5. 本轮独立核实结果（与上一轮 notes / SPEC 的差异）

| # | 原记法 | 本轮核实（工具与原文） | 判定 |
|---|---|---|---|
| V1 | `_scratch/**` = **1865** 个一次性证据（`00-SPEC.md:78`） | **30,024 个路径** —— glob `_scratch/**/*` 返回 `Showing 100 of 30024 paths`；与 Lead 实测（`Get-ChildItem -Recurse -File \| Measure-Object`）一致；`_scratch/README.md` 25 行已写明「只增不删」纪律 | **SPEC 数字已过时**，一律以 **30,024** 为准并标注 |
| V2 | A6 来源写 `docs/acceptance.md:137` | `:137` 实为「bash 环境无 node」的边界说明（属 O2）；ISSUE-073 F4 的正确落点是 **`docs/acceptance.md:226`（O16）** | **notes 引用错行 → 已更正** |
| V3 | R3「rpc-probe.md 顶部版本尚未更新」 | 确认：`rpc-probe.md:3` 仍写 pi **0.85.1** / Node **v24.21.0** / Win11；`§三 尚未实测`（`:66-74`）7 项多数已由后续 phase 补齐但文档未回填 | **过时**（RESEARCH 需标「已核实于 0.85.1，未在 0.87.1 重测」） |
| V4 | Lead 消息：`.qoder-credits/` = `canvas.tsx ×20` + `report.json` | glob 全量返回（未触 100 上限）= **16 个 canvas.tsx**（9 × `[@全栈开发专家]` + 7 × `[@Design Review]`）+ `report.json` = **17 个文件** | **以 17 为准**（已回报 Lead） |
| V5 | Lead 消息其余 4 条结构事实 | 逐条独立复核**成立**：根 `package.json` read 报 `not found`；`node_modules/**` 仅 `.bin/dart.cmd` **1 个**文件；`ui-out.txt` 6 行且确为 uiautomator dump（含 `package="com.pipocket.pipocket"`、`桥接 v0.1 · pi 0.85.1`、`== 搜索 ==` 命中行）；`.pi/pi-agent-ide/` 4 个 JSON（formatters/linters/lsp-servers/extensions）；`archify-out/` 2 HTML + 2 JSON | 成立（可直接登记） |
| V6 | ISSUE-072 矛盾判定（§0.3、§2-N1） | 三处原文逐字复核：`INDEX.md:205`「⚠️ **未修**（登记类）」；`ISSUE-072.md:3`「✅ **已修并真机复验 PASS（2026-09-29，v1.1.8/120 平板）**」+ `:106-160` 七条判据全 PASS；`docs/acceptance.md:225`（O15）同记已修 PASS | **维持判定：已修，不得列入开放项** |
| V7 | ISSUE-061「Phase-4 未获批准」口径 | `ISSUE-061.md:17-21`：phase-86 用户**已批准并实现**诊断面（默认关）、真机 4 行落盘 PASS；**stall 定性一字未变（仍「不可判定」）**；`INDEX.md:194` 的「未获批准，挂起」位于「历史（保留）」段 | **口径过时 → 已更正**；stall 仍为开放项 |
| V8 | ISSUE-074 现状 | `ISSUE-074.md:1-5` 已定性「**无功能影响，仅显示不一致**」；`:46-52` 建议改出厂 `settings.json` 默认值或设置页回显，**未修**；`:54-60` 三条 `[未验证]` | 维持 A2（P1） |

## 6. 阶段二落地清单：已更正登记（矛盾/过时，逐条含依据）

> 格式遵循 SPEC §2.4：`> 已更正（2026-10-06）：原记录「…」→ 现「…」（依据：…）`

| # | 位置 | 原记录 | 现记录（依据） |
|---|---|---|---|
| M1 | `pipocket/issues/INDEX.md:205` | ISSUE-072「⚠️ 未修（登记类）」 | **已修 + 真机 PASS（v1.1.8/120）**（`ISSUE-072.md:3,106-160`；`docs/acceptance.md:225` O15） |
| M2 | `pipocket/issues/ISSUE-061.md:13` / `INDEX.md:194` 历史段 | 「Phase 4 诊断版仍不需要 / 未获批准，挂起」 | **phase-86 已批准并实现 + 真机 PASS（默认关）**；stall 定性不变（`ISSUE-061.md:17-21`） |
| M3 | `pipocket/issues/INDEX.md:113-114` | ISSUE-024 真 key 回归「状态不明」 | **phase-84 平板真机真 key 回归 PASS（v1.1.6/118）**（同文件 `:46`） |
| M4 | `pipocket/issues/INDEX.md:206` | ISSUE-073「⚠️ 两项均未修」 | **两项均已处置**：F4 改验收口径不改代码；D-C 已修 + 21 断言源码契约测试（`ISSUE-073.md:3,13-14`；`docs/acceptance.md:226` O16） |
| M5 | `00-SPEC.md:78` | `_scratch/**`「1865 个一次性证据」 | **30,024 个**（本轮 glob 实测；`_scratch/README.md`） |
| M6 | `pipocket/docs/rpc-probe.md:3,66-74` | 实测版本 pi 0.85.1 / Node 24.21.0；「尚未实测」7 项 | 当前资产为 **pi 0.87.1 / Node 26.4.0**；7 项多数已由后续 phase 补齐但**文档未回填**（`MEMORY.md:51-53`；`docs/acceptance.md:99`） |

---

## 7. TODO.md 初稿正文（阶段二直接落盘；如 `VERIFY-STALE.md` 另有判定，以该文件为准）

```markdown
# TODO.md — 下一步做什么

> **记录什么**：开放 issue、待拍板项、阻塞与验收标准 ｜ **AI 什么时候读**：开始任务时（standards.txt 职责表）
> 本文件只写「还没做完的事」；已完成的时间线一律去 [CHANGELOG.md](CHANGELOG.md)（单一权威源，见 [AGENTS.md](AGENTS.md) §5.5）。
> 生成：2026-10-06 ｜ 素材源：`pipocket/issues/INDEX.md`（216 行）、`pipocket/docs/acceptance.md` §6「未闭环项」（`:210-229`）、`pipocket/docs/progress.md`（2419 行）
> 判定纪律：矛盾记录**以最新且可验证的一方为准**，另一方进 §6「已更正登记」；无法判定的标 `[待核实]`。
> 每条三要素：**【做什么】【验收标准】【被什么阻塞】** + `（来源：…）`。

## 0. 当前阻塞（一句话）

**无唯一外部阻塞。** 历史上的「等用户 API key」已由 phase-39/64/76/81/84 分批解除，设备凭证基线为 3 家（`opencode-go` / `moonshotai-cn` / `deepseek`）；剩余阻塞只有三类：**未拍板**（路线选择）、**未执行的真机复现**（有界原则主动推迟）、**主动降级为可选**。
（来源：`pipocket/issues/INDEX.md:44,46`；`pipocket/docs/acceptance.md:216`（O7）；`_scratch/standards-reorg/00-SPEC.md:88`）

## 1. 未修缺陷 / 未闭环机制（按优先级）

### A1｜默认模型被 opencode-go 网关 410 下架（ISSUE-068）【P0 · 未修】
- **【做什么】**三条候选**并列未拍板**：① 资产侧改内置默认表 `defaultModelPerProvider["opencode-go"]`：`kimi-k2.6` → 目录里已有的 `kimi-k2.7-code`，bump `assetVersion` + 重打 APK（顺带整表复核 7 处指向 `kimi-k2.6` 的表项）；② App 侧对 `410 ModelDeprecated` 友好归因 + 一键切到可用模型；③ 设置页显式区分「默认供应商/模型」与「实际生效模型」。
- **【验收标准】**`[ ]` 空会话（开箱默认路径）首条消息不再吃 410，或失败时出中文引导 + 可一键切换；`[ ]` `kimi-k2.7-code` **真机实跑一次成功**（当前只证「在目录里、可见可选」）；`[ ]` 若走资产侧：`assetVersion` 已 bump 且老设备升级提示条按 ISSUE-032 口径出现。
- **【被什么阻塞】**无外部阻塞（发现类）；**卡在未拍板** —— 先重打资产还是先做 App 侧兜底。
- （来源：`pipocket/issues/ISSUE-068.md:1,122-127,133-147,149-160`；`pipocket/issues/INDEX.md:201`；`pipocket/docs/acceptance.md:223`（O13））

### A2｜出厂默认模型 `deepseek/deepseek-v4-flash` 不存在（ISSUE-074）【P1 · 未修】
- **【做什么】**改出厂 `app/assets/engine/settings.json` 的 `defaultModel` 为目录中真实存在的 id（`deepseek-flash` 或 `deepseek-v4-pro`），**或**设置页对该行做「解析后回显」/加说明。
- **【验收标准】**`[ ]` 设置页显示的默认值与新建会话 chip 实际生效值一致（或明示差异）；`[ ]` 不改动老设备已被用户改过的值（保持 `_ensurePiHome()` 的 write-if-missing 语义）。
- **【被什么阻塞】**无；已定性「**无功能影响、仅观感**」，**修法未拍板**。
- **【未验证】**解析/回退发生在 App 侧还是 pi 侧；「全新安装」对照未做。
- （来源：`pipocket/issues/ISSUE-074.md:1-5,10-22,24-35,46-52,54-60`；`pipocket/issues/INDEX.md:207`；`pipocket/docs/acceptance.md:227`（O17））

### A3｜compact 大会话 stall 维持「不可判定」（ISSUE-061）【P1 · 未证实/未否定】
- **【做什么】**用 **Phase-4 诊断面**（已实现、默认关：`engine_log.dart:127-138`、`engine_service.dart:268/448/535-547/557-562/596-601`）在 **>20k tokens 大会话**上做 stall 复现与/或跨供应商对照。
- **【验收标准】**`[ ]` 拿到「请求已发出 → 收到响应帧」的端到端时间差，或明确判定 stall/成功；`[ ]` 未完成前**不得**在任何文档写「stall 已解决」。
- **【被什么阻塞】**⚠️ **口径已更正** —— 「Phase-4 诊断版未获批准」是旧口径；phase-86 用户已批准并实现、1% 小会话真机落盘 4 行 PASS。剩余阻塞 = **>20k 大会话复现未执行**（有界原则），且已知 abort（3 次，3–5 秒客户端中止）在 logcat/诊断包**均无痕**。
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
- （来源：`pipocket/issues/ISSUE-073.md:3,13-14,39-45,47-50`；`pipocket/issues/INDEX.md:206`；`pipocket/docs/acceptance.md:226`（O16））

### A7｜无障碍（TalkBack）全面覆盖 【P2 · 主动降级为可选】
- **【做什么】**自绘控件（`ModelChip` / `ThinkingCard` / 工具卡折叠头 / 状态点）补 `Semantics`/`Tooltip`，并把覆盖面从「关键控件」扩到核心路径全覆盖 + TalkBack 走查。
- **【验收标准】**`[ ]` TalkBack 下「连接 → 建会话 → 提问 → 看工具调用 → 切模型」可朗读可操作；`[ ]` 与 ISSUE-037 已做的关键控件补齐不重复。
- **【被什么阻塞】**主动降级为可选（`docs/acceptance.md` O7），**需拍板做不做**。
- （来源：`pipocket/issues/INDEX.md:153-154`；`pipocket/docs/acceptance.md:216`（O7）；`pipocket/docs/progress.md:563-568`）

### A8｜SAF 单目录授权 【P3 · 降级可选】
- **【做什么】**给不愿开 `MANAGE_EXTERNAL_STORAGE` 的用户提供 SAF 单目录授权路径（需 URI→路径转换；非 primary volume 不可靠）。
- **【验收标准】**`[ ]` 单目录授权下 GUI 入口与 `/cd` 两条入口都能进入该目录且**共用同一个 `enter(path)`**（不得漂移成「按钮能进、命令进不去」）。
- **【被什么阻塞】**主动降级为可选（ISSUE-029 阶段 3）；`app-improvement-plan` 明确「**不为 Play 上架改 SAF**」（当前自签名侧载，`pipocket/docs/app-improvement-plan-2026-09-21.md:312`）。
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
| B7 | ISSUE-067/070/072 手机侧失败态 | 手机侧失败态覆盖路径复测 | `[ ]` 手机档统计条/回执在失败态下的行为有证据 | 手机侧未复测；ISSUE-072 手机档在 v1.1.8 未复测 | `ISSUE-072.md:170-171`；`INDEX.md:200,203` |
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

## 4. 工作区结构残余（待拍板 —— **非代码缺陷**，与 §1 分开）

> 均为 2026-10-06 实测事实；受「不删任何文件」纪律约束，本轮**只登记不动手**。
> 来源（统一）：Lead 实测 + 本轮独立复核（`_scratch/standards-reorg/notes-scribe-plan.md` §5）。

| # | 项 | 【做什么】 | 【验收标准】 | 【被什么阻塞】 |
|---|---|---|---|---|
| D1 | `_scratch/` 实有 **30,024** 个文件（SPEC 曾写 1865，**已更正**） | 只增不删，仅补索引（`_scratch/README.md` 已是目录地图）；后续是否物理分区/打包 | `[ ]` 十文档引用 `_scratch/` 一律「索引 + 指针」；`[ ]` 若分区，证据链引用仍可达 | **用户拍板**（本轮口径：只增不删） |
| D2 | 根 `node_modules/` 是孤儿目录 | 清理 or 保留；根**无 `package.json`**，全树 380 个 `package.json` 均在 `_scratch/` 下的 pi 资产解包目录内；该目录实测**仅 1 个文件** `node_modules\.bin\dart.cmd` | `[ ]` 归属明确（保留需在文档中声明用途；清理需用户拍板） | **用户拍板**（受「不删」约束） |
| D3 | 根 `ui-out.txt`（6578 B）无归属 | 归档 or 删除；实测为**早期 uiautomator dump + 搜索命中**（含 `package="com.pipocket.pipocket"`、`桥接 v0.1 · pi 0.85.1`） | `[ ]` 有明确去向（`archive/` 或删除）且不破坏证据链 | **用户拍板** |
| D4 | 工具目录未声明归属 | 在 [PROJECT.md](PROJECT.md)（或 `.zcodeignore`）显式声明 `.pi/pi-agent-ide/`（4 JSON）、`.qoder-credits/`（**16** canvas.tsx + `report.json` = 17 文件）、`archify-out/`（2 HTML + 2 JSON）为「工具产物、非项目资产」 | `[ ]` 声明落盘；`[ ]` 不再被误认为项目资产 | **用户拍板** |
| D5 | `pipocket/` 的 git 边界 | 记录事实：工作区根**不是** git 仓库，`pipocket/` 才是 ⇒ 根十文档**不受版本控制** | `[ ]` [PROJECT.md](PROJECT.md) 已写明该边界与后果 | **用户拍板**（「pipocket 零改动」的必然结果） |

## 5. 文档体系维护待办

| # | 待办 | 【验收标准】 | 来源 |
|---|---|---|---|
| E1 | 归档后引用核对：`archive/README.md` 来源→去向映射完整，根文档指向 `archive/standards-原文-2026-10-06.txt` 的链接可达 | `[ ]` 十文档互链无死链；`[ ]` 旧文档无丢失 | `_scratch/standards-reorg/00-SPEC.md:24-28,112-113` |
| E2 | 「已更正」口径回填：ISSUE-072（INDEX 过时）、ISSUE-061（Phase-4 已批准并实现）、ISSUE-024（状态不明 → phase-84 PASS）、ISSUE-073（两项均已处置） | `[ ]` 各文档口径一致，无「INDEX 说未修、正文说已修」类矛盾 | 本文件 §6 |
| E3 | 单一权威源纪律：进度只写 [CHANGELOG.md](CHANGELOG.md)（+ `pipocket/docs/progress.md` 过程明细） | `[ ]` TODO 只写开放项与拍板项，不写已完成时间线 | [AGENTS.md](AGENTS.md) §5.5 |
| E4 | 每次任务收尾的 lessons 复盘动作固化（`TROUBLESHOOTING → LESSONS → 是否升级 AGENTS.md`） | `[ ]` 每次收尾按此执行并登记残余到本文件 | [AGENTS.md](AGENTS.md) §5.5；`archive/standards-原文-2026-10-06.txt:215-249,330-332` |
| E5 | `pipocket/docs/rpc-probe.md` 版本口径回填（仍写 pi 0.85.1 / Node 24.21.0；「尚未实测」7 项多数已补齐） | `[ ]` 文档标注实测版本与已补齐项，或明确「历史留档」 | `pipocket/docs/rpc-probe.md:3,66-74` |

## 6. 已更正登记（**不得**再列为开放项）

| # | 项 | 最新事实 | 过时记载 | 来源 |
|---|---|---|---|---|
| N1 | **ISSUE-072**（聊天页统计条独立 SP 读方 F3） | ✅ **已修 + 真机 PASS（v1.1.8/120）**：订阅共享 `engineSelfTestReceipt` + 冷启动仅进程内无值时 SP 播种 + 统计条 32 字符截断；七条判据全 PASS；溢出回归 `logcat` 283,828 行 0 命中 | `INDEX.md:205` 仍记「⚠️ 未修」⇒ **矛盾，按正文/acceptance 判为已闭环** | `ISSUE-072.md:3,106-160`；`acceptance.md:225`（O15） |
| N2 | ISSUE-069（横屏 IME 覆盖左 rail） | ✅ 已修 + 真机 PASS（phase-86） | `INDEX.md:202` 的历史「未修、未定性」段 | `acceptance.md:224`（O14） |
| N3 | ISSUE-073 两项（F4 / D-C） | ✅ 均已处置：F4 改验收口径；D-C 已修 + 21 断言源码契约测试 | `INDEX.md:206`「两项均未修」为历史留档 | `ISSUE-073.md:3` |
| N4 | ISSUE-075（会话行点击静默 no-op） | ✅ 已修 + 真机 PASS（phase-86）；**归因更正**：原判据（dump 字节数相同）测不到颜色高亮 | 历史「未修」段落标为历史 | `INDEX.md:208`；`acceptance.md:229`（O19） |
| N5 | ISSUE-076（引擎页无法滚回顶部） | ❌ **已证伪**：真实机制 = 起手点落在日志卡内层滚动区；`Change Necessity: no-change` | 不得再按原结论改 `ScrollController`/`physics` | `INDEX.md:209`；`ISSUE-076.md:222-237` |
| N6 | ISSUE-077（App 重启后引擎未自动拉起） | ✅ **非缺陷**：自动拉起跟随 force-stop 前的引擎状态（Case A 2/2 拉起、Case B 2/2 保持停止） | 原「缺陷」登记为历史 | `ISSUE-077.md:3-11` |
| N7 | ISSUE-061 的「Phase-4 未获批准」 | ⚠️ **口径过时**：phase-86 已批准并实现 + 真机 PASS（默认关）；仅 stall 定性仍「不可判定」 | `ISSUE-071.md:117-118`、`ISSUE-061.md:13` | `ISSUE-061.md:17-21` |
| N8 | ISSUE-024「外部阻塞一个 API key」 | ⚠️ **已解除**：卡点不在 key 而在供应商目录缺项；phase-84 真机真 key 回归 PASS | `INDEX.md:113-114`「状态不明」；根 `项目记忆.md` 多处 | `INDEX.md:44-46` |
| N9 | O8 / `npm:` 来源 | ✅ 已实现 + 真机端到端 PASS（v1.1.10/122）；原 `spawn npm ENOENT` 已消除 | 旧口径「`npm:` 不可用」标为历史 | `acceptance.md:213`（O8）；`INDEX.md:211` |
| N10 | ISSUE-022 六项在线回归 | ✅ 已由 phase-64/76/81 分批完成 | 「共 6 个验收项待执行」为历史 | `INDEX.md:110-114` |

## 规范依据（standards.txt）

本文件的职责定位来自 `standards.txt` 文末职责表：**`TODO.md` = 下一步做什么 / AI 什么时候读：开始任务时**（归档原文 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt):321）。配套约束来自同文 §5「踩坑生命周期」——「可复现问题」在走完 TROUBLESHOOTING → LESSONS 后若判定**不会再次发生**，其残余必须「登记 TODO」（原文 `:236-238`），本文件即该登记面；以及 §6 FAILURES.md 的 `Preventive Rule` 精神（`：286-287`）——未闭环项必须留下可验收的判据，而不是只留一句「待办」。本文件与 [PROJECT.md](PROJECT.md)（项目是什么）、[CHANGELOG.md](CHANGELOG.md)（做过哪些修改）、[RESEARCH.md](RESEARCH.md)（外部研究资料）互链，保持单一权威源（进度不在此复述，见 [AGENTS.md](AGENTS.md) §5.5）。
```

> 落盘注意（阶段二）：① 上面代码块内的 `[AGENTS.md](AGENTS.md)` 等相对链接**保持原样**（根目录同级）；
> ② 若 `VERIFY-STALE.md` 对 ISSUE-072 / ISSUE-061 另有判定，先改 §6/§1-A3 再落盘；③ 行数预算 ≈ 200 行，远低于 500 行上限。

---

## 8. RESEARCH.md 初稿正文（阶段二直接落盘）

```markdown
# RESEARCH.md — 外部研究资料

> **记录什么**：外部研究资料 ｜ **AI 什么时候读**：Research 任务时（standards.txt 职责表）
> **判定口径（本文件的硬纪律）**：每条必须带来源（URL 或 `file:line`），并显式标注
> **【已核实】**（有本机实测 / 真机 PASS / 官方文档 + 实测对照）或 **【未核实】**（推断、待补测、本轮未复核）。
> 未核实的一律不得被下游文档当作结论引用。
> 生成：2026-10-06 ｜ 源材料：`pipocket/docs/rpc-probe.md`、`pipocket/docs/install.md`、`pipocket/docs/app-improvement-plan-2026-09-21.md`、`pipocket/ondevice-android/README.md`、`pipocket/issues/*`
> 纪律：本文件**只做外部资料索引与核实结论**，不复述项目进度（进度见 [CHANGELOG.md](CHANGELOG.md)）。

## 0. 使用说明

- **外部** = 本项目仓库之外的事实来源：pi 官方文档、随包 pi 资产源码、设备端实测、第三方方案（npm / skill / dsh）。
- 每条结构统一为：**来源 → 结论 → 对本项目的影响 → 核实状态**。
- 版本敏感：pi 资产当前为 **pi 0.87.1 / Node 26.4.0**（`pipocket/docs/acceptance.md:99`），而早期实测多发生在 **pi 0.85.1 / Node 24.21.0**（`pipocket/docs/rpc-probe.md:3`）⇒ 凡跨版本的结论都标了版本。

---

## 1. 【已核实】条目

### R1｜pi 官方文档四篇的核实结论
- **来源**：`pi.dev/docs/latest/providers`、`/models`、`/settings`、`/rpc` —— 项目内登记于 `.workbuddy/memory/MEMORY.md:51-53`（标注「已核实，别凭记忆改」）；行为侧与本机实测对照见 `pipocket/docs/rpc-probe.md`。
- **结论**：① **providers**：凭证存 `auth.json`，形如 `{type:'api_key',key,env?}`，权限 0600；② **models**：自定义端点走 `models.json` 的 `providers.<id>.baseUrl`；③ **settings**：`settings.json` 全量键以官方 settings 文档为准；④ **rpc**：RPC 命令名与官方一致，但**字段细节与本机实测有 7 处差异**（见 R3）。
- **影响**：本项目两条架构纪律的规范依据 —— 「配置写入必须走 `SettingsManager`」「新增供应商只改 `lib/providers.dart`」；任何 JSON 键名争议**一律以实测为准**（`pipocket/docs/rpc-probe.md:54`）。
- **核实状态**：【已核实】（行为层：随包资产 + 本机 RPC 实测）；⚠️ **URL 层未核实** —— 本轮未联网复核这四个 URL 的可达性（见 §2-U1）。

### R2｜RPC 命令集与能力边界
- **来源**：pi 0.87.1 随包资产 `chunk-JVUZSMYM.js` 的 command switch（`.workbuddy/memory/MEMORY.md:54`）；`pipocket/docs/rpc-probe.md`；`pipocket/issues/ISSUE-026.md`、`ISSUE-029.md`。
- **结论**：RPC 共 **33 个命令**；**没有任何 attach 或「设 cwd」的命令**；`fork` 需 `entryId`（配 `get_fork_messages`）；`clone` 无参；`compact` 可带 `customInstructions`；**流式中发 `prompt` 必须带 `streamingBehavior`（`steer`/`followUp`）**；`prompt` **只支持 `images`（base64）**，无通用 file attachment 字段；`@file` 写法在 RPC 模式被**显式拒绝**。协议本体是 **JSONL over stdin/stdout**（非 WebSocket、非 HTTP、无端口）。
- **影响**：`/cd` 与工作区切换只能靠「种 session 头行 + `switch_session`」；附件只能走 `prompt.images` / 文本内联 / `bash cat` 三通道；`rpc()` 收敛在 `EngineService` 一个函数里（未来换传输层可控）。
- **核实状态**：【已核实】（随包资产源码 + 本机实测）

### R3｜RPC 实测与官方文档的 7 处差异（以实测为准）
- **来源**：`pipocket/docs/rpc-probe.md:56-64`（实测时间 2026-09-20；pi **0.85.1** / Node v24.21.0 / Win11；原始日志 `_scratch/rpc-log.jsonl`）。
- **结论**：① `get_commands` 命令对象字段实为 `sourceInfo:{path,source,scope,origin}`（文档写顶层 `location`/`path`）；② DeepSeek usage 多出 `reasoning`（思考 token 数）；③ **`contextUsage.percent` 是「百分数单位的小数」**（`0.1671` = 0.1671%），**非 0~1 比例**（前端直接以 `%` 显示、进度条再 clamp）；④ `--no-session` 下 `get_state.data` **无** `sessionFile`；⑤ AssistantMessage 多出 `responseId`/`rawStopReason`/`thinkingSignature`；⑥ thinking 档位受 `thinkingLevelMap` 限制（`deepseek-v4-pro` 只映射 high/max，设 low 返回 success 但静默忽略）；⑦ 默认 `steeringMode` 实测为 `one-at-a-time`（文档示例 `"all"`）。
- **影响**：文档说的 7 档 thinking ≠ 所有模型都有 7 档；上下文百分比实现必须按「百分数小数」处理；会话文件字段缺失分支要兼容。
- **核实状态**：【已核实】**但版本为 pi 0.85.1** ⇒ 是否在 0.87.1 仍成立**未复测**（见 §2-U2）。

### R4｜文件进对话能力矩阵
- **来源**：`pipocket/issues/ISSUE-026.md`（查证结论）、`pipocket/issues/INDEX.md:79-90`、`pipocket/docs/rpc-probe.md`；真机证据 `pipocket/docs/acceptance.md:218`（O5）。
- **结论**：

  | 文件类型 | 能否进对话 | 通道 |
  |---|---|---|
  | 图片 jpg/png/gif/webp/bmp | ✅ 视觉输入 | `prompt.images` base64（或放工作目录让 `read` 读） |
  | 纯文本/代码/CSV/JSON | ✅ | 内联 `prompt.message` / `read` / `bash cat` |
  | PDF / Office / 压缩包 | ❌ | pi 无解析器，UI 必须明说做不到 |
  | `@file` 写法 | ❌ | RPC 模式显式拒绝（源码印证） |

- **补充**：RPC 的 `bash` 命令**默认把输出写进对话上下文**（`excludeFromContext:false`），输出落为 `role:"bashExecution"` 会话条目 ⇒ `bash cat <文件>` 是 RPC 侧「把文件内容送进对话」的正规通道；`excludeFromContext:true` 时仍写盘但加标记（= 交互式 `!!cmd`）。
- **影响**：附件 UI 的分流与拒绝文案由此矩阵决定。
- **核实状态**：【已核实】—— 图片通道已真机 PASS（平板 phase-78 + 手机 phase-85 视觉模型逐字母/三图形全对，`pipocket/docs/acceptance.md:218`）；**边界**：文本模型下 App 仍写「已作为视觉输入」而不提示该模型不支持图片（未修，见 `ISSUE-028.md` 附注）。

### R5｜工作区 = cwd（pi 没有工作区抽象）
- **来源**：`pipocket/issues/ISSUE-029.md:54-77`（索引页汇总）、`_scratch/probe-cd-switch.mjs` 实测、`.workbuddy/memory/MEMORY.md:57-65`。
- **结论**：① pi **没有「工作区」抽象**，等价物是**工作目录 cwd**；sessions 按 cwd 分组存储在 `~/.pi/agent/sessions/`；② **pi 没有 `/cd`**（内置斜杠命令 23 个），终端里换目录靠 `cd /path && pi`（cwd 进程启动时定死）；③ **`switch_session` 会采用目标 session 文件头行的 `cwd`** 并重建 runtime —— 实测：种最小 session 头行 → `switch_session` → `success`，新会话也落在该目录的 sessions 下；目标目录不存在报 `MissingSessionCwdError` 且不崩；④ `new_session` **改不了** cwd。
- **Android 拦路虎**：引擎做**裸文件系统 I/O**，SAF 选出的 URI **不能当 cwd**；要支持任意文件夹必须 `MANAGE_EXTERNAL_STORAGE`（权限引导已验证可直达 `Settings$AppManageExternalStorageActivity`）⇒ 实现路线改为「所有文件访问 + 自建目录浏览器」（`Directory(path).listSync()`，无需原生代码）。
- **影响**：`/cd` 与 GUI 按钮**共用同一个 `enter(path)`**；引擎页写死的 `/storage/emulated/0/Documents` 卡片不补权限即便接线也不可用。
- **核实状态**：【已核实】（本机脚本实测 + 真机工作区切换 PASS，`pipocket/issues/INDEX.md:51`）

### R6｜设备端安卓开发路线（Termux + 四档探针）
- **来源**：`pipocket/ondevice-android/README.md:1-23`；`pipocket/issues/ISSUE-051/052/053/054/055.md`。
- **结论**（全部真机验证）：

  | 档 | 内容 | 结论 |
  |---|---|---|
  | 轻量 Java | `android-build.sh`（aapt→javac→d8→zipalign→apksigner） | ✅ 端到端 PASS（AI 写的 App 装机运行） |
  | 档 1 Kotlin | `kotlinc` + API36 `android.jar` + `core-lambda-stubs` | ✅ PASS（Kotlin/Java 双回归） |
  | 档 3 Gradle/AGP | gradle 9.7.1 + 伪 SDK + AGP 9.1.0 + androidx | ✅ 探针与产品化 PASS（`setup-gradle-sdk.sh` + `gradle-build.sh` + `template-gradle`） |
  | Compose | AGP 内置 Kotlin 2.2.10 + compose 插件 2.2.10 + UI 1.11.4 + material3 1.4.0 | ✅ 探针与 `template-compose` PASS |

- **限制（如实）**：Gradle 路线 **NDK / 多模块 / release 签名未验证**；Gradle 需 VPN 放行回环；Termux 需保持运行；安装需用户点确认；设备上读不到别的 App 的 logcat。
- **影响**：PiPocket 侧依赖 `TermuxBridgeReceiver`（广播替代 `am startservice`）+ FileProvider 安装桥。
- **核实状态**：【已核实】（`pipocket/issues/INDEX.md:179-183` 各档真机 PASS）

### R7｜dsh（DeepSeek Harness）平板版本状态
- **来源**：`项目记忆.md:1308-1343`（2026-09-2x 平板实测段）。
- **结论**：① npm `next` **0.1.7-rc.1 不可行** —— 新增原生依赖 `node-addon-require-builtin` 在 npm 上**无 android-arm64 产物**（可选平台包只覆盖 darwin/linux/win），包内无源码可编译 ⇒ `dsh web` 启动即 `MODULE_NOT_FOUND`；② 按用户约定**回退 npm latest `0.1.5-rc.3`**，FunnelCakes `setup.sh` 原样重跑通过；③ **rc.3 认证坑**：dsh web cookie 写死 `SameSite=Strict`（`dsh-client-connection/lib/index.js:293`），从外部 App 打开 token URL 时顶层跨站导航不带 cookie ⇒ 永远 "authentication required"；打补丁 `Strict→Lax` 后正常（**升级 dsh 后需重跑** `~/dsh/fix-dsh-samesite.sh`）；④ 现状：`dsh --version` = 0.1.5-rc.3，服务 `127.0.0.1:3080`；⑤ `start_dsh.sh` 已加固（硬编码 `HOME/PREFIX/DSH_HOME` + cookie jar 探活）以修「3080 上跑的是另一个 DSH_HOME 实例 ⇒ token 对不上」。
- **影响**：设备端「能跑什么 Node 应用」的边界证据 —— **原生依赖无 android-arm64 预编译产物即不可行**（与 ISSUE-048「真二进制进不了 jniLibs」同族教训）；dsh 是平板上的独立服务，与 PiPocket 无代码耦合。
- **核实状态**：【已核实】（平板实测记录；来源文件为待归档的根 `项目记忆.md`，归档后指向 [CHANGELOG.md](CHANGELOG.md)）

### R8｜archify skill 的安装路径机制
- **来源**：`pipocket/issues/ISSUE-049.md:10-17,25-27,64-68`（真机验收 PASS，2026-09-22，小米平板）；`ISSUE-047/048`（`pi install git:…` 不可用）。
- **结论**：archify 本来就是 **Agent Skill**，pi 原生支持 `settings.json` 的 **`skills` 数组直接指路径**，于是**绕开 git 与 npm**：① 本机 `git clone --depth 1 --filter=blob:none --sparse` + `sparse-checkout set archify`（只取 skill 子目录）；② `adb push` 到 `/sdcard/pipocket-skills/archify`；③ 设置页「扩展与技能 → skills（本地技能路径）」填该路径并保存；④ 重启引擎。真机结果：模型能复述 skill 名与 description、按 SKILL.md 流程执行、产物经官方 `validate --quality showcase` **9/9 全过（0 errors / 0 warnings）**。
- **发现的 gap 及其修复**：设备 bash 环境里**没有 `node`** ⇒ 依赖 node 的 skill 工具链跑不了。**修法（已实施，phase-80/v1.1.4）**：启动引擎时写 `<support>/bash_env.sh` 并注入 `BASH_ENV` + `PIPOCKET_NODE_BIN=<nativeLibraryDir>/libnode.so`，脚本内定义 shell 函数 `node() { "$PIPOCKET_NODE_BIN" "$@"; }`（**不带 `exec`**；**不做 `which`/PATH 垫片** —— App 私有目录文件被 SELinux 拒 exec）。真机判据：bash 里 `node -v` → `v26.4.0`。
- **已知边界**：只对 bash（含嵌套 bash）生效；`sh -c node …` 或 Python `subprocess` 直接 `execve("node")` 仍找不到；**bash 里的裸 `npm`/`npx` 是否可用未验证**（`npm:` 走的是 pi 的 `npmCommand` 注入，不是 PATH 垫片，见 `pipocket/docs/acceptance.md:137-140`）。
- **核实状态**：【已核实】（真机加载 + 官方 9/9 校验 + `node -v` 真机判据）

### R9｜移动应用工程评审的三批次路线（外部评审输入 → 已落地）
- **来源**：`pipocket/docs/app-improvement-plan-2026-09-21.md:1-19`（基线 git `78eec28` = phase-28；数据 = release APK 实际解包统计 + 真机实测 + 源码通读）；落地情况见 `pipocket/issues/INDEX.md:124-148`。
- **一句话结论**：**功能广度已经领先，工程健壮性明显落后** ⇒ 先停止加功能，做「可信 + 底座」两批，再回头补体验缺口。
- **三批次与落地**：A「可信」P0（生命周期止血 / 自愈对账 / 资产版本号）✅ phase-29/30/31；B「底座 + 观感」P1（EventHandler + chat_reducer + 测试收编 / 拆 `chat_page.dart` / 日志落盘脱敏 / 图标闪屏 / edge-to-edge）✅ phase-32/33/34；C「功能缺口」（文件插入 / 复制重新生成 / 长会话渲染 / 连通性自检 / 会话搜索）✅ phase-35，**D7 无障碍仍为降级可选**。
- **可复用量化事实**：APK 解压中**引擎资产（node + ICU + pi + 依赖库）占 ≈90%**，Flutter 本体 <8MB ⇒ **在 Flutter 层做瘦身收益 <1MB，性价比极低**（来源：`pipocket/docs/app-improvement-plan-2026-09-21.md:39-40`）；`chat_page.dart` 当时 49KB/~1400 行已到拆分临界点；`targetSdk 36` ⇒ Android 15+ **强制 edge-to-edge**。
- **明确不做（及理由）**：Flutter 层硬砍包体（`:311`）；**为 Play 上架改 SAF 单目录授权**（当前自签名侧载，`MANAGE_EXTERNAL_STORAGE` 合法且已在用，`:312`）；引入 `file_picker` 等第三方插件（保持自写 MethodChannel 风格，`:313`）；现做多会话并行（pi 单 runtime 不支持，`:314`）；大改主题系统（来源：`pipocket/docs/app-improvement-plan-2026-09-21.md:311-315`）。
- **核实状态**：【已核实】（评审为外部输入，落地结论已由后续 phase 真机验证）

### R10｜供应商/凭证排查与 pi CLI 的反直觉行为
- **来源**：`.workbuddy/memory/MEMORY.md:71-74,120-134`；`pipocket/issues/INDEX.md:105-108`；`ISSUE-024/047/048/078`。
- **结论**：① **假 key 即可复现绝大多数问题**（会拿到规范错误 JSON），不需要用户提供真 key —— 步骤：解 APK 内 `pi.tgz` 拿到真 pi → 用 managed node 起 RPC（`PI_CODING_AGENT_DIR=<临时home>` + `auth.json`）→ 发 `get_state`/`get_available_models`/`set_model`/`prompt` 读原始事件 JSON（脚本 `_scratch/probe-kimi.mjs` 可复用）；② pi 失败时 `message_end` 的 `content` 是**空数组**，错误在 `errorMessage` + `stopReason:'error'` ⇒ App 必须专门处理，否则错误被静默丢弃；③ `pi install <source>` **来源必须带前缀**（`npm:` / `git:` / `https://` / `ssh://` / `./`），裸名字报 `Path does not exist`；④ **pi 参数错误时退出码仍是 0** ⇒ 判成败看输出文本而不是 exitCode；⑤ `--mode rpc` 属非交互模式 ⇒ `defaultProjectTrust=ask` 的实际行为是**忽略项目级资源**（`ask` ≡ `never`，不弹框），只有 `always` 才加载 `.pi/settings.json` 与项目扩展，要信任需 `--approve`；⑥ Kimi 三条产品线 key 不通用：ID 必须含 `moonshotai-cn`（中国站）/ `moonshotai`（国际站），`kimi-coding` 是**会员订阅专用**（只认 OAuth Bearer），填开放平台 key 必然 401。
- **影响**：「先本地复现，别瞎猜」的方法论来源；③④ 是 ISSUE-047/066 的记录依据。
- **核实状态**：【已核实】（本机脚本复现 + 真机回归；`npm:` 一项已由 phase-86 真机端到端 PASS，`pipocket/docs/acceptance.md:213`）

---

## 2. 【未核实】/ 待补（**不得**被当作结论引用）

| # | 项 | 现状 | 待补动作 | 来源 |
|---|---|---|---|---|
| U1 | pi 官方文档四个 URL 的可达性与当前版本 | 项目内登记为「已核实」；**本轮未联网复核**（联网检索被策略拒绝，未取得外部快照） | 下次 Research 任务联网复核 URL 与版本；或明确「以随包资产实测为准，不依赖线上文档」 | `.workbuddy/memory/MEMORY.md:51-53` |
| U2 | R3 的 7 处差异是否在 pi **0.87.1** 仍成立 | 实测发生在 **0.85.1**；当前资产 0.87.1（assetVersion 6） | 用 `_scratch/probe-*.mjs` 对 0.87.1 重跑对照 | `pipocket/docs/rpc-probe.md:3`；`pipocket/docs/acceptance.md:99` |
| U3 | `rpc-probe.md` §三「尚未实测」7 项 | 文档仍标 ⚠️；其中多数已由后续 phase 补齐（工具调用链、`extension_ui`、`switch_session`/`fork`/`clone`/`get_entries`/`export_html`、会话文件格式、`bash` 直连、`prompt.images`） | 回填文档或标注「历史留档」（已登记 [TODO.md](TODO.md) §5-E5） | `pipocket/docs/rpc-probe.md:66-74` |
| U4 | compact 跨供应商 stall 对照 | **不可判定**（大会话复现未执行；3 次 abort 无 logcat/诊断包痕迹） | 见 [TODO.md](TODO.md) §1-A3 | `pipocket/issues/ISSUE-061.md:17-21`；`pipocket/docs/acceptance.md:212`（O12） |
| U5 | `pi install git:` / `https:` / `ssh:` 来源 | 仍不可用（沙盒无 git；ISSUE-048 方案 A 全量回滚） | 无排期（已判 NO-GO） | `pipocket/issues/INDEX.md:165-166` |
| U6 | bash 环境里裸 `npm`/`npx` 是否可用 | **未验证**（`npm:` 可用走的是 `npmCommand` 注入，非 PATH 垫片） | 真机 bash 跑 `npm -v` 取证 | `pipocket/docs/acceptance.md:137-140` |
| U7 | npm 落盘后权限/可写性；修正后的降级路径 | 未验证（需构造「漏打 npm.tgz 的包」） | 见 [TODO.md](TODO.md) §1-A4 | `pipocket/issues/INDEX.md:211` |

## 3. 外部方案索引（采纳 / 否决 —— 避免重复调研）

| 方案 | 结论 | 理由 | 来源 |
|---|---|---|---|
| pi 原生 `skills` 路径机制（装 skill） | ✅ **采纳** | 绕开 `git:`/`npm:` 两条不可用来源；官方 `validate --quality showcase` 9/9 | `ISSUE-049.md:10-27` |
| pi 的 `npmCommand` 注入（内置 npm） | ✅ **采纳**（v1.1.10 落地） | 真机端到端 PASS；代价 +3,389,865 B | `pipocket/docs/acceptance.md:213` |
| `BASH_ENV` + `PIPOCKET_NODE_BIN` 注入 node | ✅ **采纳**（v1.1.4 落地） | 规避 SELinux 拒 exec 私有目录；不用 PATH 垫片 | `ISSUE-049.md:64-68` |
| SAF 单目录授权 | ⏸ **降级可选** | 引擎需裸路径 cwd；非 primary volume 不可靠；当前自签名侧载 | `pipocket/issues/ISSUE-029.md:435-454`；`pipocket/docs/app-improvement-plan-2026-09-21.md:312` |
| `pi install git:…` 系列 | ❌ **否决**（NO-GO） | 沙盒无 git；jniLibs 二进制与 wrapper 均被 SELinux/命名限制挡死 | `pipocket/issues/INDEX.md:165-166` |
| 引入 `file_picker` 等第三方插件 | ❌ **否决** | 保持自写 MethodChannel 风格 | `pipocket/docs/app-improvement-plan-2026-09-21.md:313` |
| Flutter 层硬砍包体 | ❌ **否决** | 引擎资产占 ≈90%，Flutter 层收益 <1MB | `pipocket/docs/app-improvement-plan-2026-09-21.md:39-40,311` |
| 多会话并行 | ❌ **否决** | pi 单 runtime 不支持，UI 应明示「同时只有一个活跃会话」 | `pipocket/docs/app-improvement-plan-2026-09-21.md:314`；`pipocket/issues/INDEX.md:213-214` |

## 规范依据（standards.txt）

本文件的职责定位来自 `standards.txt` 文末职责表：**`RESEARCH.md` = 外部研究资料 / AI 什么时候读：Research 任务时**（归档原文 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt):322）。「已核实 / 未核实」二分法来自同文 §4 的 MUST 精神——**先查证再动手**（原文 `:189-196`：Read the relevant source files / Search for existing implementations），以及本项目 [AGENTS.md](AGENTS.md) §5.3「没有证据不得写 PASS：不可复现/不可达的如实写『未验证 / 不可判定』」。本文件与 [TODO.md](TODO.md)（未闭环项）、[MEMORY.md](MEMORY.md)（长期稳定知识）、[DECISIONS.md](DECISIONS.md)（为什么这么设计）互链。
```

> 落盘注意（阶段二）：① `app-improvement-plan-2026-09-21.md` 的行号**已在本轮补齐**（量化事实 `:39-40`、明确不做 `:311-314`）—— 落盘时照抄，不要再留「明确不做节」这类无行号引用；
> ② 行数预算 ≈ 130 行；③ 与 [TODO.md](TODO.md) §1-A3/A4 的交叉引用保持一致（U4/U7）。

---

## 9. 阶段二完成记录（2026-10-06）

- `task-5`：revision 1 → `claim`（rev 2）→ 落盘 → `complete`（rev 3）。
- 交付：根 `TODO.md`（**158 行**）、根 `RESEARCH.md`（**157 行**）；本 notes 保留为侦察与初稿底稿（§7/§8 的正文与落盘版差异 = T1 覆盖项）。
- **落盘版相对 §7/§8 初稿的增改（全部来自 T1）**：
  1. TODO §6 增 **N11**（`INDEX.md:137` ISSUE-034「口径待拍板」→ **已拍板**，依据 `progress.md:2237-2238`）+ §6 表头增 **A-20 覆盖面依据**（19 处状态标记：真错 2、过时 1、无误 16）；
  2. TODO §6 增 4 条 `> 已更正（2026-10-06）：…` 独立标注（ISSUE-072 / ISSUE-061 / ISSUE-024 / ISSUE-034）；
  3. TODO §4-D1 补「**42 个顶层子目录**」（A-09）；§4-D3 按 **A-12** 改写为「归属已明确（经用户确认保留的一次性工具输出，非文档）」；§4-D4 补 `archify-out/` 的 assetVersion 5→6 校正（A-11/A-15）；
  4. TODO §1 开头增「本节只含开放项，ISSUE-072 等一律在 §6」；§2-B7 注明「ISSUE-072 主体已修，本条仅指手机档未复测」；§5 增 E6（INDEX 状态标记五档化）；
  5. RESEARCH 新增 **§2「文档 vs 实测差异 D1–D8」**（A-23 `acceptance.md:35`、A-21 `PRD.md:25`、A-08/D3-D4、A-07/D5、A-06/D6、A-22/D7、A-20-1/D8）与 **§3「易误读 M1–M5」**（A-24(1)(2)(3)、A-14、A-18），U 表增 **U8**（opencode-go 其余 28 项未探活）；
  6. 两份文档的「规范依据（standards.txt）」小节均按 **A-17** 只链 `archive/standards-原文-2026-10-06.txt`，无指向根 `standards.txt` 的断链。
- **未覆盖（不属本 owner 文档域，如实登记）**：A-02（`progress.md:1946` 历史行）、A-03/A-04（`.workbuddy/memory/MEMORY.md`）、A-10（证伪，无需改）、A-13（CHANGELOG/archive 去重）、A-16（archive 进行中，已在 TODO §5-E1 引用）、A-19（证伪，AGENTS 域）、S1/S2/S3/S4/S7（MEMORY/PROJECT/CHANGELOG/progress 域）。
- **未自验项**：`git -C pipocket status --porcelain` 需 shell（阶段 3 未解锁）；本 owner 全程只写 `TODO.md` / `RESEARCH.md` / 本 notes，未触碰 `pipocket/**`。
