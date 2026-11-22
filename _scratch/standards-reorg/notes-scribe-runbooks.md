# notes-scribe-runbooks —— T3 阶段一只读侦察笔记

> 作者：scribe-runbooks ｜ 时间：2026-10-06 ｜ 状态：**阶段一（T1 未完成，只读）**
> 本阶段**未写任何根目录文档**。待 Lead 发「T1 完成」→ 读 `VERIFY-STALE.md` → claim task-3 → 写四份正式文档。
> 依据：`_scratch/standards-reorg/00-SPEC.md`（冻结）+ `C:\Users\12648\Desktop\standards.txt`（336 行，模板原文）。

---

## 0. 侦察已读来源（全部只读）

| 源 | 读取范围 | 用途 |
|---|---|---|
| `_scratch/standards-reorg/00-SPEC.md` | 全 114 行 | 结构/职责/硬约束/映射 |
| `C:\Users\12648\Desktop\standards.txt` | 全 336 行 | **四套模板原文**（§1 LESSONS / §2 TROUBLESHOOTING / §3 DECISIONS / §6 FAILURES） |
| `.workbuddy/memory/MEMORY.md` | 全 134 行（重点 :67-134） | TROUBLESHOOTING 主源 |
| `pipocket/issues/INDEX.md` | 全 216 行 | FAILURES / DECISIONS 线索 |
| 根 `项目记忆.md` | :1-95 / :95-394 / :395-694 / :694-863 / :860-1189 / :1190-1549 | LESSONS / FAILURES / DECISIONS 主源 |
| `pipocket/.git/logs/HEAD` | 全 115 行（reflog，phase-01→phase-86） | **commit 哈希权威来源** |
| `pipocket/issues/ISSUE-073.md` | :1-120（共 151） | F4 / D-C 精确状态 |
| `pipocket/issues/ISSUE-075.md` | :1-90（共 138） | 归因更正轨迹 |
| 根 `AGENTS.md` | Lead 已升级版本（被 steer 注入） | 互链目标 + 规则口径 |

**模板原文核对结论（必须遵守）**：
- standards.txt §1 LESSONS：`### 问题 / ### 结果 / ### 原因 / ### Lesson / ### 以后`（原文 :35-57）。
- standards.txt §2 TROUBLESHOOTING：`### Symptoms / ### Diagnosis / ### Root Cause / ### Fix / ### Verification`（原文 :70-108，`Fix` 与 `Root Cause` 在原文里丢了 `###`，本项目补全为标题）。
- standards.txt §3 DECISIONS：`## <日期> — <标题>` + `### Decision / ### Rejected / ### Reason / ### Consequence`（原文 :126-148）。
- standards.txt §6 FAILURES：`## F-001` + `### Task / ### Agent / ### Attempt / ### Failure / ### Cause / ### Fix / ### Lesson / ### Preventive Rule`（原文 :261-287）。
- standards.txt 职责表 10 行（原文 :312-324）+ 最重要一条「LESSONS.md 是『我学到了什么』，AGENTS.md 是『以后绝对不能再犯什么』」（:328）+ 收尾复盘指令（:332）。
- 踩坑生命周期（原文 :219-248）：Task → 执行 → 遇到问题 →（一次性｜可复现→TROUBLESHOOTING→LESSONS→会不会再发生？→YES→AGENTS.md）。

---

## 1. LESSONS.md 条目清单（目标 ≥12 条；每条 = 标题 + 证据出处 + 一句话结论）

| # | 标题（Lesson 一句话结论） | 证据出处 |
|---|---|---|
| L1 | **错误必须显式处理**：pi 失败时 `message_end.content` 是空数组、错误在 `errorMessage`＋`stopReason:'error'`，按 blocks 是否为空决定入库 ⇒ 整条错误被静默丢弃 | 根 `项目记忆.md:443-462`；commit `e2655fe`（phase-19，自称"本 App 最严重的 bug"）；`.workbuddy/memory/MEMORY.md:127-128` |
| L2 | **解析用户输入要保守优先**：宁可原样返回让下游报错，也不能"智能"改写有效值（无条件 `split('=').last` 会破坏含 `=` 的 key） | 根 `项目记忆.md:494-538`；commit `94baa2b`（phase-20）；`_scratch/verify-parse.dart` 18 用例 |
| L3 | **写测试要先让测试失败**：第一版正则的 `foo=bar` 误剥与 `export` 不剥都是测试抓出来的，不是读代码看出来的 | 根 `项目记忆.md:537-538` |
| L4 | **假 key 本地复现方法论**：解 APK 内 `pi.tgz` + node 起真 RPC 读原始事件 JSON，比真机截图瞎试快一个数量级 | 根 `项目记忆.md:472-476`；脚本 `_scratch/probe-kimi.mjs`；`.workbuddy/memory/MEMORY.md:120-128` |
| L5 | **验收不能看模型自己的话**：ISSUE-021 曾据模型回复判"工具调用闭环 PASS"，实际 bash 一直是坏的 | 根 `项目记忆.md:856-865`；commit `984c265`（phase-44）；ISSUE-021 顶部更正 |
| L6 | **「某功能一直没用过」最危险**：工具卡输出坏了 → bash 坏了没人发现，两个 bug 互相掩盖多个 phase | 根 `项目记忆.md:884-885`、`:856-861` |
| L7 | **现象为真 ≠ 归因成立**：判据本身也可能是错的（dump 字节数不变测不到颜色高亮；「回不了顶」9/10 次方向就错了） | ISSUE-075.md:30-33；ISSUE-076（INDEX.md:209）；AGENTS.md §5.3 |
| L8 | **`flutter test` 在本机起不来**（`Unable to connect to flutter_tester process`）⇒ 需要断言的逻辑抽成无 flutter 依赖的纯 dart 文件 | 根 `项目记忆.md:426-427`、`:520-521`、`:679-680`；commit `9fb0687`（phase-32）；ISSUE-033/046 |
| L9 | **点按坐标一律从 uiautomator 取，绝不目测截图**：截图是缩放后的 720 宽，目测点 1889,232 点空、真实是 1889,612 | 根 `项目记忆.md:423-425`；`.workbuddy/memory/MEMORY.md:95-98` |
| L10 | **每次点击前必须重新 dump**：设备会旋转/进自由窗口，同一按钮 x 从 1951 变成 2953 | `.workbuddy/memory/MEMORY.md:96-98` |
| L11 | **uiautomator 不给全部文本 `content-desc`**（小字号/行内）⇒ 截图才是可靠 oracle；但坐标仍取 uiautomator | 根 `项目记忆.md:221`；`.workbuddy/memory/MEMORY.md:100` |
| L12 | **前台 Service ≠ 免死金牌**：OEM 的 `o-stop` 由 Activity 失去前台触发，与 Service 级别无关；保活靠电池白名单+持久化标记 | 根 `项目记忆.md:1089-1124`；commit `ea536c2`（phase-49）；ISSUE-050 |
| L13 | **别想当然**：SELinux 的 execve 检查在 shebang 解析**之前**，检查的是被 exec 的文件 ⇒ 私有目录 wrapper 脚本也不可执行 | 根 `项目记忆.md:1001-1013`；ISSUE-048 NO-GO；commit `a88851e` |
| L14 | **构建必须前台跑，且 robocopy 与 flutter build 分两条命令**：合一条/后台跑都在 `2m1s` 静默死掉 | `.workbuddy/memory/MEMORY.md:77-80`；根 `项目记忆.md:131-135`；AGENTS.md §5.2 |
| L15 | **「交付物是否追平代码」不必重打验证**：反查产物特征（字符串/assetVersion/残留文件）即可对账，比对的是"用户拿到的那份 APK" | 根 `项目记忆.md:1051-1053`、`:1077-1078` |
| L16 | **双源文档必然漂移**：进度同时写根 `项目记忆.md` 与 `docs/progress.md` 导致表头停在 phase-68、根记忆停在 phase-76，本次十文档整理即动因 | SPEC.md:80-90（S4/S7）；根 `项目记忆.md:1349`、`:1459-1461`；AGENTS.md §5.5「单一权威源」 |

> 候补（若需 ≥12 条之外的备选）：L17 长按会被 `SelectableText` 系统菜单消费（复制入口必须避开长按，`项目记忆.md:704-705`）；L18 本地回显必须与发出的 message 逐字一致（否则回显去重失败双份显示，`项目记忆.md:719-722`）；L19 SnackBar 位置随键盘跳，截屏检测要扫两个 band（`项目记忆.md:1377-1378`）。

---

## 2. TROUBLESHOOTING.md 条目清单（目标 ≥8 条；Runbook）

| # | 标题 | 证据出处 |
|---|---|---|
| T1 | **某供应商不能用 / 稳定 401** → Kimi 三条产品线 key 不通用，`kimi-coding` 是会员订阅专用（只认 OAuth Bearer），开放平台 key 必须选 `moonshotai-cn`(api.moonshot.cn/v1) / `moonshotai`(api.moonshot.ai/v1) | `.workbuddy/memory/MEMORY.md:120-134`；根 `项目记忆.md:542-591`；commit `4b10c0d`（phase-21）；ISSUE-024 |
| T2 | **引擎起不来 / 资产过期** → marker 与内嵌 `assetVersion` 不一致；冷启动过期时引擎**起不来**，运行中改 marker 则提示条不可达 | ISSUE-073.md:54-93（D-C 根因 `engine_service.dart:98-104`、`engine_setup.dart:112-121`、`engine_service.dart:234/597`）；phase-86 已修（`:121-130`）；`.workbuddy/memory/MEMORY.md:81-83` |
| T3 | **构建失败：Gradle lock / 后台看门狗 / 镜像缺 keystore** 三种死法 + 前台跑 + `workers.max=1` | `.workbuddy/memory/MEMORY.md:67-88`；根 `项目记忆.md:96-97,131-146,593-597`；commit `f0b710b`（phase-12） |
| T4 | **`flutter CLI` 报 `Failed to find git`** → 直接用 SDK 自带 `dart.exe analyze`（不需要 git）；根因是托管 PATH 不传给 dart 子进程 | 根 `项目记忆.md:11-14`、`:46-52`；`.workbuddy/memory/MEMORY.md:68` |
| T5 | **真机 UI 验证陷阱**（截图 vs uiautomator / `input text` 拼音合成 / 锁屏黑图 / `exec-out screencap` UTF-16 损坏 PNG） | `.workbuddy/memory/MEMORY.md:89-118`；根 `项目记忆.md:219-221`、`:423-425`、`:957-961`、`:1040` |
| T6 | **compact 无响应（大会话 >10 分钟）** → `httpIdleTimeoutMs` 默认 300s × `retry.maxRetries=3` ⇒ 最坏 ≈20min；设置页已可调小；**stall 定性仍「不可判定」** | 根 `项目记忆.md:1387-1438`；`.workbuddy/memory/MEMORY.md`（未收）；ISSUE-061（INDEX.md:194）；commit `f72bfb1`/`867efa0`（phase-67/68） |
| T7 | **沙盒把特定路径卡死**（写/删/改名全"拒绝被访问"，ACL 正常）→ **会话相关**，先重开会话重试；绕过用 `git hash-object -w` + `update-index --cacheinfo` | 根 `项目记忆.md:176-180`、`:366-373`；phase-17 已自行恢复 |
| T8 | **工作区 `/cd` 切换失败** → 目标目录不存在报 `MissingSessionCwdError`（不崩）；SAF URI 不能当 cwd（引擎做裸 FS I/O） | `pipocket/issues/INDEX.md:54-77`；`.workbuddy/memory/MEMORY.md:47-55`；commit `a93d51a`/`78eec28`（phase-27/28） |
| T9 | **判引擎"没起来"用错判据** → 子进程名是 `pi` 不是 `node`；正确判据 `ps -A -o PID,PPID,USER,NAME \| grep ' u0_a349 '`，PPID=App 主进程 | `.workbuddy/memory/MEMORY.md:105-107`；根 `项目记忆.md:370-371`；commit `478b79d`（phase-17） |
| T10 | **诊断包里没有错误行**（失败只上屏不落盘）→ 现口径：引擎日志只保证 start/exit + `[ext-ui]`；prompt 级错误行**实测未达成** | ISSUE-073.md:11-50、`:109-119`；`_scratch/tb81/evidence2/T6_diagnostics_after_fail.txt` L8/L127 |
| T11 | **`pi install` 四来源**：`git:`/`https:`/`ssh:` → `spawn git EACCES`；`npm:` → 曾 `spawn npm ENOENT`（**phase-86 内置 npm 后已可用**）；本地路径与 skills 路径可用 | 根 `项目记忆.md:1054-1060`；`pipocket/issues/INDEX.md:166-167`、`:211`；commit `6718864`（phase-86） |

---

## 3. FAILURES.md 条目清单（目标 ≥10 条；F-00N）

> Agent 字段口径：历史记录普遍**未标注执行者**（记录里只有"我/本次会话"），一律写「未标注（明细见 issue/commit）」；不虚构 Claude/GPT 之类。

| # | Task | Failure 一句话 | 证据出处 |
|---|---|---|---|
| F-001 | 修「kimi 无法对话」 | **错误被静默丢弃**：`message_end` 空 content 走 `_absorbMessage`，401/402/429/5xx/网络错误全被吞，UI 无任何显示 | 根 `项目记忆.md:438-462`；commit `e2655fe` |
| F-002 | 剪贴板导入 key | **截断 bug**：无条件 `split('=').last` 破坏含 `=` 的合法 key（`sk-abc=def` → `def`） | 根 `项目记忆.md:485-538`；commit `94baa2b` |
| F-003 | ISSUE-021 bash 工具链验收 | **误判 PASS**：看模型自己回复的 "Output: hello-pocket-99" 就判闭环，实际 bash 一直坏、工具卡输出从不上屏 | 根 `项目记忆.md:856-865`；commit `984c265` |
| F-004 | kimi 401 归因 | **归因错误**：先怀疑"key 含 `=` 被截断"，真因是 `lib/providers.dart` 缺 `moonshotai`/`moonshotai-cn`（用户唯一可选 Kimi 选项就是错的） | 根 `项目记忆.md:524-567`；commit `4b10c0d`；ISSUE-024 |
| F-005 | 交付物同步 | **release APK 落后代码 3 个 phase**（`releases/` 仍是 phase-12 那份，代码已到 phase-16） | 根 `项目记忆.md:325-326`、`:344-357`；commit `478b79d`（phase-17 追平） |
| F-006 | ISSUE-048 沙盒补 git（用户拍板方案 A） | **NO-GO 全量回滚**：真二进制进不了 jniLibs 确切名 + 私有目录 wrapper 被 SELinux 拒 exec（三条路全堵死） | 根 `项目记忆.md:999-1013`；commit `a88851e`；ISSUE-048 |
| F-007 | ISSUE-061 compact 大会话 | **未定性**：stall 现象为真（两供应商都 stall 且都先扣费），但 >20k 大会话复现未做、跨供应商对照**不可判定** ⇒ **不得写成「已解决」** | `pipocket/issues/INDEX.md:194`；ISSUE-061 末节；phase-84 两次 abort 记录 |
| F-008 | ISSUE-034「错误行落盘」验收 | **实测未达成**：失败后诊断包引擎日志段只有 `引擎启动/退出`，无本次失败行；phase-86 拍板**改验收口径、不改代码** | ISSUE-073.md:11-50、`:109-119`；`_scratch/tb81/evidence2/T6_diagnostics_after_fail.txt` L8/L127 |
| F-009 | ISSUE-058 修 2「运行态资产过期提示条」 | **构造不出/未复现（FAIL）**：运行中改 marker 回前台不出条（hits=0）；根因 `assetsNeedsUpdate` 只算一次 + 冷启动过期引擎起不来 ⇒ 二者无法共存。**phase-86 已修**（重算 + 文案并列实际值/期望值） | ISSUE-073.md:54-93、`:121-130`；`_scratch/tb81/evidence3/TASK8_REPORT.md` §3 |
| F-010 | ISSUE-075 会话行点击静默 | **判据不成立**（原「dump 字节数完全相同 ⇒ 确认缺陷」测不到纯颜色高亮）：现象为真、归因被更正；真实缺口 = 成功后无文字反馈也不跳页。**phase-86 已修** + 归因更正 | ISSUE-075.md:28-33、`:88-90`；commit `6718864` |
| F-011 | ISSUE-076「引擎页回不了顶」 | **已证伪**：正常手势可一路回顶（到顶指纹与启动态逐字节相同）；真实机制是同轴嵌套滚动被内层吃掉，且原记录 10 次尝试中 9 次方向就是错的 ⇒ `Change Necessity: no-change`（按原结论改代码属改错地方） | `pipocket/issues/INDEX.md:209`；ISSUE-076 二轮定位节 |
| F-012 | 测试体系 | **`flutter test` 在本机起不来**；且 `tools/run-logic-tests.ps1` **一直是坏的**（UTF-8 无 BOM，PS 5.1 按 GBK 解析 ParserError）——此前"逻辑测试全绿"都是手动逐文件跑的 | 根 `项目记忆.md:426-427`、`:962-966`；commit `bcee9c8`（phase-45） |
| F-013 | phase-72~74 v2 UI 重写 | **上屏回显丢失**：`setTitle/setStatus/setWidget` 实际不上屏（v1.1.0~v1.1.2），而文档记「上屏成立」 | `pipocket/issues/INDEX.md:198`；ISSUE-065；commit `47ed993`（phase-79 修复） |
| F-014 | ISSUE-063 D8 | **可见性假象**：原记「`kimi-k2.6` 不在 `get_available_models`、无法从 picker 切回」，phase-81 真机实为 32 项列表第 13 行（picker 单屏 7 行）⇒ 记录更正 | `pipocket/issues/INDEX.md:196`；commit `cbfe9d8`（phase-81） |
| F-015 | phase-17 提交 | **`.gitignore` 漏匹配**：`releases/*.apk` 不匹配 `*.apk.phase12.bak` ⇒ `git add -A` 把 54.8MB 备份二进制提交进 git，事后 `git rm --cached` + 补规则 | 根 `项目记忆.md:366-369`；commit `19d19f2` |
| F-016 | ISSUE-056 扩展信任开关 | **纯 UI 摆设**：本地对照实验证实无 `--approve` 时扩展根本不加载（此前只写了开关没接线） | reflog `56a61a0`（phase-58）；`pipocket/issues/INDEX.md:189` |
| F-017 | phase-66 compact 回执 | **假成功**：「压缩完成：~1626 → ~1626」实为 pi 返回 `success=false` 而旧代码不检查就显示"完成"（phase-67 已修） | 根 `项目记忆.md:1368-1374`、`:1397-1398`；commit `f72bfb1` |
| F-018 | ISSUE-077 引擎未自动拉起 | **说法被后续对照实验更正**：task-28 判"未自动拉起"，task-30 证明自动拉起跟随 force-stop 前的引擎状态（Case A 2/2 拉起、Case B 2/2 保持停止）⇒ 非缺陷 | `pipocket/issues/INDEX.md:210`；ISSUE-077 |
| F-019 | ISSUE-056 记录 | **误记「值导入包别名 shim 未做」**：实际已随 phase-61 assetVersion 5 进资产（pi.tgz 内 4 项） | reflog `cbfe9d8`；`pipocket/issues/INDEX.md:189` |
| F-020 | phase-69 真机自动化 | **误操作事故**：自动化把 `/uidemo` 当普通消息发出，触发一次真实回合（bash grep），会话 +8 条 ≈ +$0.005，已中止并向用户说明 | 根 `项目记忆.md:1440-1441` |
| F-021 | 未修项（如实登记） | **ISSUE-068**（默认模型被 opencode-go 网关 410 下架，**未修**）、**ISSUE-072**（聊天页统计条独立 SP 读方，**未修**）、**ISSUE-074**（出厂默认模型在官方目录不存在，**未修**，仅观感不一致） | `pipocket/issues/INDEX.md:201,205,207` |
| F-022 | phase-86 内置 npm 交付 | **HEAD↔产物差异**：`extractNpm` 降级修正发生在 v1.1.10 构建**之后** ⇒ 交付的 v1.1.10 APK 内仍是旧写法，随下一版交付 | reflog `9539fde`；`pipocket/issues/INDEX.md:211` |

---

## 4. DECISIONS.md 条目清单（目标 ≥8 条；ADR）

| # | 日期 | 标题 | 证据出处 |
|---|---|---|---|
| D1 | 2026-09-20 | **B1 纯本机单 APK**（否决 App ↔ 电脑桥接）：二维码/配对移除，ISSUE-001~005 降级可选 | 根 `项目记忆.md:5`；reflog `4ff59cc`（phase-04）；`pipocket/issues/INDEX.md:27-38` |
| D2 | 2026-09-20 | **UI 风格锁定 C（Material You 种子色板）**：亮度三档 × 种子色选择器 + 持久化 | reflog `41d8fe7`（phase-07「A2 v1.0 锁定 C 风格」）；`pipocket/issues/INDEX.md:15`（008 依赖「用户选定风格」） |
| D3 | 2026-09-20 | **签名 release keystore 方案**：RSA 4096 / 30 年 / CN=PiPocket，PKCS12、keyPassword=storePassword；凭据在 `key.properties`（gitignore）；`signingConfig` 用 `rootProject.file()` | 根 `项目记忆.md:161-166`；reflog `f0b710b`（phase-12） |
| D4 | 2026-09-21 | **引擎资产 `assetVersion` 版本号机制**：marker 写 JSON，旧文本 marker/解析失败一律 `needsUpdate`；**更新 pi.tgz/so 必须 bump**，否则老用户升级后仍跑旧 pi | reflog `49fb2f4`（phase-31）；根 `项目记忆.md:624-627`；实证 `984c265`(3)、`4cbd072`(4)、`c59752a`(5)、`6718864`(6) |
| D5 | 2026-09-21 | **纯逻辑抽取 + 纯 dart 测试路线**：因 `flutter test` 本机起不来，把需断言逻辑抽成无 flutter 依赖文件 + `tools/run-logic-tests.ps1` | reflog `9fb0687`（phase-32）；根 `项目记忆.md:658-663`、`:679-680`；`pipocket/issues/INDEX.md:136` |
| D6 | 2026-09-20 | **两条执行通道刻意分离**：① 常驻 `--mode rpc`（JSONL 帧）② 一次性 CLI（`runCli`/`piVersion`，纯文本）；混用会污染帧解析 | `.workbuddy/memory/MEMORY.md:26-27`；根 `项目记忆.md:339-341`（ISSUE-023 规格）；`AGENTS.md` §5.1 |
| D7 | 2026-09-20 | **工作区用真实路径而非 SAF**：SAF URI 不能当 cwd ⇒ 改「所有文件访问 + 自建目录浏览器」，直接 `Directory(path).listSync()` | `pipocket/issues/INDEX.md:64-75`；`.workbuddy/memory/MEMORY.md:56-60` |
| D8 | 2026-09-20 | **工作区入口「GUI 为主，两个都做」**：GUI 消灭"手打 Android 长路径"，`/cd` 复用同一 `enter(path)`；两条入口必须共用 | reflog `38c0a9e`（phase-26 入口选型）；`pipocket/issues/INDEX.md:68-72` |
| D9 | 2026-09-29 | **内置 npm（ISSUE-078）**：`app/assets/engine/npm.tgz`（npm 11.19.0 整棵目录，全程离线），`assetVersion` 5→6；解压失败**不得连累 pi 安装**（降级退回 `spawn npm ENOENT`） | reflog `6718864`（phase-86）+ `9539fde`（降级移入方法体）；`pipocket/issues/INDEX.md:211` |
| D10 | 2026-09-24 | **第三方包引入口径放开**：前提是不违反 PRD §0「零额外 token 消耗」总原则；平台通道类仍优先自写 MethodChannel | `pipocket/issues/INDEX.md:215-216`；reflog `4cbd072`（phase-56 记 PRD §0 总原则） |
| D11 | 2026-09-20 | **安全约定：拒绝接收用户 API key**：敏感凭证不进对话/日志/记忆；用假 key 本地复现通常够定位 | 根 `项目记忆.md:478-481`；`AGENTS.md` §5.4 |
| D12 | 2026-09-23 | **设备端安卓开发走 Termux 路线**（Java+框架 API 一档 → 后续 Kotlin/Gradle/Compose 四档探针全部真机 PASS） | reflog `2453926`（phase-50）→ `72a6e44`/`9f20c8b`/`8446124`/`dbb2371`；`pipocket/issues/INDEX.md:175-183` |
| D13 | 2026-09-29 | **ISSUE-073 F4 改验收口径、不改代码**：ISSUE-034 验收限定为「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」，「prompt 级错误行落盘」**另立新项并如实标注"实测未达成"** | ISSUE-073.md:109-119；reflog `6718864` |
| D14 | 2026-09-29 | **compact 诊断面只在私有副本、改动不进仓库**：`tb86-diag` 同 versionCode 122 覆盖装平板，事后装回正式版（默认关的帧落盘不进主干） | `pipocket/issues/INDEX.md:194`；reflog `6718864` |
| D15 | 2026-09-20 | **明令不做**：Flutter 层抠包体、为 Play 上架改 SAF（当前侧载分发）、多会话并行（pi 单 runtime 不支持） | `pipocket/issues/INDEX.md:213-214`；根 `项目记忆.md:830` |

---

## 5. 待填内容 / 待 T1 确认项

1. **等 `_scratch/standards-reorg/VERIFY-STALE.md`**（T1，auditor 进行中）——四份文档里所有过时记录必须按清单改写并带 `> 已更正（2026-10-06）：…` 标注（SPEC §2.4）。当前**只写了笔记，未落根文档**。
2. **口径红线（已在本笔记锁死，写文档时逐条复核）**：
   - ISSUE-061 compact stall：**「不可判定」**，不得写「已解决」；只写了 Phase-4 诊断面已实现且真机 PASS，>20k 大会话 stall 复现未做、跨供应商对照不可判定。
   - ISSUE-068 / 072 / 074：**「未修」**。
   - ISSUE-073 F4：**「口径已改、错误行落盘实测未达成」**（不是"已修"）。
   - ISSUE-075 / 076：保留**「原归因 → 更正后」**轨迹，不得只留结论。
   - ISSUE-058 修 2：写成「曾未复现（FAIL）→ phase-86 已修（代码级 + 源码契约测试 21 断言）」，不得只写"已修"吞掉历史。
3. **SPEC §4 清单里与本任务相关的项**：
   - S2（内嵌 pi 0.85.1 → **0.87.1**，assetVersion **6**，依据 commit `4cbd072`/`6718864`）——TROUBLESHOOTING/DECISIONS 里若提版本必须用新值。
   - S5（「待用户 key 回归 / 唯一外部阻塞」**已解除**）——不得把"等用户 API key"写成当前阻塞；phase-39/64/76/81/84 已分批解除。
   - S6（ISSUE-024 真 key 回归：INDEX `:113-114` 说"状态不明" vs `:46` 说 phase-84 已 PASS）——FAILURES/决策里引用时以 **phase-84 PASS** 为准。
   - S1/S3/S4/S7 主要落在 PROJECT/MEMORY/CHANGELOG/TODO（非本任务），但 TROUBLESHOOTING 若引用仓库路径必须写 `F:\workspace\pi-mobile\pipocket`。
4. **互链目标**（写文档时验证存在）：`AGENTS.md`、`PROJECT.md`、`MEMORY.md`、`TODO.md`、`CHANGELOG.md`、`RESEARCH.md`、`archive/standards-原文-2026-10-06.txt`。当前根目录**只有 `AGENTS.md`**（Lead 已写），其余待 T2/T4 产出 ⇒ 互链按相对路径写，不保证"此刻可点"，这属正常。
5. **长度预算**：单文档 ≤500 行（SPEC §2.6）。按上面条目数估算：LESSONS 16 条 × ~13 行 ≈ 210 行；TROUBLESHOOTING 11 条 × ~18 行 ≈ 200 行；FAILURES 22 条 × ~11 行 ≈ 240 行；DECISIONS 15 条 × ~11 行 ≈ 165 行 —— 均在预算内，**但 FAILURES 取 22 条偏满，落盘时若超 500 行则收敛到 14~16 条并给 INDEX 指针**。
6. **每条结尾统一**：`（来源：<file>:<line> / ISSUE-0NN / commit <hash>）`；四份末尾各加 `## 规范依据（standards.txt）` 小节（引用 §1/§2/§3/§6 原文要点 + 职责表对应行 + 踩坑生命周期）。
7. **禁写清单**：不写 `PROJECT.md`/`MEMORY.md`/`CHANGELOG.md`/`TODO.md`/`RESEARCH.md`/`AGENTS.md`；不碰 `pipocket/**`（**只读引用**是允许的）；不删任何文件。

---

## 6. 下一步（阶段二，收到 Lead「T1 完成」后）

1. `team_task_get task-3` → `team_task_update action=claim`（带最新 revision）。
2. `read _scratch/standards-reorg/VERIFY-STALE.md`，把与四份文档相关的每条落到对应条目（改写 + `已更正` 标注）。
3. 依次 `write` `LESSONS.md` → `TROUBLESHOOTING.md` → `FAILURES.md` → `DECISIONS.md`。
4. 自检：行数 ≤500、模板小节齐全、互链可达、无编造 commit/issue、口径红线逐条复核。
5. `team_task_update action=complete` → `send_message` 给 `lead` 报路径 + 行数 + 条目数 + 遗留问题。

> 注：任务号以 `team_task_get` 为准 = **task-4**（本笔记早期误写 task-3）。

---

# 阶段一·第二轮补强（2026-10-06）：四份文档初稿正文

> 本节 = **阶段二的落盘蓝本**：四个 ` ```markdown ` 围栏内的内容即逐字待写入根目录的文档正文。
> 本轮补强新增：① 四份完整初稿；② 素材核实（ISSUE-061/071/072/075/076 + acceptance.md + reflog 逐个复核 commit）；
> ③ **修正上一轮笔记的错误**（见 §7，含 ISSUE-072 状态误判、项目记忆.md 覆盖范围误判）。

## 7. 本轮核实结论（先读这一节，它推翻了上一轮的部分素材）

### 7.1 已推翻/修正的上一轮素材（**必须按新值写文档**）

| # | 上一轮笔记的写法 | 核实后的实际 | 依据 |
|---|---|---|---|
| N1 | F-021 / 口径红线：「**ISSUE-072 未修**」 | **ISSUE-072 已修并真机复验 PASS（2026-09-29 phase-85，v1.1.8/120）**：补丁 `chat_page.dart` **+38/−4**、冻结 sha256 `E1E744CB…F252`（1654 行），统计条改订阅共享 `engineSelfTestReceipt` + 32 字符截断；tb-dev task-26 B **七条判据全 PASS**（断网失败不再显旧 `5.6s ✓`、联网成功 hero 与统计条同为 `1.7s ✓`、四栏同屏三处同值、旋转不回退、冷启动读 SP、`logcat` 283,828 行溢出 0 命中） | `pipocket/issues/ISSUE-072.md:3,106-160`；`pipocket/docs/acceptance.md:164-170`、§6 O15（`:225`） |
| N2 | 「`pipocket/issues/INDEX.md` ISSUE-072 = 未修 ⇒ 作为矛盾登记」 | **矛盾方向要写反**：INDEX.md **才是过时的一方**（`:205` 仍写「⚠️ **未修**（登记类）…需协调写盘」），ISSUE 正文与 acceptance 已记已修 | `pipocket/issues/INDEX.md:205` vs `ISSUE-072.md:3`、`acceptance.md:225` |
| N3 | F-009 / 口径红线：「ISSUE-058 修 2 → phase-86 已修」 | **正确，但 INDEX 未同步**：`INDEX.md:191` 仍只写「未复现（FAIL）」，未记 phase-86 的修复 | `pipocket/issues/INDEX.md:191` vs `INDEX.md:206`（ISSUE-073 行已记已修） |
| N4 | 「根 `项目记忆.md` 多处」隐含其覆盖到 phase-86 | **根 `项目记忆.md` 只覆盖到 phase-76**（1549 行，末节 = 「09-27 phase-76」）；**全文 grep `phase-8[0-9]` = 0 命中** ⇒ 凡 phase-77~86 的事实**不得**引根 `项目记忆.md`，只能引 `pipocket/docs/progress.md` / `ISSUE-0NN` / `acceptance.md` / reflog | `项目记忆.md:1520`（末节）；grep `phase-86\|phase-8[0-9]` 无命中 |
| N5 | T11：「`npm:` 曾 `spawn npm ENOENT`（**phase-86 内置 npm 后已可用**）」 | 方向对，**但要补一条更硬的边界**：`extractNpm` 降级修正发生在 v1.1.10 构建**之后** ⇒ **交付的 v1.1.10 APK 内仍是旧写法**，随下一版交付（该路径在包内 `npm.tgz` 存在时不可达） | `pipocket/issues/ISSUE-078.md`（INDEX.md:211 摘要）；reflog `9539fde` |
| N6 | 「内嵌 pi 0.87.1 / assetVersion 6」 | **正确**（`assetVersion` 5→6 由内置 npm 触发；`piVersion` 保持 0.87.1） | reflog `4cbd072`（phase-56 升 0.87.1）、`6718864`（phase-86 升 assetVersion 6）；`acceptance.md:99,101` |

### 7.2 已逐个复核为**真**的素材（可直接写）

- **reflog 全部命中**：`pipocket/.git/logs/HEAD` 共 115 行；本轮逐个核对以下 commit 均在该文件中且 phase 标签一致 ——
  `4ff59cc`(phase-04)、`41d8fe7`(phase-07)、`f0b710b`(phase-12)、`478b79d`(phase-17)、`19d19f2`(phase-17 fix)、
  `e2655fe`(phase-19)、`94baa2b`(phase-20)、`4b10c0d`(phase-21)、`38c0a9e`(phase-26)、`a93d51a`(phase-27)、
  `78eec28`(phase-28)、`49fb2f4`(phase-31)、`9fb0687`(phase-32)、`3693ba9`(phase-33)、`984c265`(phase-44)、
  `bcee9c8`(phase-45)、`a88851e`(phase-48)、`ea536c2`(phase-49)、`2453926`(phase-50)、`4cbd072`(phase-56)、
  `56a61a0`(phase-58)、`c59752a`(phase-60)、`f72bfb1`(phase-67)、`867efa0`(phase-68)、`1def50f`(phase-72~74)、
  `47ed993`(phase-79)、`cbfe9d8`(phase-80/81 docs)、`6718864`(phase-86)、`9539fde`(phase-86 fix)。
- **`flutter test` 起不来**：两处独立记载，原文 `Unable to connect to flutter_tester process`（tester WebSocket 失败）——
  `项目记忆.md:426-427`、`:520-521`。
- **`tools/run-logic-tests.ps1` 曾一直是坏的**：`bcee9c8`（phase-45）commit 标题含「附带修 run-logic-tests.ps1 缺 BOM」；
  当前基线 **24/24**（`acceptance.md:99`）。
- **「release APK 落后代码 3 个 phase」**：`项目记忆.md:325-326`（phase-12 的 14:38 那份未随 phase-13/15/16 更新）、
  `:347`（待办原文「当前落后 3 个 phase」）、`:357`（phase-17 已覆盖追平）。
- **镜像目录 + keystore 前置检查**：`项目记忆.md:594-597`（`rootProject.file()` + robocopy 只同步 `app/` 子树 ⇒
  镜像根从没有 keystore ⇒ `validateSigningRelease` 失败，白跑 6 分钟）、`.workbuddy/memory/MEMORY.md:91-93`。
- **看门狗掐后台任务**：`项目记忆.md:131-135`（两种死法：kotlin-dsl accessors `.lock` 拒绝访问；或 2 分钟静默失败、
  日志 0 字节、不 spawn java）、`.workbuddy/memory/MEMORY.md:87-90`（合一条命令 `2m1s` 静默死；后台跑日志停在
  tree-shaking 之后、Duration 恰好 2m1s、已复现 3 次 ⇒ 直接重试）。
- **截图 vs uiautomator**：`项目记忆.md:423-425`（目测点 `1889,232` 点空、真实是 `1889,612`）、
  `.workbuddy/memory/MEMORY.md:105-110`（每次点击前重新 dump；同一按钮 x 从 1951 → 2953；报的就是屏幕坐标不需换算）。
- **诊断包三层脱敏**：`项目记忆.md:664-666`（ISSUE-034 / `3693ba9`：`sk-token`/`Bearer`/JSON 凭证字段三层脱敏，
  auth 只列供应商 id）、`acceptance.md:75`。
- **引擎子进程名是 `pi` 不是 `node`**：`.workbuddy/memory/MEMORY.md:115-117`；`项目记忆.md:360-362`（pid 6262 `pi`，
  PPID=19602 App 主进程，UID u0_a349）。

## 8. 四份文档初稿正文（阶段二逐字落盘）

### 8.1 → `LESSONS.md`

```markdown
# LESSONS.md —— 踩坑后得到的经验

> **本文件 = 经验层**：记录「这次做任务学到了什么，以后遇到类似问题应该怎么做」。
> 分工：以后绝对不能再犯的规则 → [AGENTS.md](AGENTS.md)；具体故障怎么排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)；
> AI 失败复盘 → [FAILURES.md](FAILURES.md)；长期架构决策 → [DECISIONS.md](DECISIONS.md)。
> 规范来源：`standards.txt` §1，原文归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
>
> **一句话**：LESSONS.md 是「我学到了什么」，[AGENTS.md](AGENTS.md) 是「以后绝对不能再犯什么」。
> 当某条教训被证明会重复发生时，必须把它从本文件升级成 AGENTS.md 的规则。

## 怎么用这份文件

每条 Lesson 固定五节：`### 问题` / `### 结果` / `### 原因` / `### Lesson` / `### 以后`（小节名逐字来自 standards.txt §1 的模板）。
每条末尾给 `（来源：…）`；来源只写真实存在的文件:行号 / issue 编号 / commit 哈希。

---

## L1 错误必须显式处理，不能靠「内容非空」隐式判成功

### 问题
用户报「kimi 无法对话、deepseek 可以」。第一反应是查 kimi 的 key 与端点。

### 结果
不是 kimi 的问题、也不是 key 的问题：**任何供应商**的 401/402/429/5xx/网络错误都会被静默丢弃，UI 上什么都不显示。
本项目自评「最严重的 bug」。

### 原因
pi 的失败事件形状是 `message_end` + `content: []`（空数组）+ `stopReason: 'error'` + `errorMessage: "<原始错误>"`；
而收尾代码写的是 `if (msg.blocks.isNotEmpty) _msgs.add(msg)` ⇒ blocks 为空 ⇒ **整条错误被丢弃**。
按「内容是否为空」决定是否入库，等于把所有错误分支交给一个与错误无关的条件。

### Lesson
- 判「成功/失败」必须读**显式的成功位或错误字段**（`errorMessage != null || stopReason == 'error'`），
  不能用「内容非空」这类间接信号代替。
- 原始错误必须附在末尾、绝不吞掉；能给出可执行下一步的，映射成动作行（401 重录 Key 并重启引擎 / 402 充值 /
  429 稍后重试 / 5xx 换供应商 / 超时查网络与 Base URL）。

### 以后
新增任何 RPC 分支时，先问「**失败长什么样**」，并让失败路径有 UI 可见的出口。
（来源：根 `项目记忆.md:438-462`；commit `e2655fe`（phase-19）；`.workbuddy/memory/MEMORY.md:121-122`）

---

## L2 解析用户输入要保守优先：宁可原样返回，也不要「智能」改写

### 问题
修剪贴板导入 API key 时，顺手用 `split('=').last` 剥掉 `KEY=` 前缀。

### 结果
`sk-abc=def` 这类**含 `=` 的合法 key 被截断成 `def`** —— 引入了一个会破坏有效凭证的新 bug。

### 原因
「剥前缀」的直觉假设了「`=` 只出现一次且一定在开头」；base64 风格 key 不满足这个假设。
无条件取 `.last` 让**非法输入的容错**变成了**合法输入的破坏**。

### Lesson
- 解析要**保守优先**：不确定就原样返回，让下游去报错，而不是替用户猜。
- 只剥**明确认识**的前缀（`export ` / 已知键名 + `=`），其余一律不改写。

### 以后
写解析器先列「哪些输入是合法的」，再列「哪些要改写」；两组有交集时，改写必须能证明不破坏合法输入。
（来源：根 `项目记忆.md:485-538`；commit `94baa2b`（phase-20）；18 用例断言脚本 `_scratch/verify-parse.dart`）

---

## L3 写测试要先让测试失败

### 问题
第一版正则写完看着「没问题」。

### 结果
测试抓出两个反直觉缺陷：`foo=bar` 被误剥、`export KEY=v` 反而没剥。这两个都不是靠读代码看出来的。

### 原因
正则的边界行为无法靠肉眼推演；只有把**正例与反例**同时写成断言，错误假设才会暴露。

### Lesson
「先写会失败的断言，再让它变绿」不是形式主义 —— 它是唯一能证伪「我觉得对」的手段。

### 以后
任何解析/映射/状态机改动，先补**反例断言**（合法值不该被改、非法值不该静默通过），再改实现。
（来源：根 `项目记忆.md:537-538`）

---

## L4 假 key 本地复现：比真机截图瞎试快一个数量级

### 问题
「某供应商不能用」这类问题，在真机上只能看到「发出去了、没反应」。

### 结果
解 APK 内 `app/assets/engine/pi.tgz` + 用 managed node 起真 RPC + 假 key 跑一次，
**直接拿到原始事件 JSON**，一次定位到根因（见 L1）。

### 原因
真机链路上有 5 层（UI → RPC 帧 → 引擎 → provider → 回程），截图只能看到最后一层的**表象**；
本地探针把中间层全部变成可读文本。

### Lesson
- 排查供应商/协议类问题：**先本地复现拿到原始报文**，再去真机验 UI。
- 假 key 通常就够 —— 错误路径与真 key 相同，且**不需要用户交出凭证**。

### 以后
遇到「UI 没反应」先问：能不能本地起真引擎、打印原始帧？能就不要先上真机。
（来源：根 `项目记忆.md:443-449`、`:472-476`；`.workbuddy/memory/MEMORY.md:130-134`；脚本 `_scratch/probe-kimi.mjs`）

---

## L5 验收不能看模型自己的话

### 问题
验收 ISSUE-021 的 bash 工具链时，看到模型回复里有 `Output: hello-pocket-99` 就判了 PASS。

### 结果
**误判**：内置 bash 实际一直是坏的（`libiconv.so` 错命名），工具卡实时输出也从不上屏。
两个 bug 互相掩盖了好几个 phase。

### 原因
模型的回复是**它自己说的话**，不是工具真的跑过的证据。工具的原始输出才是。

### Lesson
- 验收要看**证据链的源头**：UI 里的工具卡原始输出，或引擎原始事件 JSON。
- 模型转述、摘要、复述一律**不构成证据**。

### 以后
任何「工具真的执行了」的结论，必须能指向一份**非模型生成**的产物（工具卡 dump / 原始帧 / 设备端文件）。
（来源：根 `项目记忆.md:856-865`、`:881-885`；commit `984c265`（phase-44）；`pipocket/issues/ISSUE-021.md` 顶部更正）

---

## L6 「某功能一直没用过」是最危险的状态

### 问题
工具卡输出坏了很久，没人发现。

### 结果
它把 bash 坏掉这件事**一起掩盖了** —— 两个缺陷互为掩护，跨多个 phase 未被察觉。

### 原因
一条链路上有两个独立缺陷时，后一个的失败会被前一个的沉默吸收；「没人报错」不等于「没问题」。

### Lesson
「从来没人用过」的功能 = 零覆盖区，**风险高于已知的坏功能**（坏功能至少有反馈）。

### 以后
排查时要主动找「**从来没被验证过的路径**」；修好观测面（让输出能上屏）之后，隐藏缺陷会立刻自己现形。
（来源：根 `项目记忆.md:856-861`、`:884-885`）

---

## L7 现象为真 ≠ 归因成立：判据本身也可能是错的

### 问题
ISSUE-075「引擎运行中单击会话行无反应」用判据「点击前后 uiautomator dump 字节数完全相同 ⇒ 确认缺陷」。

### 结果
**现象为真、判据不成立**：会话列表的「当前会话」标记是**纯颜色高亮 + 左侧 accent 边**，
uiautomator 的 dump **看不到颜色变化** ⇒ 该判据根本测不到高亮是否移动。
ISSUE-076「引擎页回不了顶」同理**被证伪**：正常手势可一路回顶（到顶 dump 与启动态逐字节相同），
真实机制是同轴嵌套滚动被内层吃掉，且原记录 10 次尝试中 **9 次方向就是错的**。

### 原因
判据是「用某个可观测量代理某个不可观测量」。代理关系不成立时，判据会给出**看起来确定**的错误结论。
两次事故的共同点：判据都建立在「字节数/dump 差异」上，而**真实信号不在 dump 里**。

### Lesson
- 下结论前先验证**判据本身**：它测的是我想测的东西吗？有没有可能目标信号根本不进入这个观测量？
- 现象（体感）与归因（机制）要分开写；归因错了不代表现象是假的，反之亦然。

### 以后
任何「确认缺陷/确认修复」的判定，必须能回答一句：**如果结论是错的，这个判据会怎么表现？**
答不出就换判据（截图、原始帧、代码契约测试）。
（来源：`pipocket/issues/ISSUE-075.md:30-33`、`:88-98`；`pipocket/issues/ISSUE-076.md:5-9`、`:18-58`；
`pipocket/issues/INDEX.md:208-209`；[AGENTS.md](AGENTS.md) §5.3）

---

## L8 `flutter test` 在本机起不来 ⇒ 把要断言的逻辑抽成无 flutter 依赖的纯 dart

### 问题
想给聊天状态机、key 解析、工作区路径写单测。

### 结果
`flutter test` 在本机环境**起不来**（`Unable to connect to flutter_tester process`，WebSocket upgrade 失败）。

### 原因
flutter_tester 的 WebSocket 通道在本机环境建立不起来 —— 环境问题，不是测试写法问题。

### Lesson
不要与工具链对抗，改变**代码形状**去适配可用的验证手段：
把需要断言的逻辑抽成**不 import flutter** 的纯 dart 文件，用 `dart run` 直接跑断言脚本。

### 以后
新增逻辑时先判断「它能不能不依赖 flutter」；能就抽出来放进 `app/test/logic/`，
由 `pipocket/tools/run-logic-tests.ps1` 统一跑（当前基线 24/24）。
（来源：根 `项目记忆.md:426-427`、`:520-521`、`:658-663`、`:679-680`；commit `9fb0687`（phase-32）；
[AGENTS.md](AGENTS.md) §5.3）

---

## L9 点按坐标一律从 uiautomator 取，绝不目测截图

### 问题
按截图目测点击目标位置。

### 结果
点 `1889,232` 点空了，真实坐标是 `1889,612`。

### 原因
截图是**缩放后的 720 宽**，与设备真实坐标空间不是同一套；目测必然引入缩放误差。

### Lesson
截图是**看渲染结果**的 oracle，**不是取坐标**的 oracle。坐标只能来自 `uiautomator dump` 的 `bounds`。
且 `uiautomator` 报的就是屏幕坐标，**不需要换算**。

### 以后
真机自动化固定两步：先 dump 取 bounds，再按 bounds 点。绝不写「目测得到的数字」。
（来源：根 `项目记忆.md:423-425`；`.workbuddy/memory/MEMORY.md:105-109`）

---

## L10 每次点击前必须重新 dump

### 问题
用上一次 dump 的坐标连续点击。

### 结果
点不中：设备会旋转/进自由窗口，**坐标空间随时变** —— 实测同一按钮 x 从 1951 变成 2953（超过旧屏宽 2136）。

### 原因
坐标是「某一时刻的布局快照」，不是稳定标识；把快照当常量用，布局一变就失效。

### Lesson
「重新 dump」是唯一纪律；按 `content-desc` 定位（`_scratch/devtap.py`）比缓存坐标更稳。

### 以后
任何多点位脚本，每步操作前重新取一次坐标。
（来源：`.workbuddy/memory/MEMORY.md:105-109`）

---

## L11 uiautomator 看不到全部文本 ⇒ 截图才是可靠 oracle（但坐标仍取 uiautomator）

### 问题
想用 dump 断言某段文字渲染出来了。

### 结果
uiautomator 对**部分 Flutter Text（小字号/行内）不给 `content-desc`** ⇒ dump 里查不到，但屏幕上确实有。

### 原因
Flutter 自绘文本与 Android 无障碍树的映射不完整；dump 是**子集**，不是屏幕的完整投影。

### Lesson
两种 oracle 分工明确：**截图判「渲染成不成立」，uiautomator 判「坐标在哪」**。
反过来用会同时得到假阴性与假阳性。

### 以后
验收 UI 渲染时先截图；需要程序化字符串比对时，只在 dump **确实包含**该节点时才用它。
（来源：根 `项目记忆.md:221`；`.workbuddy/memory/MEMORY.md:110`；`ISSUE-075.md:93-96`）

---

## L12 前台 Service ≠ 免死金牌

### 问题
以为挂了前台 Service 就不会被系统杀。

### 结果
ColorOS 实测：**未加白时切后台约 26 秒**被系统 `o-stop` 杀掉；前台 Service 不豁免。

### 原因
`o-stop` 由 **Activity 失去前台**触发，与 Service 级别无关。保活取决于厂商电池白名单，不是 Android 组件级别。

### Lesson
保活要三层一起做：**电池白名单引导 + 持久化标记 + 崩溃自愈**；不能只靠前台 Service。

### 以后
换 ROM 必须重新实测保活（各家省电策略不同，不能推断）。
（来源：根 `项目记忆.md:1089-1124`、`:1116-1124`；commit `ea536c2`（phase-49）；`pipocket/issues/ISSUE-050.md`；
`pipocket/docs/acceptance.md:201-202`）

---

## L13 别想当然：SELinux 的 execve 检查在 shebang 解析之前

### 问题
ISSUE-048 用户拍板方案 A（资产里补 git），预期「把真二进制放进 App 私有目录就能跑」。

### 结果
**NO-GO，全量回滚**：真二进制进不了 jniLibs 的确切名；私有目录里的 wrapper 脚本也被 SELinux 拒 exec。

### 原因
SELinux 的 `execve` 检查发生在 **shebang 解析之前**，检查的是**被 exec 的那个文件** ⇒
即使 wrapper 内容是 `exec /path/to/libnode.so ...`，wrapper 本身先被拒。
（后来 bash 里可用 node 是靠 shell **函数**转发，不是 PATH 垫片脚本 —— 同一个教训的正解。）

### Lesson
平台安全策略的**判定顺序**比「逻辑上应该可行」更重要；先查「哪一步先被拦」，再设计绕法。

### 以后
任何涉及 App 私有目录可执行文件的方案，先做**最小真机探针**验证可 exec，再谈产品化。
（来源：根 `项目记忆.md:999-1013`、`:1026-1032`；commit `a88851e`（phase-48）；`pipocket/issues/ISSUE-048.md`；
`pipocket/docs/acceptance.md:129-131`）

---

## L14 构建必须前台跑，且 `robocopy` 与 `flutter build` 必须分两条命令

### 问题
把「同步镜像 + 构建」合成一条命令、或放进后台任务跑。

### 结果
两种死法：合成一条会以 **`2m1s` 静默死掉**（日志停在第一行、无报错、连 `EXIT` 行都没写）；
后台跑（`run_in_background`）会被 **~2 分钟看门狗掐掉**（日志停在 tree-shaking 之后、无错误输出、Duration 恰好 `2m1s`）。
另有第三种：kotlin-dsl accessors `.lock` 报「拒绝访问」（换全新 `GRADLE_USER_HOME` 也一样）。

### 原因
后台任务容器会干扰 JVM 的 FileLock / 句柄；~2 分钟看门狗是硬时限。这不是 Gradle 的问题，是执行环境的问题。

### Lesson
- 构建**一律前台**跑；`robocopy` 与 `flutter build` **分成两条命令**。
- 失败先**直接重试一次**（第二次通常成功），不要先怀疑代码。

### 以后
见 [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T3 的完整 Runbook（含 keystore 前置检查与可用命令）。
（来源：根 `项目记忆.md:131-135`、`:140-146`；`.workbuddy/memory/MEMORY.md:79-90`；[AGENTS.md](AGENTS.md) §5.2）

---

## L15 「交付物是否追平代码」不必重打验证

### 问题
想确认 `releases/` 里的 APK 是否包含最新代码改动。

### 结果
不必重打：**反查产物特征**即可对账 —— 查特定字符串、`assetVersion`、残留文件是否在包内。

### 原因
构建产物是可被解剖的：源码改动会留下可观测痕迹（字符串/资产版本/文件存在性）。
对账的对象是「**用户拿到的那份 APK**」，不是 HEAD。

### Lesson
「产物 ↔ HEAD 对账」是一个**可离线完成的检查**，不需要再花 6 分钟构建。
（注意：这只是必要条件 —— 反查通过不代表全部改动都在，重大交付仍应重打。）

### 以后
交付前固定跑一次产物特征反查；`acceptance.md` §4 的构建台账就是对账记录。
（来源：根 `项目记忆.md:1051-1053`、`:1077-1078`；`pipocket/docs/acceptance.md:87`）

---

## L16 双源文档必然漂移：进度只能有一个权威源

### 问题
进度同时写根 `项目记忆.md` 与 `pipocket/docs/progress.md`。

### 结果
两边都停在不同位置：`progress.md` 表头长期停 phase-68 / v1.0.6，根记忆停在 phase-76，实际已到 phase-86 / v1.1.10。
**本次十文档整理就是被这个漂移直接触发的。**

### 原因
同一事实有两个写入点 ⇒ 任何一次只更新一边都会产生分歧；分歧不会自愈，只会累积。

### Lesson
「**单一权威源**」不是洁癖：进度只写 [CHANGELOG.md](CHANGELOG.md)（+ `pipocket/docs/progress.md` 作过程明细），
其他文档只**指针引用**、不复制。

### 以后
新增任何「状态/进度/版本」字段前，先确认它已有唯一权威位置；没有就先建，不要并行维护。
（来源：根 `项目记忆.md:1044-1048`、`:1459-1461`；`_scratch/standards-reorg/00-SPEC.md` §4 S4/S7；
`pipocket/docs/acceptance.md:99`；[AGENTS.md](AGENTS.md) §5.5）

---

## 候补 Lesson（素材已备，暂不展开）

- **L17 长按会被 `SelectableText` 的系统菜单消费**：正文的复制入口必须避开长按（改走右上角菜单）。
  （来源：根 `项目记忆.md:704-705`；commit `8e21c72`（phase-35 fix））
- **L18 本地回显必须与发出的 message 逐字一致**：否则回显去重失败、双份显示。
  （来源：根 `项目记忆.md:719-722`）
- **L19 别把静态文案当状态判据**：`engine_active 标记 存在 · 重开自动拉起` 在引擎已停止时也照写。
  （来源：`pipocket/issues/INDEX.md:210`）

## 规范依据（standards.txt）

本文件的模板与定位来自 `standards.txt` §1「LESSONS.md：真正的『踩坑记』」（原文 `:21-61`）：
小节名 `### 问题 / ### 结果 / ### 原因 / ### Lesson / ### 以后` **逐字取自该节示例**（原文 `:35-57`）。
文末职责表中本文件一行 = 「LESSONS.md ｜ 踩坑后得到的经验 ｜ 相关任务时」（原文 `:318`）。
最重要一条口径取自原文 `:328`：「LESSONS.md 是『我学到了什么』，AGENTS.md 是『以后绝对不能再犯什么』」。
本文件与 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)、[DECISIONS.md](DECISIONS.md) 的三者关系取自原文 `:150-164` 的关系树；
踩坑生命周期（可复现 → TROUBLESHOOTING → LESSONS → 会不会再发生？→ 是则升级 AGENTS.md）取自原文 `:219-248` 与 §4（原文 `:169-210`）。
```

### 8.2 → `TROUBLESHOOTING.md`

```markdown
# TROUBLESHOOTING.md —— 具体故障怎么排查

> **本文件 = Runbook 层**：记录「**以后再次遇到这个错误，照着排查**」。
> 分工：学到了什么 → [LESSONS.md](LESSONS.md)；AI 失败复盘 → [FAILURES.md](FAILURES.md)；
> 长期架构决策 → [DECISIONS.md](DECISIONS.md)；必须遵守的规则 → [AGENTS.md](AGENTS.md)。
> 规范来源：`standards.txt` §2，原文归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
>
> **每条固定五节**：`### Symptoms` / `### Diagnosis` / `### Root Cause` / `### Fix` / `### Verification`。
> **`Verification` 必须是可复现判据**（命令 + 必须看到的输出），不接受「应该好了」。
> 命令里的设备序列号 `02888C1205441540` = 平板 Xiaomi Pad 7S Pro，`3B1647011PA00000` = 手机 OPPO PMA110。

## 索引

| # | 症状一句话 | 典型耗时 |
|---|---|---|
| T1 | 构建失败：后台被掐 / 合一条命令静默死 / 镜像缺 keystore | 6~20 分钟 |
| T2 | 重打 APK 后交付物落后于代码 | 一个 phase 周期 |
| T3 | 真机点按不中：坐标来自目测截图 / 用了上一次 dump | 数分钟~数小时 |
| T4 | `flutter test` 在本机起不来 | 一次性 |
| T5 | 某供应商不能用 / 稳定 401 | 数小时 |
| T6 | 引擎起不来 / 「引擎资产已过期」提示条 | 数分钟 |
| T7 | compact 大会话长时间无响应 | 10~20 分钟 |
| T8 | 诊断包里没有本次失败的错误行 | 一次性 |
| T9 | 会话切换 / 切工作区点了没反应 | 数分钟 |
| T10 | `pi install` 某来源装不上 | 数分钟 |
| T11 | 引擎「没起来」的误判 | 数分钟 |
| T12 | 无 shell 时怎么读 commit 历史 | 一次性 |

---

## T1 构建失败：三种死法（后台被掐 / 命令合并 / 镜像缺 keystore）

### Symptoms

- 构建日志**停在第一行**或停在 `tree-shaking` 之后，**无任何报错**，`Duration` 恰好 **`2m1s`**；
- 或 kotlin-dsl accessors `.lock` 报「**拒绝访问**」（换全新 `GRADLE_USER_HOME` 也一样）；
- 或 `validateSigningRelease` 失败（缺 keystore），白跑约 6 分钟；
- 或 `flutter` 报 `CommandNotFoundException` 而 `*>` 重定向把错误吞成 `exit=1`。

### Diagnosis

1. 看日志**最后一行**：停在构建中途且无报错 ⇒ 疑似被看门狗/后台容器掐掉。
2. 确认是**前台**还是 `run_in_background`；确认 `robocopy` 与 `flutter build` 是不是写在**同一条命令**里。
3. 确认镜像根有 keystore：`F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore`。
4. 确认 `flutter` 用**绝对路径**调用（PowerShell 里 `flutter` 不在 PATH）。
5. 确认 `JAVA_HOME` 钉在 jdk-22（PATH 上的更高版本 JDK 会打断 Gradle `jlink`）。

### Root Cause

- **看门狗**：后台任务（`run_in_background`）会被 **~2 分钟看门狗静默掐掉**；日志停在 tree-shaking 之后、无错误输出、
  `Duration` 恰好 `2m1s`（已复现 3 次）。后台任务容器还会干扰 JVM 的 FileLock ⇒ kotlin-dsl accessors `.lock` 拒绝访问。
- **命令合并**：`robocopy` 与 `flutter build` 合成一条会以 `2m1s` 静默死掉（日志停在第一行、无报错、连 `EXIT` 行都没写；已复现 5+ 次）。
- **keystore**：`signingConfig` 走 `rootProject.file()` 解析，而 `robocopy` **只同步 `app/` 子树** ⇒
  镜像根 `F:\workspace\pipocket-rel-build\` 下**永远没有** `releases/pipocket-release.keystore`。

### Fix

1. **分两条命令、都前台跑**，`timeout` 给足（`600000`）：
   ```powershell
   # 命令 1：同步镜像（排除构建产物与本地凭据）
   robocopy F:\workspace\pi-mobile\pipocket\app F:\workspace\pipocket-rel-build\app /MIR `
     /XD build .dart_tool .gradle .gradle-* /XF key.properties local.properties
   ```
   ```powershell
   # 命令 2：前台构建
   $env:JAVA_HOME="C:\Program Files\Java\jdk-22"
   $env:GRADLE_USER_HOME="F:\workspace\.gradle-home-b"
   $env:GRADLE_OPTS="-Dorg.gradle.workers.max=1 -Dorg.gradle.vfs.watch=false"
   & "F:\flutter-sdk\bin\flutter.bat" build apk --release --target-platform=android-arm64
   ```
2. 构建前**先确认** `F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore` 存在（不存在先补，否则白跑 6 分钟）。
3. 失败**先直接重试一次**，第二次通常成功 —— 不要先怀疑代码。
4. 构建成功后**残留的 Gradle daemon 会锁死项目 `.gradle`**（且 java 进程杀不掉）⇒ 下次构建换镜像目录或换 `GRADLE_USER_HOME`。

### Verification

- 构建命令在前台跑完并打印 `Built build\app\outputs\flutter-apk\app-release.apk`；
- 日志**有** `EXIT` 行（不是停在第一行）；
- 产物存在且非空：`Get-Item F:\workspace\pipocket-rel-build\app\build\app\outputs\flutter-apk\app-release.apk`；
- 签名可验：`apksigner verify --print-certs <apk>` 输出的证书 SHA-256 与既有包一致（`450abf95…10b556`）；
- 耗时量级 ~120s（Gradle 缓存热），**不是** `2m1s` 的静默死。
（来源：根 `项目记忆.md:131-135`、`:140-146`、`:171-175`、`:594-597`；`.workbuddy/memory/MEMORY.md:77-96`；
`pipocket/docs/acceptance.md:99`；[AGENTS.md](AGENTS.md) §5.2；[LESSONS.md](LESSONS.md) L14）

---

## T2 重打 APK 后交付物落后于代码

### Symptoms

`releases/` 下的 APK 比代码旧 —— 用户拿到的包缺若干 phase 的改动。

### Diagnosis

比对三者时间与内容：`releases/` 内 APK 的 mtime、`app/lib` 下最新源文件 mtime、HEAD commit 时间；
再**反查产物特征**（特定字符串 / `assetVersion` / 残留文件是否在包内）。

### Root Cause

构建完成后**没有把新产物覆盖回 `releases/`**。历史事故：`releases/pipocket-v1.0.0-arm64-release.apk`
仍是 phase-12（14:38）那份，未随 phase-13/15/16 更新 ⇒ **落后 3 个 phase**。

### Fix

1. 重打后**必须**把产物覆盖到 `releases/`（命名与既有风格一致）。
2. `releases/` 下任何**新命名**先查 `.gitignore` 再 `git add -A` ——
   `releases/*.apk` **不匹配** `*.apk.phase12.bak`，曾把 54.8MB 备份二进制提交进 git。
3. 只需对账、不需重打时：反查产物特征即可（不必花 6 分钟构建）。

### Verification

- `releases/` 内 APK 的 mtime **晚于** `app/lib` 下最新源文件 mtime；
- 反查特征命中：例如包内含本 phase 新增字符串、`assetVersion` 为期望值、已删除的残留文件不在包内；
- `git status --porcelain` 中**没有**误入库的大二进制；
- `git ls-files releases/` 不含 `*.bak` / `*.apk.*` 之类的备份命名。
（来源：根 `项目记忆.md:325-326`、`:344-357`、`:366-369`、`:1051-1053`、`:1077-1078`；
`.workbuddy/memory/MEMORY.md:95-96`；`pipocket/docs/acceptance.md:84-99`；commit `478b79d`、`19d19f2`（phase-17）；
[AGENTS.md](AGENTS.md) §5.2；[FAILURES.md](FAILURES.md) F-005）

---

## T3 真机点按不中（坐标问题）

### Symptoms

`input tap x y` 执行成功但页面无变化；或点到了别的控件。

### Diagnosis

1. 这个坐标是**目测截图**得来的，还是 `uiautomator dump` 的 `bounds`？
2. 用的是**本次** dump，还是缓存的上一次 dump？
3. `uiautomator dump` 里目标节点真的在吗？（部分 Flutter Text 不给 `content-desc`）

### Root Cause

- **截图是缩放后的 720 宽**，与设备真实坐标空间不是同一套 ⇒ 目测必然有缩放误差
  （实测：目测 `1889,232` 点空，真实是 `1889,612`）。
- **坐标空间随时变**：设备旋转/进自由窗口后，同一按钮 x 从 1951 变成 2953（超过旧屏宽 2136）。
- **dump 是屏幕的子集**：小字号/行内 Flutter Text 没有 `content-desc` ⇒ 用 dump 断言「文字渲染出来了」会得到假阴性。

### Fix

1. 坐标**一律**从 `uiautomator dump` 的 `bounds` 取，**每次点击前重新 dump**；`uiautomator` 报的就是屏幕坐标，不需换算。
2. 按 `content-desc` 定位而不是缓存坐标（`_scratch/devtap.py` 自动做 HTML 反转义与 Tab 类元素「首段匹配」）。
3. **每次操作前先核 `mCurrentFocusedWindow`** —— App 不在前台时 tap 会打到桌面/启动器，产生**假读数**；
   必要时 `input keyevent 224` + `wm dismiss-keyguard` + `am start` 拉回前台。
4. 判「渲染成不成立」改用**截图**；dump 只用来判「坐标在哪」。

### Verification

- 同一坐标在**本次** dump 里能对应到目标节点的 `bounds`（逐字符核对）；
- tap 后重新 dump，目标状态**确实改变**（例如页面切换、toast 出现）；
- 操作前后 `mCurrentFocusedWindow` 都是 `com.pipocket.pipoc`（或 `pipog`）；
- 需要程序化字符串比对时，比对值来自**本次** dump 且该节点确实存在。
（来源：根 `项目记忆.md:423-425`、`:221`；`.workbuddy/memory/MEMORY.md:105-112`；
`pipocket/docs/acceptance.md:191-194`；[LESSONS.md](LESSONS.md) L9/L10/L11）

---

## T4 `flutter test` 在本机起不来

### Symptoms

`flutter test` 报 `Unable to connect to flutter_tester process`（WebSocket upgrade 失败）；单测方案不可用。

### Diagnosis

直接跑一次 `flutter test` 看报错原文；若确认是 tester WebSocket 失败 ⇒ 环境问题，不是测试写法问题。

### Root Cause

flutter_tester 的 WebSocket 通道在本机环境建立不起来（环境限制，与测试内容无关）。

### Fix

1. 不要与工具链对抗：把**需要断言的逻辑抽成不 import flutter 的纯 dart 文件**（放 `app/test/logic/`）。
2. 由 `pipocket/tools/run-logic-tests.ps1` 统一跑。
3. 一次性探针脚本放 `_scratch/`，用 `dart run` 跑。
4. 注意 `run-logic-tests.ps1` 本身有前科：曾因 **UTF-8 无 BOM** 被 PowerShell 5.1 按 GBK 解析成 ParserError（phase-45 已修）；
   如果它报 ParserError，先查编码。

### Verification

- `pwsh pipocket\tools\run-logic-tests.ps1` 输出 **`逻辑测试：24/24 全部通过`** 且 `exit=0`（当前基线 24，见 `acceptance.md:99`）；
- 每个 `app/test/logic/*_test.dart` 单独 `dart run` 也全绿；
- 断言脚本用相对 import（`../../lib/...`）绕开 package 配置 —— **前提是被 import 的 lib 不 import flutter**。
（来源：根 `项目记忆.md:426-427`、`:520-521`、`:658-663`、`:679-680`；commit `9fb0687`（phase-32）、`bcee9c8`（phase-45）；
`pipocket/docs/acceptance.md:99`；[AGENTS.md](AGENTS.md) §5.3；[LESSONS.md](LESSONS.md) L8）

---

## T5 某供应商不能用 / 稳定 401

### Symptoms

某个供应商的 key 填了、保存了，发消息却失败（401 / 无反应）。

### Diagnosis

1. **不要先怀疑 key**。先本地复现拿原始报文（见 Fix 第 1 步）。
2. 核对**产品线**：同一个厂商的不同产品线 key **不通用**。例：Kimi 三条产品线中，
   `kimi-coding` 是**会员订阅专用**（只认 OAuth Bearer），**开放平台 key 必须选 `moonshotai-cn`**（`api.moonshot.cn/v1`）
   或 `moonshotai`（`api.moonshot.ai/v1`）。
3. 核对**端点可达性**：`curl` 假 key 打端点，应返回**规范的错误 JSON**（返回规范错误 = 端点正常）。
4. 核对 pi 内置定义是否完整、`credential.key` 格式是否为 `{"type":"api_key","key":"..."}`。

### Root Cause

历史真因（ISSUE-024）：**App 缺项** —— `lib/providers.dart` 里没有 `moonshotai` / `moonshotai-cn`，
用户唯一能选的 Kimi 选项（`kimi-coding`）就是错的。**不是 key 问题、不是凭证格式问题。**
（第一轮曾误归因为「key 含 `=` 被截断」，见 [FAILURES.md](FAILURES.md) F-004。）

### Fix

1. **本地复现**：解 APK 内 `app/assets/engine/pi.tgz`（`tar -xzf`）拿到真 pi，用 managed node 起 RPC：
   `node <dir>/pi-apk/dist/bundle/cli.js --mode rpc`，环境变量 `PI_CODING_AGENT_DIR=<临时 home>` +
   `auth.json`（`{provider:{type:'api_key',key}}`）；发 `get_state` / `get_available_models` / `set_model` / `prompt`，
   **直接读 pi 的原始事件 JSON**。
2. 按原始错误决定修哪一层：缺供应商定义 ⇒ 改 `lib/providers.dart`（新增供应商**只改这一个文件**）；
   凭证录入 UI 在 `provider_card.dart`。
3. 修完真机只验 **UI 渲染**（发消息类验证走本地 RPC 脚本）。

### Verification

- 本地 RPC 探针拿到**成功回合**的原始事件（含 assistant 文本，无 `errorMessage`）；
- 真机上该供应商可保存、列表可见、发消息有回复；
- 若是「缺 key」类错误，`friendlyError` / `piErrorInfo` 归因到「前往供应商设置 →」而不是兜底文案。
（来源：`.workbuddy/memory/MEMORY.md:130-134`；根 `项目记忆.md:542-591`、`:472-476`；
commit `4b10c0d`（phase-21）；`pipocket/issues/ISSUE-024.md`；[AGENTS.md](AGENTS.md) §5.1；
[LESSONS.md](LESSONS.md) L4；[FAILURES.md](FAILURES.md) F-004）

---

## T6 引擎起不来 / 「引擎资产已过期」提示条

### Symptoms

- 冷启动时引擎**起不来**；
- 或引擎页出现「引擎资产已过期：…停止引擎后点『重装引擎资产』，下次启动生效。」；
- 或（历史）引擎运行中改了 marker、回前台却**不出提示条**。

### Diagnosis

1. 比对**设备 marker 的 `assetVersion`** 与**内嵌期望值**（`engine_manifest.json`）。
2. 确认是「冷启动过期」还是「运行中过期」—— 两者行为不同。
3. 若提示条文案把内嵌期望值误写成「设备 assetVersion」，是 phase-86 前的旧文案 bug。

### Root Cause

- marker 与内嵌 `assetVersion` 不一致 ⇒ 冷启动时引擎**起不来**；运行中改 marker 则提示条**不可达**。
- 旧实现里 `svc.assetsNeedsUpdate` **只在 App 初始化算一次**（`engine_service.dart:98-104`），回前台对账**不重算**；
  且冷启动过期时引擎起不来（`engine_setup.dart:112-121` + `engine_service.dart:234/597`）
  ⇒ 「引擎运行中」与「提示条」**无法共存**（这就是 ISSUE-058 修 2 曾**构造不出/未复现 FAIL** 的根因）。

### Fix

1. 引擎页点「重装引擎资产」→ 等解压完成（真机曾见 `已解压 9808 个文件…`）→ 重启引擎。
2. **更新 `pi.tgz` / `.so` 时必须 bump `assetVersion`**，否则老用户升级后仍跑旧 pi
   （历史实证值：3 → 4 → 5 → 6）。
3. 运行中过期提示条已修（phase-86）：新增 `refreshAssetsStaleness()` **只刷** `assetsNeedsUpdate` + marker 实际版本，
   `reconcile()` 首行调用；**刻意不改** `assetsReady` / 不写 status / 不碰 `_proc`
   （否则引擎页 `actions()` 会把「停止引擎」整行换成「重装引擎资产」，提示条那句「停止引擎后重装」就无从执行）。

### Verification

- 重装后过期提示条**消失**，且引擎可启动（真机 PASS 口径）；
- `assetVersion` 一致性：诊断包内 `settings.json` / marker 值与 `engine_manifest.json` 相等；
- 运行中过期：release 上**无法构造**（无 `run-as`）⇒ 判据为**代码级 + 源码契约测试**
  `app/test/logic/asset_staleness_test.dart`（**21 断言**）；变异验证：删掉 `reconcile()` 里的调用应 **FAIL**；
- 文案并列实际值与期望值（逐字：`引擎资产已过期：设备已装 assetVersion 5、内嵌 assetVersion 6，…`）。
（来源：`pipocket/issues/ISSUE-073.md:54-93`、`:109-130`；`pipocket/issues/INDEX.md:206`；
`pipocket/docs/acceptance.md:101`、`:228`；`pipocket/docs/progress.md`（phase-86）；commit `6718864`；
[FAILURES.md](FAILURES.md) F-009）

---

## T7 compact 大会话长时间无响应

### Symptoms

对较大会话发起「立即压缩上下文」后，**>10 分钟无回执**；有时零计费、上下文不变；App 超时先于 pi 实际结果到达。
（手机侧 phase-83 有效对照：`12m46s 无回执` / 跨供应商 `6m50s 无回执`，两供应商都**先扣费**。）

### Diagnosis

1. 先看 `httpIdleTimeoutMs`（默认 **300s**）与 `retry.maxRetries`（默认 **3**）—— 算最坏耗时。
2. 本地 mock 复现：正常 SSE 下 compact 是否秒级完成？（曾实测 **697ms**，证明 pi 流程本身无挂点。）
3. 确认会话是否**足够大**：小会话会被 App/pi **主动短路**（回执 `会话太小，无需压缩（未调用模型）`）⇒ 对照**不成立**。
4. 区分三种形态：**stall**（无回执）／**abort**（3–5 秒内被客户端中止）／**成功**。

### Root Cause

- 已定位的机制：stall 出在**摘要请求本身**（provider 接受连接后既不吐数据也不结束）；
  pi 每次尝试要等 `httpIdleTimeoutMs`（默认 300s）才判超时，`retry.maxRetries=3`（baseDelay 2s 指数退避）
  ⇒ 最坏 **4 次尝试 × 5 分钟 + 退避 ≈ 20 分钟**才返回 `success=false "Summarization failed: terminated"`；期间 pi 0% CPU、不计费。
- **单因定性已被否证**：手机侧跨供应商有效对照显示**两个供应商都 stall 且都先扣费**
  ⇒ 须把「App/引擎侧 compact 链路」重新纳入排查范围。
- **本 issue 的 stall 定性维持「不可判定」**：>20k tokens 大会话上的 stall 复现**未做**；
  跨供应商对照在平板侧因 App 主动短路而**不可判定**。
  ⚠️ **不得写成「stall 已解决」**。

### Fix

1. 缓解（已落地）：设置页「网络」组可调 `httpIdleTimeoutMs`（5 分钟默认 / 30 秒 / 1 分钟 / 2 分钟 / 禁用），
   写入 `settings.json` 顶层键，**重启引擎生效** —— 可把 20 分钟级空等缩到 30s 级失败。
2. 诊断面（已落地、**默认关**）：`diagCompactFrames` 落 compact 请求/响应帧 + pi 侧 `compaction*` 生命周期帧。
   打开方式只有两条：改源码重打包，或 `run-as` 改 `engine_args.json`（**设置页没有任何 UI 写入入口**）。
3. **注意轮转**：`engine_log` 轮转出的 `.log.1` **不在 `tail()` / 诊断导出范围内** ⇒ 调查须**事发后尽快导出**。
4. 大会话避免 compact，或换供应商（compact 不作为卖点）。

### Verification

- **stall 是否复现**：以「有出帧、无入帧」为判据 —— 诊断面落盘后应能看到
  `[diag →] type=compact` 而**没有**对应的 `[diag ←] type=response`；
  ⚠️ 该场景的真机形态**尚未构造过**（现只有一次 1% 小会话 `Nothing to compact` 的样本）。
- **诊断面可用性**（已真机 PASS 的判据）：一次真实 compact 落盘 4 行，且
  「请求已发出」与「收到响应帧」**可区分**并带端到端时间差（`elapsedMs=10`）：
  `[diag →] type=compact` / `[diag ←] type=compaction_start` / `[diag ←] type=compaction_end` / `[diag ←] type=response elapsedMs=10`。
- **超时设置生效**：导出诊断包后 `piHome/settings.json` 内 `"httpIdleTimeoutMs": 30000`（曾真机实测命中）。
- **反例判据**：回执 `会话太小，无需压缩（未调用模型）` ⇒ 本轮**不构成有效对照**，不得据此判 stall 有无。
（来源：`pipocket/issues/ISSUE-061.md:7-47`、`:95-100`、`:148-198`；`pipocket/issues/ISSUE-071.md:91-135`；
`pipocket/issues/INDEX.md:194`；`pipocket/docs/acceptance.md:211-212`；commit `f72bfb1`（phase-67）、`867efa0`（phase-68）、`6718864`（phase-86）；
[FAILURES.md](FAILURES.md) F-007）

---

## T8 诊断包里没有本次失败的错误行

### Symptoms

真机失败后导出诊断包，**引擎日志段最后一行只是引擎启动**，没有任何本次失败行；
8 类错误串在包内 **0 命中**。

### Diagnosis

1. 在包内 grep 错误关键字（`自检|请求失败|Network is unreachable|unreachable`）—— 命中 0 即复现本症状。
2. 同时确认**脱敏是否正常**（这是另一件事，两者必须分开判）。
3. 注意：`RPC 层 success:false` 不落盘；只有**非 JSON 的 stdout/stderr** 会落。

### Root Cause

日志层只保证「引擎 start/exit + 非 JSON 行 + stderr」落盘；**prompt 级错误行实测未达成**
（`RPC` 的 `success:false` 响应帧不进日志）。

### Fix

**口径已拍板（2026-09-29 phase-86，用户）：收窄验收口径、不改代码。**
ISSUE-034 的 PASS **只指**「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」；
「prompt 级错误行落盘」**另立新项并如实标注「实测未达成」**（**不写成 PASS**）。
「扩展日志」分支**未拍板、未做**。
> 如需 prompt 级错误可观测，走诊断帧机制（见 T7 Fix 第 2 条，默认关），不要指望常规日志。

### Verification

- **脱敏（独立判据，PASS）**：包内 `sk-[A-Za-z0-9_\-]{6,}` **0 命中**、`Bearer\s+(?!\*\*\*)\S+` **0 命中**；
  长 token 逐个分类**全为 UUID**（手机侧实测 65/65）；`auth` 段只列供应商 id。
- **错误行（判据为「未达成」）**：包内日志段 grep 错误关键字 = **0 命中**，末条仍为 `引擎启动`。
- 两者必须**分别记录**，不得用一个 PASS 覆盖另一个。
（来源：`pipocket/issues/ISSUE-073.md:11-50`、`:109-119`；`pipocket/issues/INDEX.md:137`、`:206`；
`pipocket/docs/acceptance.md:75`、`:171-177`、`:226`；`_scratch/tb81/evidence2/T6_diagnostics_after_fail.txt` L8/L127；
[FAILURES.md](FAILURES.md) F-008）

---

## T9 会话切换 / 切工作区点了没反应

### Symptoms

引擎运行中、具备切换条件时，单击会话行**完全无反应**：页面停在列表、内容零变化、**连一条 snackbar 都没有**。

### Diagnosis

1. 先确认**是否真的没反应**：会话列表的「当前会话」标记是**纯颜色高亮 + 左侧 accent 边** ——
   **uiautomator 的 dump 看不到颜色变化** ⇒ 「dump 字节数不变」**不能**证明没切换（这是原归因被更正的原因）。
2. 看是否有 toast：失败路径**有**提示（`切换失败：…`、`引擎未运行`）；**没提示本身就是异常信号**。
3. 查成功位校验：`switchSession` / `newSession` 是否检查 `r['success']`。
4. 切工作区：目标目录不存在会报 `MissingSessionCwdError`（不崩）；SAF URI 不能当 cwd（引擎做裸 FS I/O）。

### Root Cause

- 静默返回点 1：`_continue()` 第一条语句 `if (file == _sess.currentSessionFile) return;` —— **同会话点击直接 return、无提示**。
- 静默返回点 2：`switchSession()` 调 `rpc({...})` 后**不检查 `r['success']`**，而 `EngineService.rpc()` 对**任何**
  `type == 'response'` 帧都直接 `complete(obj)`、**不因 `success:false` 抛异常**
  ⇒ pi 回 `success:false` 时函数正常返回、页面看起来没变 = 与观测到的静默 no-op 完全一致。
- **真实缺口（更正后的定性）**：成功后**既无文字反馈、也不跳转聊天页** ⇒ 用户体感仍是「点了没反应」。

### Fix

已修（phase-86）：
1. `session_manager.dart` 新增 `_rpcSucceeded` / `_ensureRpcOk`（口径：`r['success'] != true` 即失败）；
   `switchSession` 在**同步会话文件之前**校验成功位、失败即抛 `RpcException`；`newSession` 同口径。
2. `sessions_page.dart` `_continue()`：同会话守卫改为 `_toast('已是当前会话')` 再返回；成功路径补 `_toast('已切换到：<title>')`
   （**刻意不跳页** —— 是否跳页属产品决策）。
3. **同族缺口仍在**（如实）：`forkFrom` / `cloneSession` / `exportHtml` / `renameSession` 内 `set_session_name` /
   `renameCurrent` **仍不校验 `success`**。
4. 行为改变（失败可见化，非功能扩张）：`renameSession` 失败会 toast「重命名失败」（原先**静默改错会话却提示成功**）；
   `enterWorkspace()` 机制 1 能感知 `success:false` ⇒ 落回机制 2 重启引擎（与既有设计意图一致，属修正非回归）。

### Verification

- 同会话点击 → toast **`已是当前会话`**（修复前完全静默）；
- 草稿会话下点历史会话行 → **真的切换成功**（切到聊天页显示该会话 `13 条 · $0.04`），
  且出现 toast `已切换到：<会话标题>`（真机 PASS，平板 Xiaomi Pad 7S Pro）；
- `renameSession` 失败路径出现 toast「重命名失败」；
- **不要**再用「dump 字节数不变」当判据（它测不到高亮移动）。
（来源：`pipocket/issues/ISSUE-075.md:1-33`、`:88-131`；`pipocket/issues/INDEX.md:208`；
`pipocket/docs/acceptance.md:229`、`:101`；commit `6718864`（phase-86）；
[LESSONS.md](LESSONS.md) L7；[FAILURES.md](FAILURES.md) F-010）

---

## T10 `pi install` 某来源装不上

### Symptoms

`pi install <source>` 报 `spawn git EACCES` / `spawn npm ENOENT` / `Path does not exist`。

### Diagnosis

1. 确认来源**带了前缀**：`npm:` / `git:` / `https://` / `ssh://` / `./` —— **裸名字报 `Path does not exist`**。
2. ⚠️ **`pi` 参数错误时退出码仍是 0** ⇒ 判成败要**看输出文本**，不是 `exitCode`。
3. 按来源对号入座（见 Root Cause 表）。
4. 装包后若设置页计数不刷新，先切一次 Tab 触发 `_reload`（历史根因是「CLI 操作后不重读 settings」，phase-80 已修）。

### Root Cause

| 来源 | 状态 | 原因 |
|---|---|---|
| `git:` / `https:` / `ssh:` | ❌ 不可用 | `spawn git EACCES`（真机三测）；补 git 判 **NO-GO**（SELinux 拒 exec 私有目录文件 + 真二进制进不了 jniLibs 确切名） |
| `npm:` | ✅ 可用（2026-09-29 phase-86 起） | 原 `spawn npm ENOENT`：`pi.tgz` 资产不含 npm、引擎沙盒 PATH 不含任何 App 目录。现由**内置 npm 11.19.0** + `npmCommand` 注入解决 |
| `./local/path`（含裸相对名） | ✅ 可用 | **不需要 npm、不需要 git** |
| 设置页 `skills/extensions/prompts/themes` 本地路径 | ✅ 可用 | archify 经 skills 路径加载成功 |

### Fix

1. `git:` 系列：**不要**再尝试补 git 二进制（NO-GO 已定论）。
2. `npm:`：需**先装好引擎资产**；`npmCommand` 注入只在 `npm/bin/npm-cli.js` 存在时发生。
   ⚠️ **边界（如实）**：`extractNpm` 的降级修正发生在 **v1.1.10 构建之后** ⇒ 交付的 v1.1.10 APK 内仍是旧写法
   （该路径在包内 `npm.tgz` 存在时不可达），**随下一版交付**。
   `bash` 里的**裸 `npm`/`npx`** 是否可用 **未验证**（注入的是 pi 的 `npmCommand`，不是 PATH 垫片）。
3. 本地路径：把包放进引擎 cwd 后用**裸相对名**输入即成功；**别以 `/` 开头**（输入法英文联想会把 `/` 补成学过的路径）。
4. 移除包要用 `pi list` 里的**同一条 target 串** —— `pi remove <裸包名>` 报 `No matching package`（pi 路径键语义，非 App 缺陷）。

### Verification

- `pi install npm:is-number` → 设置页 `packages` 计数 **0 → 1 项**；`pi list` 原文含 `npm:is-number` 与落盘路径（退出码 0）；
- `pi remove npm:is-number` → `removed 1 package, and audited 4 packages in 495ms / found 0 vulnerabilities`（**audit 真跑 = npm 完整可用**）→ 回 **0 项**；
- 诊断包 `settings.json` 含 `"npmCommand": ["…/libnode.so", "…/npm/bin/npm-cli.js"]`
  （该注入**只在入口文件存在时**发生 ⇒ 同时证明 npm 资产已真机解压落盘）；
- 反例：`pi remove is-number`（裸包名）→ `[stderr] No matching package found for is-number`（退出码 1）；
- 本地路径来源：`Installed <name>` + `pi list` 有记录 + `pi remove` 可撤（**不需要 npm、不需要 git**）。
（来源：`pipocket/issues/INDEX.md:211`（ISSUE-078 摘要）、`:213-216`；`pipocket/docs/acceptance.md:105-119`、`:213`；
`.workbuddy/memory/MEMORY.md:71-74`；根 `项目记忆.md:1054-1060`；commit `6718864`（phase-86）、`9539fde`；
[FAILURES.md](FAILURES.md) F-022）

---

## T11 引擎「没起来」的误判

### Symptoms

`ps | grep node` 抓不到进程 ⇒ 判「引擎没起来」。

### Diagnosis

1. **子进程名是 `pi` 不是 `node`** —— `grep node` 抓不到 ≠ 引擎没起来。
2. 用正确判据：`ps -A -o PID,PPID,USER,NAME | grep -E ' u0_a349 '`，**PPID 应等于 App 主进程 PID**。
3. 前台 Service 用 `dumpsys activity services com.pipocket.pipocket` 看 `isForeground`。
4. ⚠️ 别把**静态文案**当判据：`engine_active 标记 存在 · 重开自动拉起` 在引擎已停止时也照写。

### Root Cause

用**错误的观测对象**（进程名）代理「引擎是否运行」，而真实标识是 UID + PPID 关系。

### Fix

改用 `ps -A -o PID,PPID,USER,NAME` 按 UID 过滤，并核对 PPID 指向 App 主进程。

### Verification

- `ps -A -o PID,PPID,USER,NAME | grep -E ' u0_a349 '` 能列出 `pi` 进程；
- 该行 PPID == App 主进程 PID（曾实测 pid 6262 `pi`、PPID=19602）；
- `dumpsys activity services com.pipocket.pipocket` 显示 `isForeground=true`；
- 引擎退出后该行消失（判「停止」同样用这条判据）。
（来源：`.workbuddy/memory/MEMORY.md:115-117`；根 `项目记忆.md:360-362`；commit `478b79d`（phase-17）；
`pipocket/issues/INDEX.md:210`）

---

## T12 无 shell 时怎么读 commit 历史

### Symptoms

执行环境没有可用 shell（或 coreutils 缺失），但需要 commit 历史 / 某 phase 的哈希。

### Diagnosis

`pipocket/.git/logs/HEAD` 是**纯文本文件**，可以直接 read —— 每行 = 一次 ref 更新。

### Root Cause

不是故障，是**取证手段**：reflog 文件不经过任何命令即可读取，是受限环境下的只读证据来源。

### Fix

用 read 工具直接读 `pipocket/.git/logs/HEAD`；行格式为
`<旧哈希> <新哈希> <作者> <时间戳> <时区>\tcommit: <phase 标题>`。
> ⚠️ **`.git/logs/HEAD` 不是工作区文件**：引用它时必须写明完整相对路径，且它**不在 `git status` 输出范围内**
> （所以「git status 干净」不能反推它不存在）。

### Verification

- read `pipocket/.git/logs/HEAD` 返回非空（当前 **115 行**，phase-01 → phase-86）；
- 能从中直接读出目标 phase 的哈希与标题（例：`6718864` = phase-86；`4cbd072` = phase-56）；
- 交叉核对：引用的 commit 哈希能在该文件中**同时**作为「新哈希」出现。
（来源：`pipocket/.git/logs/HEAD`（115 行，本轮逐个核对 30 个 commit 哈希全部命中）；[AGENTS.md](AGENTS.md) §5.3）

---

## 规范依据（standards.txt）

本文件的模板与定位来自 `standards.txt` §2「TROUBLESHOOTING.md：具体故障怎么解决」（原文 `:66-112`）：
小节名 `### Symptoms / ### Diagnosis / ### Root Cause / ### Fix / ### Verification` **逐字取自该节示例**（原文 `:74-108`）。
该节给出的定位是「**以后再次遇到这个错误，照着 Runbook 排查**」（原文 `:110-112`）。
`### Fix` 与 `### Root Cause` 在原文示例里丢了 `###` 标记，本项目**补全为标题**（内容口径不变）。
文末职责表中本文件一行 = 「TROUBLESHOOTING.md ｜ 具体问题怎么排查 ｜ 出故障时」（原文 `:319`）。
踩坑生命周期中本文件的位置 = 「可复现问题 → TROUBLESHOOTING（怎么解决）」（原文 `:219-248`）；
三者关系树中本文件对应「怎么解决？」分支（原文 `:150-158`）。
```

### 8.3 → `FAILURES.md`

```markdown
# FAILURES.md —— AI 以前失败过什么

> ⚠️ **本节为已废弃的超长初稿（799 行，超 SPEC §2.6 的 ≤500 行硬约束）——请勿落盘。**
> **落盘请用上面的 8.3.1 压缩版**（22 条全保留、八节模板一条不减、行数合规）。
> 本节保留在档仅作素材与更详细证据链的留档。

## F-001 修「kimi 无法对话」

### Task
用户报「kimi 无法对话、deepseek 可以」，定位并修复。

### Agent
未标注（明细见根 `项目记忆.md:438-462`；commit `e2655fe`）。

### Attempt
1（本地复现 → 一次定位）。

### Failure
**错误被静默丢弃**：任何供应商的 401/402/429/5xx/网络错误都被吞掉，UI 无任何显示。
（本项目自评「最严重的 bug」。）

### Cause
`message_end` 事件在失败时 `content` 是**空数组**、错误在 `errorMessage`、`stopReason: 'error'`；
而收尾代码是 `if (msg.blocks.isNotEmpty) _msgs.add(msg)` ⇒ blocks 为空 ⇒ 整条错误被丢弃。

### Fix
`message_end` 分支检测 `errorMessage != null || stopReason == 'error'`，构造 `error` 块，
不再走会丢空 content 的 `_absorbMessage`；`_friendlyError()` 把裸 HTTP 错误映射成可执行下一步
（401 重录 Key 并重启引擎 / 402 充值 / 429 稍后重试 / 5xx 换供应商 / 超时查网络与 Base URL），
**原始错误附末尾、绝不吞掉**；新增 `_ErrorCard` 渲染。

### Lesson
判成功/失败必须读**显式成功位或错误字段**；原始错误必须可见。

### Preventive Rule
任何 RPC 分支必须先回答「失败长什么样」，并让失败路径有 UI 可见出口
（→ [AGENTS.md](AGENTS.md) §5.1；[LESSONS.md](LESSONS.md) L1）。
（来源：根 `项目记忆.md:438-462`；commit `e2655fe`（phase-19）；`.workbuddy/memory/MEMORY.md:121-122`）

---

## F-002 剪贴板导入 key 的截断 bug

### Task
修「粘贴 API key 导入」的解析。

### Agent
未标注（明细见根 `项目记忆.md:485-538`；commit `94baa2b`）。

### Attempt
1。

### Failure
**修一个 bug 引入另一个**：无条件 `split('=').last` 把含 `=` 的合法 key 改坏（`sk-abc=def` → `def`）。

### Cause
「剥前缀」的直觉假设了「`=` 只出现一次且一定在开头」；base64 风格 key 不满足该假设。
无条件取 `.last` 让非法输入的容错变成了合法输入的破坏。

### Fix
只剥**明确认识**的前缀（`export ` / 已知键名 + `=`），其余原样返回。

### Lesson
解析要保守优先：不确定就原样返回，让下游报错，而不是替用户猜。

### Preventive Rule
解析器改动必须先补**反例断言**（合法值不该被改、非法值不该静默通过），再改实现
（→ [LESSONS.md](LESSONS.md) L2/L3）。
（来源：根 `项目记忆.md:485-538`；commit `94baa2b`（phase-20）；`_scratch/verify-parse.dart` 18 用例）

---

## F-003 ISSUE-021 bash 工具链验收误判 PASS

### Task
验收内置 bash 工具链的端到端闭环。

### Agent
未标注（明细见根 `项目记忆.md:856-865`；commit `984c265`）。

### Attempt
1（误判）。

### Failure
**误判 PASS**：看到模型回复里有 `Output: hello-pocket-99` 就判闭环成立；
实际 bash 一直是坏的，且工具卡实时输出从不上屏。

### Cause
把**模型自己说的话**当成了证据。模型转述不等于工具真的跑过。
两个缺陷（bash 坏 + 输出不上屏）互相掩盖，跨多个 phase 未被发现。

### Fix
修 `libiconv.so` 错命名（改真身名 / 删死重 / `assetVersion` 3）+ 按 `toolCallId` 回填工具卡输出 +
新增 `check-engine-libs` 守护；OPPO 真机 E2E PASS。

### Lesson
验收要看证据链的源头（工具卡原始输出 / 引擎原始事件 JSON）；模型转述不构成证据。

### Preventive Rule
任何「工具真的执行了」的结论必须指向一份**非模型生成**的产物
（→ [LESSONS.md](LESSONS.md) L5/L6；[AGENTS.md](AGENTS.md) §5.3「没有证据不得写 PASS」）。
（来源：根 `项目记忆.md:834-889`；commit `984c265`（phase-44）；`pipocket/issues/ISSUE-021.md`）

---

## F-004 kimi 401 的首轮归因错误

### Task
定位「kimi 稳定 401」。

### Agent
未标注（明细见根 `项目记忆.md:542-591`；commit `4b10c0d`）。

### Attempt
2（首轮归因错误 → 推翻重来）。

### Failure
**归因错误**：首轮怀疑「key 含 `=` 被截断」，实际真因是 `lib/providers.dart` 缺
`moonshotai` / `moonshotai-cn` ⇒ **用户唯一能选的 Kimi 选项（`kimi-coding`）就是错的**。

### Cause
先入为主地接受了「上一个 bug 的余波」这个解释，没有先做「用户有哪些选项可选」这一步核对。

### Fix
补 `moonshotai` / `moonshotai-cn` 两个供应商（开放平台 key 走 `api.moonshot.cn/v1` / `api.moonshot.ai/v1`）；
`kimi-coding` 是会员订阅专用、只认 OAuth Bearer。

### Lesson
「上一个 bug 的余波」是最诱人的错误假设；先核对**用户实际可选集合**，再谈输入解析。

### Preventive Rule
供应商/凭证类问题先走本地 RPC 复现拿原始报文（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T5）；
新增供应商只改 `lib/providers.dart`（→ [AGENTS.md](AGENTS.md) §5.1）。
（来源：根 `项目记忆.md:542-591`；commit `4b10c0d`（phase-21）；`pipocket/issues/ISSUE-024.md`；
[LESSONS.md](LESSONS.md) L4）

---

## F-005 release APK 落后代码 3 个 phase

### Task
phase-13/15/16 之后同步交付物。

### Agent
未标注（明细见根 `项目记忆.md:325-326`、`:344-357`；commit `478b79d`）。

### Attempt
1（事后发现）。

### Failure
`releases/pipocket-v1.0.0-arm64-release.apk` 仍是 phase-12（14:38）那份，
**未随 phase-13/15/16 更新** ⇒ 交付物落后代码 **3 个 phase**。

### Cause
构建完成后没有把新产物**覆盖回 `releases/`** —— 交付动作与构建动作是分离的，且没有对账步骤。

### Fix
phase-17 重打并覆盖 `releases/`（镜像目录前台构建、`assembleRelease` 141.5s、54.9MB、
签名 SHA-256 与旧包完全一致 `450abf95…10b556`、zipalign 通过）；真机覆盖安装验证。

### Lesson
「构建成功」不等于「交付物已更新」；交付必须有一个显式的覆盖 + 对账步骤。

### Preventive Rule
重打 APK 后**必须**覆盖 `releases/`，并做一次产物 ↔ 代码对账；
`releases/` 下新命名先查 `.gitignore` 再 `git add -A`
（→ [AGENTS.md](AGENTS.md) §5.2；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T2）。
（来源：根 `项目记忆.md:325-326`、`:344-357`、`:366-369`；commit `478b79d`、`19d19f2`（phase-17）；
`pipocket/docs/acceptance.md:84-87`）

---

## F-006 ISSUE-048 沙盒补 git —— NO-GO 全量回滚

### Task
按用户拍板方案 A：在引擎资产里补 git 二进制，让 `pi install git:` 可用。

### Agent
未标注（明细见根 `项目记忆.md:999-1013`；commit `a88851e`）。

### Attempt
1（三条路全堵死 → 判 NO-GO）。

### Failure
**NO-GO，全量回滚**：真二进制进不了 `jniLibs` 的**确切名**；
App 私有目录里的 wrapper 脚本被 **SELinux 拒 exec**。

### Cause
SELinux 的 `execve` 检查发生在 **shebang 解析之前**，检查的是**被 exec 的那个文件** ⇒
即使 wrapper 内容是 `exec /path/to/libnode.so …`，wrapper 本身先被拒。

### Fix
全量回滚；改用 pi 原生 skills 机制让 archify 装成（showcase 9/9）；UI 文案如实化止损。

### Lesson
平台安全策略的**判定顺序**比「逻辑上应该可行」更重要；先查「哪一步先被拦」。

### Preventive Rule
涉及 App 私有目录可执行文件的方案，先做**最小真机探针**验证可 exec 再产品化；
bash 里可用 node 走 shell **函数**转发，不用 PATH 垫片脚本
（→ [LESSONS.md](LESSONS.md) L13；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T10）。
（来源：根 `项目记忆.md:999-1032`；commit `a88851e`（phase-48）；`pipocket/issues/ISSUE-048.md`）

---

## F-007 ISSUE-061 compact 大会话长时间无响应

### Task
定性「~20k/30k tokens 会话 compact 后 >10 分钟无响应」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-061.md`、`ISSUE-071.md:91-135`）。

### Attempt
多次（phase-66 → 67 → 68 → 74 → 77 → 83 → 84 → 86，结论有反复）。

### Failure
**未定性**：stall 现象为真（两个供应商都 stall 且都先扣费），但
>20k tokens 大会话上的 stall 复现**未做**；跨供应商对照在平板侧因 App 主动短路而**不可判定**。
⇒ 既不能判成功、也不能判 stall。**不得写成「stall 已解决」。**

### Cause
- 机制已定位：stall 出在摘要请求本身；pi 每次尝试等 `httpIdleTimeoutMs`（默认 300s）、
  `retry.maxRetries=3` ⇒ 最坏 ≈20 分钟才返回 `Summarization failed: terminated`。
- 但**单因定性已被否证**（手机侧有效对照：两个供应商都 stall）⇒ 须把 App/引擎侧链路重新纳入排查。
- 反复的根因之一：**对照条件不成立**（小会话被 App 主动短路 `会话太小，无需压缩（未调用模型）`）。

### Fix
缓解已落地：`httpIdleTimeoutMs` 接入设置页「网络」组（5 分钟默认 / 30s / 1m / 2m / 禁用，重启引擎生效）；
诊断面已实现（**默认关**）并真机 PASS（一次真实 compact 落盘 4 行、出帧/入帧可区分、`elapsedMs=10`）。

### Lesson
「未构成有效对照」必须如实判「不可判定」，而不是挑一个方向写结论；
对照实验先验证**对照条件本身成立**。

### Preventive Rule
不得把「不可判定」写成「已解决」；对照不成立时先修对照条件
（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T7；[AGENTS.md](AGENTS.md) §5.3）。
（来源：`pipocket/issues/ISSUE-061.md:17-21`、`:95-100`、`:148-198`；`ISSUE-071.md:91-135`；
`pipocket/issues/INDEX.md:194`；`pipocket/docs/acceptance.md:211-212`）

---

## F-008 ISSUE-034「错误行落盘」验收实测未达成

### Task
验收「失败后诊断包里能查到本次失败行」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-073.md:11-50`；`_scratch/tb81/evidence2/T6_diagnostics_after_fail.txt` L8/L127）。

### Attempt
2（平板 + 手机各一轮，结论一致）。

### Failure
**实测未达成**：失败后导出的诊断包引擎日志段**最后一行只是引擎启动**，没有任何本次失败行
（8 类错误串 0 命中）。手机侧离线两次真实失败同形。

### Cause
日志层只保证「引擎 start/exit + 非 JSON 行 + stderr」落盘；`RPC` 层的 `success:false` 响应帧**不进日志**。

### Fix
**口径已拍板（用户）：收窄验收口径、不改代码** ——
ISSUE-034 的 PASS **只指**「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」；
「prompt 级错误行落盘」另立新项并如实标注「实测未达成」（**不写成 PASS**）；「扩展日志」分支未拍板、未做。

### Lesson
验收项写得太宽会把「部分达成」记成 PASS；口径必须与实现能力对齐，且**收窄也要显式拍板**。

### Preventive Rule
同一份证据上「脱敏」与「错误行」是两件事，**必须分别记录**，不得用一个 PASS 覆盖另一个
（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T8；[DECISIONS.md](DECISIONS.md) D13）。
（来源：`pipocket/issues/ISSUE-073.md:11-50`、`:109-119`；`pipocket/issues/INDEX.md:137`、`:206`；
`pipocket/docs/acceptance.md:75`、`:171-177`、`:226`；commit `6718864`）

---

## F-009 ISSUE-058 修 2「运行态资产过期提示条」构造不出

### Task
验证「引擎运行中把 marker 改旧 ⇒ 回前台应出现资产过期提示条」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-073.md:54-93`；`_scratch/tb81/evidence3/TASK8_REPORT.md` §3）。

### Attempt
1（debug 验证包构造 → FAIL）。

### Failure
**未复现（FAIL）**：运行中改 marker 后回前台**不出提示条**（hits=0）。

### Cause
`svc.assetsNeedsUpdate` **只在 App 初始化算一次**（`engine_service.dart:98-104`），回前台对账不重算；
且**冷启动过期时引擎起不来**（`engine_setup.dart:112-121` + `engine_service.dart:234/597`）
⇒ 「引擎运行中」与「提示条」**无法共存**。

### Fix
**phase-86 已修**：新增 `refreshAssetsStaleness()` 只刷 `assetsNeedsUpdate` + marker 实际版本，
`reconcile()` 首行调用 ⇒ 回前台对账**重算**；不改 `assetsReady` / 不写 status / 不碰 `_proc`
（否则引擎页 `actions()` 会把「停止引擎」整行换成「重装引擎资产」，提示条那句「停止引擎后重装」就无从执行）；
提示条文案改为并列 marker 实际值与内嵌期望值。

### Lesson
「构造不出」本身是**有价值的结论**：它暴露了「两个状态无法共存」这个设计缺口，而不是「测试没做到位」。

### Preventive Rule
release 上无法构造的场景，判据降级为**代码级 + 源码契约测试**并显式标注
（此处 `asset_staleness_test.dart` **21 断言**；变异验证：删 `reconcile()` 里的调用应 FAIL）
（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T6）。
（来源：`pipocket/issues/ISSUE-073.md:54-93`、`:121-130`；`pipocket/issues/INDEX.md:191`、`:206`；
`pipocket/docs/acceptance.md:228`）

---

## F-010 ISSUE-075 会话行点击静默 —— 判据不成立、归因被更正

### Task
定性「引擎运行中单击会话行无反应且无任何提示」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-075.md`）。

### Attempt
2 轮真机（v1.1.6/118 与 v1.1.7/119 均复现）+ phase-86 更正。

### Failure
**原判据不成立**：原判据「点击前后 uiautomator dump 字节数完全相同 ⇒ 确认缺陷」
**测不到「当前会话」高亮是否移动** —— 该标记是**纯颜色高亮 + 左侧 accent 边**，
dump 看不到颜色变化。
⇒ 归因不成立（**现象为真**：缺口是成功后**既无文字反馈、也不跳页**）。
第一轮还曾把它误归因成「引擎可能没运行」。

### Cause
用「dump 字节数」代理「页面状态是否变化」，而真实信号不在 dump 里。

### Fix
phase-86 已修：`session_manager.dart` 新增 `_rpcSucceeded` / `_ensureRpcOk`，
`switchSession` 在同步会话文件之前校验 `r['success'] != true`、失败抛 `RpcException`；`newSession` 同口径；
`_continue()` 同会话守卫改 `_toast('已是当前会话')`、成功路径补 `_toast('已切换到：<title>')`（刻意不跳页）。
真机 PASS（平板）：同会话 toast 出现；草稿会话下点历史会话行**真的切换成功**。

### Lesson
下结论前先验证**判据本身**：它测的是我想测的东西吗？

### Preventive Rule
任何「确认缺陷 / 确认修复」的判定必须能回答：「如果结论是错的，这个判据会怎么表现？」
答不出就换判据（→ [LESSONS.md](LESSONS.md) L7；[AGENTS.md](AGENTS.md) §5.3）。
**未修同族（如实）**：`forkFrom` / `cloneSession` / `exportHtml` / `set_session_name` / `renameCurrent` 仍不校验 `success`。
（来源：`pipocket/issues/ISSUE-075.md:1-33`、`:88-131`；`pipocket/issues/INDEX.md:208`；
`pipocket/docs/acceptance.md:229`；commit `6718864`（phase-86））

---

## F-011 ISSUE-076「引擎页回不了顶」—— 已证伪

### Task
定性「引擎页向下滚动后无法滚回顶部，仅 force-stop 恢复」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-076.md`；`_scratch/iss076/REPORT.md`）。

### Attempt
2 轮（task-28 首判「真实缺陷」→ task-30 二轮定位推翻）。

### Failure
**已证伪**：「回不了顶」**不成立** —— 正常手势可一路回顶，
回顶后 uiautomator 指纹与启动态顶部**逐字节相同**（均 9357 B）。
真实机制 = 起手点落在「引擎日志」卡内部时，拖动被该卡的内层 `SingleChildScrollView` 吃掉（同轴嵌套滚动）；
且原记录 **10 次尝试中 9 次方向就是错的**（`input swipe` 的 y 递减 = 手指上滑 = 继续下翻，页面当时已到底 ⇒ 无变化属预期）；
唯一方向正确的 U4，起点实测落在内层滚动区 `[148,596]–[1292,1044]` **之内**（原记「在日志面板之上」有误）。

### Cause
两层叠加：① 对 `input swipe` 方向语义的理解反了；② 唯一的正确尝试又落在嵌套滚动区内。
按原结论去改（加 `ScrollController` / 改 `physics` / `ensureVisible`）**属改错地方**。

### Fix
**不需要代码修复**（`Change Necessity: no-change`）。
切页签「不复位」= `IndexedStack` 保活语义（`TAB1` ≡ `TAB2`，均 12233 B），**设计如此、非缺陷**。
残余 UX 摩擦（底部态日志卡占视口 ≈31%）已按用户拍板归档、不单独立项。

### Lesson
「自动化脚本没做成某件事」优先怀疑**脚本的输入**（方向、起点、前置态），而不是先怀疑产品缺陷。

### Preventive Rule
手势类复现必须先自证**方向语义与起点归属**（A/B 对照：同方向只改起点）；
「只有 force-stop 能恢复」这类强断言要求**可复现的失败序列**，不能只凭若干次无效尝试
（→ [LESSONS.md](LESSONS.md) L7）。
（来源：`pipocket/issues/ISSUE-076.md:5-9`、`:18-58`；`pipocket/issues/INDEX.md:209`）

---

## F-012 测试体系：`flutter test` 起不来 + 测试脚本本身是坏的

### Task
给纯逻辑（聊天状态机 / key 解析 / 工作区路径）建立单测。

### Agent
未标注（明细见根 `项目记忆.md:426-427`、`:962-966`；commit `9fb0687`（phase-32）、`bcee9c8`（phase-45））。

### Attempt
2（先尝试 `flutter test` → 失败；再改纯 dart 路线）。

### Failure
① `flutter test` 在本机**起不来**（`Unable to connect to flutter_tester process`，WebSocket upgrade 失败）；
② 更严重：`tools/run-logic-tests.ps1` **一直是坏的**（UTF-8 无 BOM，PowerShell 5.1 按 GBK 解析成 ParserError）
⇒ 此前所有「逻辑测试全绿」其实都是**手动逐文件跑**的结果，脚本本身从没成功过。

### Cause
① 环境限制（tester WebSocket 通道建不起来），与测试写法无关；
② 脚本文件编码与 PowerShell 5.1 的默认解码假设不一致。

### Fix
把需要断言的逻辑抽成**不 import flutter** 的纯 dart 文件（`app/test/logic/`），
由 `tools/run-logic-tests.ps1` 统一跑；phase-45 给脚本补 BOM 修好。

### Lesson
「绿灯」也要问一句：**是谁在跑、跑的是不是同一份东西**。一个从没成功执行过的脚本给出的绿灯是假的。

### Preventive Rule
测试入口脚本本身要纳入验证（能报出总数与 `exit=0`）；断言脚本用相对 import 的前提是被 import 的 lib 不 import flutter
（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T4；[LESSONS.md](LESSONS.md) L8；[AGENTS.md](AGENTS.md) §5.3）。
（来源：根 `项目记忆.md:426-427`、`:520-521`、`:658-663`、`:962-966`；`pipocket/docs/acceptance.md:99`）

---

## F-013 phase-72~74 v2 UI 重写：扩展状态上屏丢失

### Task
phase-72~74 的 v2 UI 重写（双风格 App PiPoC / PiPoG）。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-065.md`；`pipocket/issues/INDEX.md:198`；commit `47ed993`（phase-79 修复））。

### Attempt
1（回归引入 → phase-79 发现）。

### Failure
**上屏回显丢失**：`setTitle` / `setStatus` / `setWidget` 实际**不上屏**（v1.1.0~v1.1.2），
而文档记「上屏成立」。

### Cause
大范围 UI 重写时，扩展桥的上屏接线被丢掉；同时**文档沿用了重写前的结论**，没有随重写重新验证。

### Fix
phase-79 修复（v1.1.3 平板 / phase-81 手机复验 PASS，`/uidemo2` 零 token：引擎卡四行逐行命中 + `set_editor_text` + notify 三色）。

### Lesson
重写之后，**所有「此前成立」的结论都自动作废**，必须重新验证 —— 文档不会自己变旧，只会变成假话。

### Preventive Rule
大范围重写后强制重跑既有验收项；「沿用旧结论」必须显式标注为「未在本轮验证」
（→ [LESSONS.md](LESSONS.md) L16；[AGENTS.md](AGENTS.md) §5.3）。
（来源：`pipocket/issues/INDEX.md:198`、`:189`；`pipocket/issues/ISSUE-065.md`；commit `47ed993`（phase-79））

---

## F-014 ISSUE-063 D8「模型不在可用列表」—— 可见性假象

### Task
核对 `kimi-k2.6` 是否还在可选模型列表里、能否从 picker 切回。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-063.md`；`pipocket/issues/INDEX.md:196`；commit `cbfe9d8`）。

### Attempt
1（未滚到底就下结论）。

### Failure
**误记**：原记「`kimi-k2.6` 不在 `get_available_models`、无法从 picker 切回」。
phase-81 真机实为：返回 **32 项**、`kimi-k2.6` 按目录序是**第 13 行**，
而手机竖屏 picker **单屏只显示 7 行** ⇒ 它在第 3 屏。

### Cause
**没滚到底就判「不在列表」** —— 把「当前视口里没看到」当成了「列表里没有」。

### Fix
phase-81 逐屏滚到底重新枚举并**实际选中切回**（chip 变 `opencode-go · kimi-k2.6`）；记录更正。

### Lesson
UI 上的「看不见」与数据上的「不存在」是两件事；长列表必须**滚到底**才能下结论。

### Preventive Rule
枚举类结论必须说明**枚举范围与终止条件**（滚到底 / 全量对照），否则标 `[未验证]`
（→ [LESSONS.md](LESSONS.md) L11；`pipocket/docs/acceptance.md:141-154`、`:190`）。
（来源：`pipocket/issues/INDEX.md:196`；commit `cbfe9d8`（phase-80/81）；`pipocket/docs/acceptance.md:141-154`）

---

## F-015 phase-17 提交：`.gitignore` 漏匹配把 54.8MB 二进制提交进 git

### Task
phase-17 提交（release APK 重打追平 + 沙盒残留清理）。

### Agent
未标注（明细见根 `项目记忆.md:366-369`；commit `19d19f2`）。

### Attempt
1（提交后自查发现）。

### Failure
`.gitignore` 的 `releases/*.apk` **不匹配** `*.apk.phase12.bak`
⇒ `git add -A` 把 **54.8MB 备份二进制**提交进了 git。

### Cause
忽略规则按「交付物命名」写，而备份命名多了一层后缀 ⇒ 规则没覆盖到实际出现的文件名。

### Fix
`git rm --cached` 撤销 + 补 `releases/*.bak`、`releases/*.apk.*` 规则（commit `19d19f2`）。

### Lesson
`.gitignore` 的规则要按**实际会出现的文件名**验证，不能只按「标准命名」写。

### Preventive Rule
`releases/` 下任何**新命名**先查 `.gitignore` 再 `git add -A`
（→ [AGENTS.md](AGENTS.md) §5.2；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T2）。
（来源：根 `项目记忆.md:366-369`；commit `19d19f2`（phase-17））

---

## F-016 ISSUE-056 扩展信任开关：纯 UI 摆设

### Task
实现扩展加载的信任开关（`--approve` / `--no-approve`）。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-056.md`；`pipocket/issues/INDEX.md:189`；commit `56a61a0`（phase-58））。

### Attempt
1（本地对照实验揭穿）。

### Failure
**纯 UI 摆设**：开关只写了 UI，**没有接线** —— 本地对照实验证实：无 `--approve` 时扩展**根本不加载**。

### Cause
先做了「用户看得见的那一半」（开关渲染 + 持久化），没做「真正生效的那一半」（把值传进引擎启动参数）。

### Fix
phase-58 真实写 `--approve` / `--no-approve`；引擎页新增扩展可见性卡；phase-59 E2E 真机全通。

### Lesson
一个开关的「存在」不等于「生效」；UI 完成度会伪装成功能完成度。

### Preventive Rule
任何开关类改动必须配一个**能证伪的对照实验**（开/关各跑一次，观察行为差异）
（→ [LESSONS.md](LESSONS.md) L5；[AGENTS.md](AGENTS.md) §0 第 6 条「改完必验」）。
（来源：`pipocket/issues/INDEX.md:189`；commit `56a61a0`（phase-58））

---

## F-017 phase-66 compact 回执「假成功」

### Task
让 compact 回执显示真实 token 差值。

### Agent
未标注（明细见根 `项目记忆.md:1368-1374`、`:1397-1398`；commit `f72bfb1`（phase-67 修复））。

### Attempt
1。

### Failure
**假成功**：回执显示「压缩完成：~1626 → ~1626」（零收益），
实为 pi 返回 `success=false`（`Nothing to compact`）而旧代码**不检查 `success`** 就显示「完成」。

### Cause
compact 分支只读 `r['data']`、不检查成功位 —— 与 F-001 同一类错误（不读显式成功位）的重复出现。

### Fix
phase-67：`success=false` 显示真实错误；`Nothing to compact` 给友好文案「会话太小，无需压缩（未调用模型）」。

### Lesson
同一个「不检查 `success`」的错误在项目里出现了**至少两次**（F-001 的变体）⇒ 它已经不是偶然，而是模式。

### Preventive Rule
所有 RPC 调用一律校验成功位（`r['success'] != true` 即失败）——
这也是 ISSUE-075 修复时新增 `_ensureRpcOk` 的由来（→ [LESSONS.md](LESSONS.md) L1；[FAILURES.md](FAILURES.md) F-010）。
（来源：根 `项目记忆.md:1368-1374`、`:1397-1398`；`pipocket/issues/ISSUE-061.md:32-34`、`:104-105`；
`pipocket/docs/acceptance.md:211`；commit `f72bfb1`（phase-67））

---

## F-018 ISSUE-077「引擎未自动拉起」—— 说法被后续对照实验更正

### Task
定性「App 重启后引擎未自动拉起」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-077.md`；`pipocket/issues/INDEX.md:210`）。

### Attempt
2（task-28 判「未自动拉起」→ task-30 对照实验更正）。

### Failure
**说法被更正**：task-30 证明自动拉起**跟随 force-stop 之前的引擎状态** ——
Case A（kill 前运行中）**2/2 自动拉起**；Case B（先点「停止引擎」再 force-stop）**2/2 保持停止**。
task-28 那次 force-stop 前引擎本来就是停止的（基线 `pidof pi` 空）⇒ 属 Case B、**符合预期** ⇒ **非缺陷**。

### Cause
单次观测未控制**前置状态**（force-stop 前引擎是运行还是停止），把「预期行为」当成了缺陷。

### Fix
不需要代码修复。**次要发现（文案，未修、未单立 issue）**：
`engine_active 标记 存在 · 重开自动拉起` 是**静态文案**，引擎已停止时也照写 ⇒ **不能当拉起判据**。

### Lesson
「行为不符合预期」之前先确认**预期是否考虑了前置状态**；状态机的观测必须带初态。

### Preventive Rule
状态相关结论必须标注**前置状态**与重复次数（2/2 这类计数）；
静态文案不得作为状态判据（→ [LESSONS.md](LESSONS.md) 候补 L19）。
（来源：`pipocket/issues/INDEX.md:210`）

---

## F-019 ISSUE-056 记录误记「值导入包别名 shim 未做」

### Task
维护 ISSUE-056 的记录准确性。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-056.md`；commit `cbfe9d8`）。

### Attempt
1（文档更正提交）。

### Failure
**误记**：文档写「值导入包别名 shim 未做」，实际**已随 phase-61 的 `assetVersion` 5 进资产**
（`pi.tgz` 内 `pi-coding-agent/index.js` 等 **4 项**）。

### Cause
文档记录没跟着资产内容走 —— 资产升级了，issue 里的「未做」没被回头清理。

### Fix
commit `cbfe9d8` 更正记录。

### Lesson
「未做」这类负面记录**不会自己过期**，必须随每次资产/代码升级回头核对。

### Preventive Rule
资产升级（bump `assetVersion`）时必须回头核对所有「未做 / 待做」类记录
（→ [DECISIONS.md](DECISIONS.md) D4；[LESSONS.md](LESSONS.md) L16）。
（来源：`pipocket/issues/INDEX.md:189`；commit `cbfe9d8`）

---

## F-020 phase-69 真机自动化误操作：把 `/uidemo` 当普通消息发出

### Task
phase-69 真机自动化验证（compact 相关）。

### Agent
未标注（明细见根 `项目记忆.md:1440-1441`）。

### Attempt
1（误操作后立即中止并说明）。

### Failure
**误操作事故**：自动化把 `/uidemo` 当**普通消息**发出，触发一次**真实回合**（bash `grep`），
会话 +8 条 ≈ **+$0.005**。

### Cause
本地命令（`/` 开头）本应被 App 拦截、永不发给模型；自动化脚本在错误的输入态下把斜杠命令当正文投递。

### Fix
已中止并向用户说明；费用如实登记。

### Lesson
真机自动化脚本可能**产生真实副作用与真实费用** —— 它不是一个只读探针。

### Preventive Rule
真机自动化前先确认输入态（`/` 命令是否会被拦截）；涉及真实模型调用的步骤要在任务书里显式标价并限定次数
（→ [AGENTS.md](AGENTS.md) §5.1「本地命令永不出网」）。
（来源：根 `项目记忆.md:1440-1441`）

---

## F-021 未修项（如实登记，不粉饰）

### Task
登记「已定性但未修」的开放缺陷。

### Agent
未标注（明细见 `pipocket/issues/INDEX.md`）。

### Attempt
登记类（非单次尝试）。

### Failure
以下三项**仍未修**：
- **ISSUE-068**：默认模型 `opencode-go/kimi-k2.6` 被 **opencode-go 网关**下架 → 手机空会话首条消息
  `410 {"type":"ModelDeprecated",…}`（$0.00 不计费）。**最终归因**：同 id 在 `moonshotai-cn` 正常回 `OK`
  ⇒ 网关侧下架、不是模型被弃用；真因是随包资产（`assetVersion` 5 / pi 0.87.1）内置默认表过期。
- **ISSUE-074**：出厂默认模型 `deepseek/deepseek-v4-flash` 在官方 deepseek 目录中**不存在**（F5）。
  已定性**无功能影响**（新建会话解析为 `deepseek · deepseek-v4-pro`、正常回复 `OK`），
  只剩「设置显示值 ≠ 实际生效模型」的观感不一致。
- **ISSUE-075 同族**：`forkFrom` / `cloneSession` / `exportHtml` / `set_session_name` / `renameCurrent`
  仍不校验 `success`（见 F-010）。

### Cause
- ISSUE-068：候选处置（资产侧更新内置默认表 + bump / App 侧友好归因 + 一键切 / 设置页区分默认值与生效值）**未拍板**。
- ISSUE-074：属观感问题，优先级低于功能性缺陷。
- ISSUE-075 同族：phase-86 只覆盖了 `switchSession` / `newSession` / `_continue` 三处。

### Fix
未修（待拍板 / 待排期）。**不得**写成「已解决」。

### Lesson
「未修」必须显式登记并带**最终归因** —— 否则下一个人会从零重新排查一遍（ISSUE-068 的真因就是这么找到的）。

### Preventive Rule
开放项一律登记到 [TODO.md](TODO.md)，并注明「未修 + 归因 + 候选处置」
（→ [TODO.md](TODO.md)）。
> **已更正（2026-10-06）**：本条目早期版本把 **ISSUE-072** 也列在「未修」里 —— 现更正为
> **ISSUE-072 已修并真机复验 PASS（2026-09-29 phase-85，v1.1.8/120）**
> （依据：`pipocket/issues/ISSUE-072.md:3,106-160`；`pipocket/docs/acceptance.md:225` §6 O15）。
> 仍记「未修」的只有 `pipocket/issues/INDEX.md:205` 那一行，属**该文件未同步**。
（来源：`pipocket/issues/INDEX.md:201`、`:205`、`:207`、`:208`；`pipocket/docs/acceptance.md:223`、`:227`、`:229`）

---

## F-022 phase-86 内置 npm 交付：HEAD ↔ 产物差异

### Task
phase-86 交付 v1.1.10/122（含内置 npm，O8）。

### Agent
未标注（明细见 `pipocket/issues/INDEX.md:211`；commit `9539fde`）。

### Attempt
1（如实登记差异）。

### Failure
**HEAD ↔ 产物差异**：`extractNpm` 的**降级修正**发生在 v1.1.10 构建**之后**
⇒ **交付的 v1.1.10 APK 内仍是旧写法**（首版只包全量分支、marker 命中分支曾漏包），随**下一版**交付。
（该路径在包内 `npm.tgz` 存在时**不可达**，故实际影响有限。）

### Cause
「构建 → 发现结构性缺陷 → 修 → 但没重打」的时序错位；交付物一旦冻结，其后的源码修正就不在包里。

### Fix
结构性修复（降级移入 `extractNpm` 方法体，所有调用点自动继承）；差异**如实登记**在 issue 与 `acceptance.md`。

### Lesson
构建完成后的任何源码修正，都必须显式回答一句：**「这个修正进包了吗？」**

### Preventive Rule
构建后的修正要么重打、要么登记「随下一版交付」；交付物与 HEAD 的差异必须如实登记，不得沉默
（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T2、T10）。
（来源：`pipocket/issues/INDEX.md:211`；`pipocket/docs/acceptance.md:99`、`:213`；commit `9539fde`（phase-86））

---

## 规范依据（standards.txt）

本文件的模板与定位来自 `standards.txt` §6「甚至可以加一个 FAILURES.md」（原文 `:253-305`）：
小节名 `### Task / ### Agent / ### Attempt / ### Failure / ### Cause / ### Fix / ### Lesson / ### Preventive Rule`
**逐字取自该节示例**（原文 `:263-287`），条目编号沿用 `## F-001` 形式（原文 `:263`）。
该节给出的 Harness 闭环 = `Task → Failure → Diagnosis → Fix → Lesson → Rule → Future Agent automatically avoids it`（原文 `:289-305`）。
文末职责表中本文件一行 = 「FAILURES.md ｜ AI以前失败过什么 ｜ Agent复盘时」（原文 `:320`）。
踩坑生命周期中本文件对应「失败 → 诊断 → 修复 → 教训 → 规则」这一段（原文 `:289-305`）；
三者关系树中本文件与 [LESSONS.md](LESSONS.md)、[TROUBLESHOOTING.md](TROUBLESHOOTING.md) 并列，
共同指向 [DECISIONS.md](DECISIONS.md) 与 [AGENTS.md](AGENTS.md)（原文 `:150-164`、`:198-210`）。
```

#### 8.3.1 `FAILURES.md` 行数修正（**覆盖 8.3 的初稿**）

> ⚠️ **8.3 的初稿实测 799 行，超过 SPEC §2.6「单文档 ≤500 行」硬约束** ⇒ 本节为**压缩重写版**，
> 落盘时用**本节**（`8.3.1`），8.3 只作素材留档。
> 压缩原则：**22 条全保留**（编号 F-001~F-022 不变），但每条收紧到 ~17 行；
> 八节模板名（`### Task` / `### Agent` / `### Attempt` / `### Failure` / `### Cause` / `### Fix` / `### Lesson` / `### Preventive Rule`）
> **一条不减**；长证据链改为「一句话 + `（来源：…）`」，明细指向 issue/acceptance。

```markdown
# FAILURES.md —— AI 以前失败过什么

> **本文件 = 失败复盘层**：记录「AI 做过什么、怎么失败的、根因是什么、以后怎么避免」。
> 分工：学到了什么 → [LESSONS.md](LESSONS.md)；具体故障怎么排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)；
> 长期架构决策 → [DECISIONS.md](DECISIONS.md)；必须遵守的规则 → [AGENTS.md](AGENTS.md)。
> 规范来源：`standards.txt` §6，原文逐字归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
>
> **每条固定八节**：`### Task` / `### Agent` / `### Attempt` / `### Failure` / `### Cause` / `### Fix` /
> `### Lesson` / `### Preventive Rule`（小节名逐字来自 standards.txt §6 模板）。
> **`### Agent` 口径**：本项目历史记录普遍**未标注执行者**（只有「我 / 本次会话 / task-NN」）
> ⇒ 一律写「未标注（明细见 <issue/commit/报告>）」，**不虚构**模型名。
> **`### Attempt` 口径**：写第几次尝试，或「登记类（非单次尝试）」。
> 本文件只收录**已经定性**的失败；「未定性 / 不可判定」如实标注，**不写成已解决**。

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
| F-013 | phase-72~74 v2 UI 重写 | 扩展状态上屏丢失而文档记「上屏成立」 |
| F-014 | ISSUE-063 D8 | 可见性假象（没滚到底就判「不在列表」） |
| F-015 | phase-17 提交 | `.gitignore` 漏匹配，54.8MB 备份二进制进 git |
| F-016 | ISSUE-056 扩展信任开关 | 纯 UI 摆设（开关没接线） |
| F-017 | phase-66 compact 回执 | 假成功（不检查 `success` 就显示「完成」） |
| F-018 | ISSUE-077 引擎未自动拉起 | 说法被后续对照实验更正（非缺陷） |
| F-019 | ISSUE-056 记录 | 误记「值导入包别名 shim 未做」 |
| F-020 | phase-69 真机自动化 | 误操作：`/uidemo` 当普通消息发出、真实计费 |
| F-021 | 未修项（如实登记） | ISSUE-068 / 074 仍未修；**ISSUE-072 已修**（见本条更正） |
| F-022 | phase-86 内置 npm 交付 | HEAD ↔ 产物差异（修正晚于构建） |

---

## F-001 修「kimi 无法对话」

### Task
定位并修复「kimi 无法对话、deepseek 可以」。

### Agent
未标注（明细见根 `项目记忆.md:438-462`）。

### Attempt
1（本地复现 → 一次定位）。

### Failure
**错误被静默丢弃**：任何供应商的 401/402/429/5xx/网络错误都被吞掉，UI 无任何显示（本项目自评「最严重的 bug」）。

### Cause
失败时 `message_end` 的 `content` 是**空数组**、错误在 `errorMessage`、`stopReason: 'error'`；
而收尾是 `if (msg.blocks.isNotEmpty) _msgs.add(msg)` ⇒ blocks 空 ⇒ 整条错误被丢弃。

### Fix
检测 `errorMessage != null || stopReason == 'error'` 构造 `error` 块，不再走会丢空 content 的 `_absorbMessage`；
`_friendlyError()` 把裸 HTTP 错误映射成可执行下一步，**原始错误附末尾、绝不吞掉**；新增 `_ErrorCard` 渲染。

### Lesson
判成功/失败必须读**显式成功位或错误字段**；原始错误必须可见。

### Preventive Rule
任何 RPC 分支先回答「失败长什么样」，并让失败路径有 UI 可见出口
（→ [AGENTS.md](AGENTS.md) §5.1；[LESSONS.md](LESSONS.md) L1）。
（来源：根 `项目记忆.md:438-462`；commit `e2655fe`（phase-19）；`.workbuddy/memory/MEMORY.md:121-122`）

---

## F-002 剪贴板导入 key 的截断 bug

### Task
修「粘贴 API key 导入」的解析。

### Agent
未标注（明细见根 `项目记忆.md:485-538`）。

### Attempt
1。

### Failure
**修一个 bug 引入另一个**：无条件 `split('=').last` 把含 `=` 的合法 key 改坏（`sk-abc=def` → `def`）。

### Cause
「剥前缀」的直觉假设「`=` 只出现一次且一定在开头」；base64 风格 key 不满足 ⇒
非法输入的容错变成了合法输入的破坏。

### Fix
只剥**明确认识**的前缀（`export ` / 已知键名 + `=`），其余原样返回。

### Lesson
解析要保守优先：不确定就原样返回，让下游报错，而不是替用户猜。

### Preventive Rule
解析器改动先补**反例断言**（合法值不该被改、非法值不该静默通过）再改实现
（→ [LESSONS.md](LESSONS.md) L2/L3）。
（来源：根 `项目记忆.md:485-538`；commit `94baa2b`（phase-20）；`_scratch/verify-parse.dart` 18 用例）

---

## F-003 ISSUE-021 bash 工具链验收误判 PASS

### Task
验收内置 bash 工具链的端到端闭环。

### Agent
未标注（明细见根 `项目记忆.md:856-865`）。

### Attempt
1（误判）。

### Failure
**误判 PASS**：看到模型回复里有 `Output: hello-pocket-99` 就判闭环成立；
实际 bash 一直是坏的，且工具卡实时输出从不上屏。

### Cause
把**模型自己说的话**当成了证据；两个缺陷（bash 坏 + 输出不上屏）互相掩盖，跨多个 phase 未被发现。

### Fix
修 `libiconv.so` 错命名 + 按 `toolCallId` 回填工具卡输出 + 新增 `check-engine-libs` 守护；OPPO 真机 E2E PASS。

### Lesson
验收要看证据链的源头（工具卡原始输出 / 引擎原始事件 JSON）；模型转述不构成证据。

### Preventive Rule
「工具真的执行了」的结论必须指向一份**非模型生成**的产物
（→ [LESSONS.md](LESSONS.md) L5/L6；[AGENTS.md](AGENTS.md) §5.3「没有证据不得写 PASS」）。
（来源：根 `项目记忆.md:834-889`；commit `984c265`（phase-44）；`pipocket/issues/ISSUE-021.md`）

---

## F-004 kimi 401 的首轮归因错误

### Task
定位「kimi 稳定 401」。

### Agent
未标注（明细见根 `项目记忆.md:542-591`）。

### Attempt
2（首轮归因错误 → 推翻重来）。

### Failure
**归因错误**：首轮怀疑「key 含 `=` 被截断」，真因是 `lib/providers.dart` 缺 `moonshotai` / `moonshotai-cn`
⇒ **用户唯一能选的 Kimi 选项（`kimi-coding`）就是错的**。

### Cause
先入为主接受了「上一个 bug 的余波」这个解释，没有先核对「用户实际有哪些选项可选」。

### Fix
补两个供应商（开放平台 key 走 `api.moonshot.cn/v1` / `api.moonshot.ai/v1`）；
`kimi-coding` 是会员订阅专用、只认 OAuth Bearer。

### Lesson
「上一个 bug 的余波」是最诱人的错误假设；先核对**用户实际可选集合**，再谈输入解析。

### Preventive Rule
供应商/凭证类问题先走本地 RPC 复现拿原始报文（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T5）；
新增供应商只改 `lib/providers.dart`（→ [AGENTS.md](AGENTS.md) §5.1）。
（来源：根 `项目记忆.md:542-591`；commit `4b10c0d`（phase-21）；`pipocket/issues/ISSUE-024.md`）

---

## F-005 release APK 落后代码 3 个 phase

### Task
phase-13/15/16 之后同步交付物。

### Agent
未标注（明细见根 `项目记忆.md:325-326`、`:344-357`）。

### Attempt
1（事后发现）。

### Failure
`releases/pipocket-v1.0.0-arm64-release.apk` 仍是 phase-12（14:38）那份，**未随 phase-13/15/16 更新**
⇒ 交付物落后代码 **3 个 phase**。

### Cause
构建完成后没有把新产物**覆盖回 `releases/`** —— 交付动作与构建动作分离，且没有对账步骤。

### Fix
phase-17 重打并覆盖 `releases/`（镜像目录前台构建、`assembleRelease` 141.5s、54.9MB、
签名 SHA-256 与旧包完全一致、zipalign 通过）；真机覆盖安装验证。

### Lesson
「构建成功」不等于「交付物已更新」；交付必须有显式的覆盖 + 对账步骤。

### Preventive Rule
重打后**必须**覆盖 `releases/` 并做一次产物 ↔ 代码对账；`releases/` 下新命名先查 `.gitignore`
再 `git add -A`（→ [AGENTS.md](AGENTS.md) §5.2；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T2）。
（来源：根 `项目记忆.md:325-326`、`:344-357`、`:366-369`；commit `478b79d`、`19d19f2`（phase-17）；
`pipocket/docs/acceptance.md:84-87`）

---

## F-006 ISSUE-048 沙盒补 git —— NO-GO 全量回滚

### Task
按用户拍板方案 A：在引擎资产里补 git 二进制，让 `pi install git:` 可用。

### Agent
未标注（明细见根 `项目记忆.md:999-1013`）。

### Attempt
1（三条路全堵死 → 判 NO-GO）。

### Failure
**NO-GO，全量回滚**：真二进制进不了 `jniLibs` 的**确切名**；App 私有目录里的 wrapper 脚本被 **SELinux 拒 exec**。

### Cause
SELinux 的 `execve` 检查发生在 **shebang 解析之前**，检查的是**被 exec 的那个文件** ⇒
即使 wrapper 内容是 `exec /path/to/libnode.so …`，wrapper 本身先被拒。

### Fix
全量回滚；改用 pi 原生 skills 机制让 archify 装成（showcase 9/9）；UI 文案如实化止损。

### Lesson
平台安全策略的**判定顺序**比「逻辑上应该可行」更重要；先查「哪一步先被拦」。

### Preventive Rule
涉及 App 私有目录可执行文件的方案先做**最小真机探针**；bash 里可用 node 走 shell **函数**转发，
不用 PATH 垫片脚本（→ [LESSONS.md](LESSONS.md) L13；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T10）。
（来源：根 `项目记忆.md:999-1032`；commit `a88851e`（phase-48）；`pipocket/issues/ISSUE-048.md`）

---

## F-007 ISSUE-061 compact 大会话长时间无响应

### Task
定性「~20k/30k tokens 会话 compact 后 >10 分钟无响应」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-061.md`、`ISSUE-071.md:91-135`）。

### Attempt
多次（phase-66 → 67 → 68 → 74 → 77 → 83 → 84 → 86，结论有反复）。

### Failure
**未定性**：stall 现象为真（两个供应商都 stall 且都先扣费），但 >20k tokens 大会话上的 stall 复现**未做**；
跨供应商对照在平板侧因 App 主动短路而**不可判定** ⇒ 既不能判成功、也不能判 stall。
**不得写成「stall 已解决」。**

### Cause
机制已定位（stall 出在摘要请求本身；每次尝试等 `httpIdleTimeoutMs` 默认 300s、`retry.maxRetries=3`
⇒ 最坏 ≈20 分钟才返回 `Summarization failed: terminated`），但**单因定性已被否证**（手机侧有效对照：
两个供应商都 stall）⇒ 须把 App/引擎侧链路重新纳入排查。反复的根因之一是**对照条件不成立**。

### Fix
缓解已落地：`httpIdleTimeoutMs` 接入设置页「网络」组（5 分钟默认 / 30s / 1m / 2m / 禁用，重启引擎生效）；
诊断面已实现（**默认关**）并真机 PASS（一次真实 compact 落盘 4 行、出帧/入帧可区分、`elapsedMs=10`）。

### Lesson
「未构成有效对照」必须如实判「不可判定」，而不是挑一个方向写结论；对照实验先验证**对照条件本身成立**。

### Preventive Rule
不得把「不可判定」写成「已解决」（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T7；[AGENTS.md](AGENTS.md) §5.3）。
（来源：`pipocket/issues/ISSUE-061.md:17-21`、`:95-100`、`:148-198`；`ISSUE-071.md:91-135`；
`pipocket/issues/INDEX.md:194`；`pipocket/docs/acceptance.md:211-212`）

---

## F-008 ISSUE-034「错误行落盘」验收实测未达成

### Task
验收「失败后诊断包里能查到本次失败行」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-073.md:11-50`）。

### Attempt
2（平板 + 手机各一轮，结论一致）。

### Failure
**实测未达成**：失败后诊断包的引擎日志段**最后一行只是引擎启动**，没有任何本次失败行（8 类错误串 0 命中）。

### Cause
日志层只保证「引擎 start/exit + 非 JSON 行 + stderr」落盘；`RPC` 层的 `success:false` 响应帧**不进日志**。

### Fix
**口径已拍板（用户）：收窄验收口径、不改代码** —— ISSUE-034 的 PASS **只指**
「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」；「prompt 级错误行落盘」另立新项并如实标注
「实测未达成」（**不写成 PASS**）；「扩展日志」分支未拍板、未做。

### Lesson
验收项写得太宽会把「部分达成」记成 PASS；口径必须与实现能力对齐，且**收窄也要显式拍板**。

### Preventive Rule
同一份证据上「脱敏」与「错误行」是两件事，**必须分别记录**
（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T8；[DECISIONS.md](DECISIONS.md) 2026-09-29 F4 条）。
（来源：`pipocket/issues/ISSUE-073.md:11-50`、`:109-119`；`pipocket/issues/INDEX.md:137`、`:206`；
`pipocket/docs/acceptance.md:75`、`:171-177`、`:226`；`_scratch/tb81/evidence2/T6_diagnostics_after_fail.txt` L8/L127）

---

## F-009 ISSUE-058 修 2「运行态资产过期提示条」构造不出

### Task
验证「引擎运行中把 marker 改旧 ⇒ 回前台应出现资产过期提示条」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-073.md:54-93`）。

### Attempt
1（debug 验证包构造 → FAIL）。

### Failure
**未复现（FAIL）**：运行中改 marker 后回前台**不出提示条**（hits=0）。

### Cause
`svc.assetsNeedsUpdate` **只在 App 初始化算一次**（`engine_service.dart:98-104`），回前台对账不重算；
且**冷启动过期时引擎起不来**（`engine_setup.dart:112-121` + `engine_service.dart:234/597`）
⇒ 「引擎运行中」与「提示条」**无法共存**。

### Fix
**phase-86 已修**：新增 `refreshAssetsStaleness()` 只刷 `assetsNeedsUpdate` + marker 实际版本，
`reconcile()` 首行调用 ⇒ 回前台对账**重算**；不改 `assetsReady` / 不写 status / 不碰 `_proc`
（否则引擎页 `actions()` 会把「停止引擎」整行换成「重装引擎资产」，提示条那句「停止引擎后重装」就无从执行）；
提示条文案改为并列 marker 实际值与内嵌期望值。

### Lesson
「构造不出」本身是**有价值的结论**：它暴露了「两个状态无法共存」这个设计缺口，而不是「测试没做到位」。

### Preventive Rule
release 上无法构造的场景，判据降级为**代码级 + 源码契约测试**并显式标注
（此处 `asset_staleness_test.dart` **21 断言**；变异验证：删 `reconcile()` 里的调用应 FAIL）
（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T6）。
（来源：`pipocket/issues/ISSUE-073.md:54-93`、`:121-130`；`pipocket/issues/INDEX.md:191`、`:206`；
`pipocket/docs/acceptance.md:228`）

---

## F-010 ISSUE-075 会话行点击静默 —— 判据不成立、归因被更正

### Task
定性「引擎运行中单击会话行无反应且无任何提示」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-075.md`）。

### Attempt
2 轮真机（v1.1.6/118 与 v1.1.7/119 均复现）+ phase-86 更正。

### Failure
**原判据不成立**：原判据「点击前后 uiautomator dump 字节数完全相同 ⇒ 确认缺陷」**测不到「当前会话」高亮是否移动**
（该标记是**纯颜色高亮 + 左侧 accent 边**，dump 看不到颜色变化）⇒ 归因不成立。
**现象为真**：缺口是成功后**既无文字反馈、也不跳页**。第一轮还曾误归因成「引擎可能没运行」。

### Cause
用「dump 字节数」代理「页面状态是否变化」，而真实信号不在 dump 里。

### Fix
phase-86 已修：新增 `_rpcSucceeded` / `_ensureRpcOk`，`switchSession` 在同步会话文件之前校验
`r['success'] != true`、失败抛 `RpcException`；`newSession` 同口径；`_continue()` 同会话守卫改
`_toast('已是当前会话')`、成功路径补 `_toast('已切换到：<title>')`（刻意不跳页）。真机 PASS（平板）。

### Lesson
下结论前先验证**判据本身**：它测的是我想测的东西吗？

### Preventive Rule
任何「确认缺陷 / 确认修复」的判定必须能回答：「如果结论是错的，这个判据会怎么表现？」
答不出就换判据（→ [LESSONS.md](LESSONS.md) L7；[AGENTS.md](AGENTS.md) §5.3）。
**未修同族（如实）**：`forkFrom` / `cloneSession` / `exportHtml` / `set_session_name` / `renameCurrent` 仍不校验 `success`。
（来源：`pipocket/issues/ISSUE-075.md:1-33`、`:88-131`；`pipocket/issues/INDEX.md:208`；
`pipocket/docs/acceptance.md:229`；commit `6718864`（phase-86））

---

## F-011 ISSUE-076「引擎页回不了顶」—— 已证伪

### Task
定性「引擎页向下滚动后无法滚回顶部，仅 force-stop 恢复」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-076.md`；`_scratch/iss076/REPORT.md`）。

### Attempt
2 轮（task-28 首判「真实缺陷」→ task-30 二轮定位推翻）。

### Failure
**已证伪**：「回不了顶」**不成立** —— 正常手势可一路回顶，回顶后 uiautomator 指纹与启动态顶部
**逐字节相同**（均 9357 B）。真实机制 = 起手点落在「引擎日志」卡内部时拖动被其内层
`SingleChildScrollView` 吃掉（同轴嵌套滚动）；且原记录 **10 次尝试中 9 次方向就是错的**
（`input swipe` 的 y 递减 = 手指上滑 = 继续下翻，页面当时已到底 ⇒ 无变化属预期）；
唯一方向正确的 U4，起点实测落在内层滚动区 `[148,596]–[1292,1044]` **之内**（原记「在日志面板之上」有误）。

### Cause
两层叠加：① 对 `input swipe` 方向语义的理解反了；② 唯一的正确尝试又落在嵌套滚动区内。
按原结论去改（加 `ScrollController` / 改 `physics` / `ensureVisible`）**属改错地方**。

### Fix
**不需要代码修复**（`Change Necessity: no-change`）。切页签「不复位」= `IndexedStack` 保活语义
（`TAB1` ≡ `TAB2`，均 12233 B），**设计如此、非缺陷**。残余 UX 摩擦已按用户拍板归档、不单独立项。

### Lesson
「自动化脚本没做成某件事」优先怀疑**脚本的输入**（方向、起点、前置态），而不是先怀疑产品缺陷。

### Preventive Rule
手势类复现必须先自证**方向语义与起点归属**（A/B 对照：同方向只改起点）；
「只有 force-stop 能恢复」这类强断言要求**可复现的失败序列**（→ [LESSONS.md](LESSONS.md) L7）。
（来源：`pipocket/issues/ISSUE-076.md:5-9`、`:18-58`；`pipocket/issues/INDEX.md:209`）

---

## F-012 测试体系：`flutter test` 起不来 + 测试脚本本身是坏的

### Task
给纯逻辑（聊天状态机 / key 解析 / 工作区路径）建立单测。

### Agent
未标注（明细见根 `项目记忆.md:426-427`、`:962-966`）。

### Attempt
2（先尝试 `flutter test` → 失败；再改纯 dart 路线）。

### Failure
① `flutter test` 在本机**起不来**（`Unable to connect to flutter_tester process`，WebSocket upgrade 失败）；
② 更严重：`tools/run-logic-tests.ps1` **一直是坏的**（UTF-8 无 BOM，PowerShell 5.1 按 GBK 解析成 ParserError）
⇒ 此前所有「逻辑测试全绿」其实都是**手动逐文件跑**的结果，脚本本身从没成功过。

### Cause
① 环境限制（tester WebSocket 通道建不起来），与测试写法无关；② 脚本文件编码与 PS 5.1 的默认解码假设不一致。

### Fix
把需要断言的逻辑抽成**不 import flutter** 的纯 dart 文件（`app/test/logic/`），由 `tools/run-logic-tests.ps1`
统一跑；phase-45 给脚本补 BOM 修好。

### Lesson
「绿灯」也要问一句：**是谁在跑、跑的是不是同一份东西**。一个从没成功执行过的脚本给出的绿灯是假的。

### Preventive Rule
测试入口脚本本身要纳入验证（能报出总数与 `exit=0`）；断言脚本用相对 import 的前提是被 import 的 lib 不 import flutter
（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T4；[LESSONS.md](LESSONS.md) L8）。
（来源：根 `项目记忆.md:426-427`、`:520-521`、`:658-663`、`:962-966`；commit `9fb0687`（phase-32）、`bcee9c8`（phase-45）；
`pipocket/docs/acceptance.md:99`）

---

## F-013 phase-72~74 v2 UI 重写：扩展状态上屏丢失

### Task
phase-72~74 的 v2 UI 重写（双风格 App PiPoC / PiPoG）。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-065.md`）。

### Attempt
1（回归引入 → phase-79 发现）。

### Failure
**上屏回显丢失**：`setTitle` / `setStatus` / `setWidget` 实际**不上屏**（v1.1.0~v1.1.2），而文档记「上屏成立」。

### Cause
大范围 UI 重写时扩展桥的上屏接线被丢掉；同时**文档沿用了重写前的结论**，没有随重写重新验证。

### Fix
phase-79 修复（v1.1.3 平板 / phase-81 手机复验 PASS，`/uidemo2` 零 token）。

### Lesson
重写之后**所有「此前成立」的结论都自动作废**，必须重新验证 —— 文档不会自己变旧，只会变成假话。

### Preventive Rule
大范围重写后强制重跑既有验收项；「沿用旧结论」必须显式标注为「未在本轮验证」
（→ [LESSONS.md](LESSONS.md) L16；[AGENTS.md](AGENTS.md) §5.3）。
（来源：`pipocket/issues/INDEX.md:198`、`:189`；`pipocket/issues/ISSUE-065.md`；commit `47ed993`（phase-79））

---

## F-014 ISSUE-063 D8「模型不在可用列表」—— 可见性假象

### Task
核对 `kimi-k2.6` 是否还在可选模型列表里、能否从 picker 切回。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-063.md`）。

### Attempt
1（未滚到底就下结论）。

### Failure
**误记**：原记「`kimi-k2.6` 不在 `get_available_models`、无法从 picker 切回」。
phase-81 真机实为：返回 **32 项**、`kimi-k2.6` 按目录序是**第 13 行**，
而手机竖屏 picker **单屏只显示 7 行** ⇒ 它在第 3 屏。

### Cause
**没滚到底就判「不在列表」** —— 把「当前视口里没看到」当成了「列表里没有」。

### Fix
phase-81 逐屏滚到底重新枚举并**实际选中切回**（chip 变 `opencode-go · kimi-k2.6`）；记录更正。

### Lesson
UI 上的「看不见」与数据上的「不存在」是两件事；长列表必须**滚到底**才能下结论。

### Preventive Rule
枚举类结论必须说明**枚举范围与终止条件**（滚到底 / 全量对照），否则标 `[未验证]`
（→ [LESSONS.md](LESSONS.md) L11；`pipocket/docs/acceptance.md:141-154`、`:190`）。
（来源：`pipocket/issues/INDEX.md:196`；commit `cbfe9d8`）

---

## F-015 phase-17 提交：`.gitignore` 漏匹配把 54.8MB 二进制提交进 git

### Task
phase-17 提交（release APK 重打追平 + 沙盒残留清理）。

### Agent
未标注（明细见根 `项目记忆.md:366-369`）。

### Attempt
1（提交后自查发现）。

### Failure
`.gitignore` 的 `releases/*.apk` **不匹配** `*.apk.phase12.bak` ⇒ `git add -A` 把 **54.8MB 备份二进制**提交进了 git。

### Cause
忽略规则按「交付物命名」写，而备份命名多了一层后缀 ⇒ 规则没覆盖到实际出现的文件名。

### Fix
`git rm --cached` 撤销 + 补 `releases/*.bak`、`releases/*.apk.*` 规则（commit `19d19f2`）。

### Lesson
`.gitignore` 的规则要按**实际会出现的文件名**验证，不能只按「标准命名」写。

### Preventive Rule
`releases/` 下任何**新命名**先查 `.gitignore` 再 `git add -A`
（→ [AGENTS.md](AGENTS.md) §5.2；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T2）。
（来源：根 `项目记忆.md:366-369`；commit `19d19f2`（phase-17））

---

## F-016 ISSUE-056 扩展信任开关：纯 UI 摆设

### Task
实现扩展加载的信任开关（`--approve` / `--no-approve`）。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-056.md`）。

### Attempt
1（本地对照实验揭穿）。

### Failure
**纯 UI 摆设**：开关只写了 UI、**没有接线** —— 本地对照实验证实：无 `--approve` 时扩展**根本不加载**。

### Cause
先做了「用户看得见的那一半」（开关渲染 + 持久化），没做「真正生效的那一半」（把值传进引擎启动参数）。

### Fix
phase-58 真实写 `--approve` / `--no-approve`；引擎页新增扩展可见性卡；phase-59 E2E 真机全通。

### Lesson
一个开关的「存在」不等于「生效」；UI 完成度会伪装成功能完成度。

### Preventive Rule
任何开关类改动必须配一个**能证伪的对照实验**（开/关各跑一次，观察行为差异）
（→ [LESSONS.md](LESSONS.md) L5；[AGENTS.md](AGENTS.md) §0 第 6 条）。
（来源：`pipocket/issues/INDEX.md:189`；commit `56a61a0`（phase-58））

---

## F-017 phase-66 compact 回执「假成功」

### Task
让 compact 回执显示真实 token 差值。

### Agent
未标注（明细见根 `项目记忆.md:1368-1374`、`:1397-1398`）。

### Attempt
1。

### Failure
**假成功**：回执显示「压缩完成：~1626 → ~1626」（零收益），实为 pi 返回 `success=false`
（`Nothing to compact`）而旧代码**不检查 `success`** 就显示「完成」。

### Cause
compact 分支只读 `r['data']`、不检查成功位 —— 与 F-001 同一类错误（不读显式成功位）的**重复出现**。

### Fix
phase-67：`success=false` 显示真实错误；`Nothing to compact` 给友好文案「会话太小，无需压缩（未调用模型）」。

### Lesson
同一个「不检查 `success`」的错误在项目里出现了**至少两次** ⇒ 它已经不是偶然，而是模式。

### Preventive Rule
所有 RPC 调用一律校验成功位（`r['success'] != true` 即失败）——
这也是 ISSUE-075 修复时新增 `_ensureRpcOk` 的由来（→ [LESSONS.md](LESSONS.md) L1；本文件 F-010）。
（来源：根 `项目记忆.md:1368-1374`、`:1397-1398`；`pipocket/issues/ISSUE-061.md:32-34`、`:104-105`；
`pipocket/docs/acceptance.md:211`；commit `f72bfb1`（phase-67））

---

## F-018 ISSUE-077「引擎未自动拉起」—— 说法被后续对照实验更正

### Task
定性「App 重启后引擎未自动拉起」。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-077.md`）。

### Attempt
2（task-28 判「未自动拉起」→ task-30 对照实验更正）。

### Failure
**说法被更正**：task-30 证明自动拉起**跟随 force-stop 之前的引擎状态** —— Case A（kill 前运行中）
**2/2 自动拉起**；Case B（先点「停止引擎」再 force-stop）**2/2 保持停止**。task-28 那次 force-stop 前
引擎本来就是停止的（基线 `pidof pi` 空）⇒ 属 Case B、**符合预期** ⇒ **非缺陷**。

### Cause
单次观测未控制**前置状态**（force-stop 前引擎是运行还是停止），把「预期行为」当成了缺陷。

### Fix
不需要代码修复。**次要发现（文案，未修、未单立 issue）**：`engine_active 标记 存在 · 重开自动拉起`
是**静态文案**，引擎已停止时也照写 ⇒ **不能当拉起判据**。

### Lesson
「行为不符合预期」之前先确认**预期是否考虑了前置状态**；状态机的观测必须带初态。

### Preventive Rule
状态相关结论必须标注**前置状态**与重复次数（2/2 这类计数）；静态文案不得作为状态判据
（→ [LESSONS.md](LESSONS.md) 候补 L19）。
（来源：`pipocket/issues/INDEX.md:210`）

---

## F-019 ISSUE-056 记录误记「值导入包别名 shim 未做」

### Task
维护 ISSUE-056 的记录准确性。

### Agent
未标注（明细见 `pipocket/issues/ISSUE-056.md`）。

### Attempt
1（文档更正提交）。

### Failure
**误记**：文档写「值导入包别名 shim 未做」，实际**已随 phase-61 的 `assetVersion` 5 进资产**
（`pi.tgz` 内 `pi-coding-agent/index.js` 等 **4 项**）。

### Cause
文档记录没跟着资产内容走 —— 资产升级了，issue 里的「未做」没被回头清理。

### Fix
commit `cbfe9d8` 更正记录。

### Lesson
「未做」这类负面记录**不会自己过期**，必须随每次资产/代码升级回头核对。

### Preventive Rule
资产升级（bump `assetVersion`）时必须回头核对所有「未做 / 待做」类记录
（→ [DECISIONS.md](DECISIONS.md) 2026-09-20 `assetVersion` 条；[LESSONS.md](LESSONS.md) L16）。
（来源：`pipocket/issues/INDEX.md:189`；commit `cbfe9d8`）

---

## F-020 phase-69 真机自动化误操作：把 `/uidemo` 当普通消息发出

### Task
phase-69 真机自动化验证（compact 相关）。

### Agent
未标注（明细见根 `项目记忆.md:1440-1441`）。

### Attempt
1（误操作后立即中止并说明）。

### Failure
**误操作事故**：自动化把 `/uidemo` 当**普通消息**发出，触发一次**真实回合**（bash `grep`），
会话 +8 条 ≈ **+$0.005**。

### Cause
本地命令（`/` 开头）本应被 App 拦截、永不发给模型；自动化脚本在错误的输入态下把斜杠命令当正文投递。

### Fix
已中止并向用户说明；费用如实登记。

### Lesson
真机自动化脚本可能**产生真实副作用与真实费用** —— 它不是一个只读探针。

### Preventive Rule
真机自动化前先确认输入态（`/` 命令是否会被拦截）；涉及真实模型调用的步骤要在任务书里显式标价并限定次数
（→ [AGENTS.md](AGENTS.md) §5.1「本地命令永不出网」）。
（来源：根 `项目记忆.md:1440-1441`）

---

## F-021 未修项（如实登记，不粉饰）

### Task
登记「已定性但未修」的开放缺陷。

### Agent
未标注（明细见 `pipocket/issues/INDEX.md`）。

### Attempt
登记类（非单次尝试）。

### Failure
以下**仍未修**：
- **ISSUE-068**：默认模型 `opencode-go/kimi-k2.6` 被 **opencode-go 网关**下架 → 手机空会话首条消息
  `410 {"type":"ModelDeprecated",…}`（$0.00 不计费）。**最终归因**：同 id 在 `moonshotai-cn` 正常回 `OK`
  ⇒ 网关侧下架、不是模型被弃用；真因是随包资产（`assetVersion` 5 / pi 0.87.1）内置默认表过期。
- **ISSUE-074**：出厂默认模型 `deepseek/deepseek-v4-flash` 在官方 deepseek 目录中**不存在**（F5）。
  已定性**无功能影响**（新建会话解析为 `deepseek · deepseek-v4-pro`、正常回复 `OK`），
  只剩「设置显示值 ≠ 实际生效模型」的观感不一致。
- **ISSUE-075 同族**：`forkFrom` / `cloneSession` / `exportHtml` / `set_session_name` / `renameCurrent`
  仍不校验 `success`（见 F-010）。

### Cause
- ISSUE-068：候选处置（资产侧更新内置默认表 + bump / App 侧友好归因 + 一键切 / 设置页区分默认值与生效值）**未拍板**；
- ISSUE-074：属观感问题，优先级低于功能性缺陷；
- ISSUE-075 同族：phase-86 只覆盖了 `switchSession` / `newSession` / `_continue` 三处。

### Fix
未修（待拍板 / 待排期）。**不得**写成「已解决」。

### Lesson
「未修」必须显式登记并带**最终归因** —— 否则下一个人会从零重新排查一遍（ISSUE-068 的真因就是这么找到的）。

### Preventive Rule
开放项一律登记到 [TODO.md](TODO.md)，并注明「未修 + 归因 + 候选处置」。

> **已更正（2026-10-06）**：本条目早期版本把 **ISSUE-072** 也列在「未修」里 —— 现更正为
> **ISSUE-072 已修并真机复验 PASS（2026-09-29 phase-85，v1.1.8/120）**
> （依据：`pipocket/issues/ISSUE-072.md:3,106-160`；`pipocket/docs/acceptance.md:225` §6 O15）。
> 仍记「未修」的只有 `pipocket/issues/INDEX.md:205` 那一行，属**该文件未同步**。
（来源：`pipocket/issues/INDEX.md:201`、`:205`、`:207`、`:208`；`pipocket/docs/acceptance.md:223`、`:227`、`:229`）

---

## F-022 phase-86 内置 npm 交付：HEAD ↔ 产物差异

### Task
phase-86 交付 v1.1.10/122（含内置 npm，O8）。

### Agent
未标注（明细见 `pipocket/issues/INDEX.md:211`；commit `9539fde`）。

### Attempt
1（如实登记差异）。

### Failure
**HEAD ↔ 产物差异**：`extractNpm` 的**降级修正**发生在 v1.1.10 构建**之后**
⇒ **交付的 v1.1.10 APK 内仍是旧写法**（首版只包全量分支、marker 命中分支曾漏包），随**下一版**交付。
（该路径在包内 `npm.tgz` 存在时**不可达**，故实际影响有限。）

### Cause
「构建 → 发现结构性缺陷 → 修 → 但没重打」的时序错位；交付物一旦冻结，其后的源码修正就不在包里。

### Fix
结构性修复（降级移入 `extractNpm` 方法体，所有调用点自动继承）；差异**如实登记**在 issue 与 `acceptance.md`。

### Lesson
构建完成后的任何源码修正，都必须显式回答一句：**「这个修正进包了吗？」**

### Preventive Rule
构建后的修正要么重打、要么登记「随下一版交付」；交付物与 HEAD 的差异必须如实登记，不得沉默
（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T2、T10）。
（来源：`pipocket/issues/INDEX.md:211`；`pipocket/docs/acceptance.md:99`、`:213`；commit `9539fde`（phase-86））

---

## 规范依据（standards.txt）

本文件的模板与定位来自 `standards.txt` §6「甚至可以加一个 FAILURES.md」（原文 `:253-305`）：
小节名 `### Task / ### Agent / ### Attempt / ### Failure / ### Cause / ### Fix / ### Lesson / ### Preventive Rule`
**逐字取自该节示例**（原文 `:263-287`），条目编号沿用 `## F-001` 形式（原文 `:263`）。
该节给出的 Harness 闭环 = `Task → Failure → Diagnosis → Fix → Lesson → Rule → Future Agent automatically avoids it`（原文 `:289-305`）。
文末职责表中本文件一行 = 「FAILURES.md ｜ AI以前失败过什么 ｜ Agent复盘时」（原文 `:320`）。
踩坑生命周期中本文件对应「失败 → 诊断 → 修复 → 教训 → 规则」这一段（原文 `:289-305`）；
三者关系树中本文件与 [LESSONS.md](LESSONS.md)、[TROUBLESHOOTING.md](TROUBLESHOOTING.md) 并列，
共同指向 [DECISIONS.md](DECISIONS.md) 与 [AGENTS.md](AGENTS.md)（原文 `:150-164`、`:198-210`）。
```

> **【已废弃】** 上面这个 8.3 初稿（`### 8.3 → FAILURES.md`，实测 **799 行**，超 SPEC §2.6 的「单文档 ≤500 行」硬约束）
> 已由 **8.3.1 压缩版**取代，正文已在下方 §10 的最终稿中体现。此处不再重复贴出，避免笔记出现两份 FAILURES 正文。

### 8.4 → `DECISIONS.md`

```markdown
# DECISIONS.md —— 为什么这么设计

> **本文件 = 决策层（ADR）**：记录「为什么最终选了这个方案、否决了什么、代价是什么」。
> 分工：踩坑得到的经验 → [LESSONS.md](LESSONS.md)；具体故障怎么排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)；
> AI 失败复盘 → [FAILURES.md](FAILURES.md)；必须遵守的规则 → [AGENTS.md](AGENTS.md)。
> 规范来源：`standards.txt` §3，原文归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
>
> **每条固定四节**：`### Decision` / `### Rejected` / `### Reason` / `### Consequence`，
> 标题格式 `## <日期> — <标题>`（逐字来自 standards.txt §3 的模板）。
>
> **三者关系（standards.txt §3 的关系树）**：
> ```
> 踩坑
>  │
>  ├── 怎么解决？      → TROUBLESHOOTING.md
>  ├── 学到了什么？    → LESSONS.md
>  └── 导致了什么长期决策？ → DECISIONS.md
> ```
> 因此本文件只收录**由踩坑/验证推动的长期决策**；一次性问题不进本文件。
> **日期口径**：用决策**发生并落地**的日期（多为对应 phase 的提交日，取自 `pipocket/.git/logs/HEAD` 的时间戳）。

## 索引

| # | 日期 | 决策 |
|---|---|---|
| D1 | 2026-09-20 | B1 纯本机单 APK（否决 App ↔ 电脑桥接） |
| D2 | 2026-09-20 | UI 风格锁定 C（Material You 种子色板） |
| D3 | 2026-09-20 | 签名 release keystore 方案 |
| D4 | 2026-09-20 | 引擎资产 `assetVersion` 版本号机制 |
| D5 | 2026-09-20 | 工作区用真实路径而非 SAF |
| D6 | 2026-09-20 | 工作区入口「GUI 为主，两个都做」 |
| D7 | 2026-09-20 | 两条执行通道刻意分离（常驻 RPC / 一次性 CLI） |
| D8 | 2026-09-20 | 安全约定：拒绝接收用户 API key |
| D9 | 2026-09-20 | 镜像目录构建（不修 Gradle 锁，改构建位置） |
| D10 | 2026-09-21 | 纯逻辑抽取 + 纯 dart 测试路线 |
| D11 | 2026-09-23 | 设备端安卓开发走 Termux 路线 |
| D12 | 2026-09-24 | 第三方包引入口径放开 |
| D13 | 2026-09-29 | 内置 npm 接入资产（O8 / ISSUE-078） |
| D14 | 2026-09-29 | ISSUE-073 F4：改验收口径、不改代码 |
| D15 | 2026-09-29 | compact 诊断面只在私有副本，改动不进仓库 |
| D16 | 2026-09-20 | 明令不做（四项） |

---

## 2026-09-20 — B1 纯本机单 APK

### Decision
PiPocket 定位为**纯本机单 APK**：pi 引擎与资产全部内嵌在 App 内，不依赖任何电脑侧组件。

### Rejected
App ↔ 电脑桥接架构（二维码配对 / 远程桥接）。

### Reason
- 单 APK 免去配对与网络依赖，用户装上即可用；
- 桥接方案需要电脑常开、且引入第二条传输链路（更多失败面）。

### Consequence
- 二维码/配对相关实现**移除**；远程桥接（ISSUE-001~005）**降级为可选迭代、未实现**
  （→ `pipocket/docs/acceptance.md:204`）；
- 引擎资产必须随包分发（约 90% 包体），因此有了 D4 的 `assetVersion` 机制。

（来源：根 `项目记忆.md:5`；commit `4ff59cc`（phase-04「拍板变更 B1 纯本机单APK」）；
`pipocket/issues/INDEX.md:27-38`）

---

## 2026-09-20 — UI 风格锁定 C（Material You 种子色板）

### Decision
UI 风格锁定 **C**：Material You 种子色板 + 亮度三档 × 种子色选择器，选择持久化。

### Rejected
A / B 两套备选风格（phase-03 曾同时做出三套风格 token 层，默认 B）。

### Reason
- 种子色方案能同时覆盖浅色/深色/跟随系统，且实现成本集中在 token 层；
- 用户显式拍板。

### Consequence
- 后续所有页面按 C 风格实现；`ui-spec.md` 与 mockup 同步（phase-07）；
- phase-72~74 的 v2 双风格重写（PiPoC / PiPoG）在此基础上做**主题差异化**，不改风格体系。

（来源：commit `41d8fe7`（phase-07「A2 v1.0 锁定 C 风格 + 主题颜色选择器（亮度三档×种子色，持久化）」）；
`pipocket/issues/INDEX.md:15`）

---

## 2026-09-20 — 签名 release keystore 方案

### Decision
发布签名用**自签 keystore**：RSA 4096 / 有效期 30 年 / `CN=PiPocket`，PKCS12 格式、
`keyPassword = storePassword`；凭据写在 `app/android/key.properties`（gitignore）；
Gradle `signingConfigs.release` 用 `rootProject.file()` 解析 `storeFile`。

### Rejected
debug 签名发布；把 keystore 与凭据提交进仓库。

### Reason
- 侧载分发不需要 Play 签名，但要**能覆盖升级** ⇒ 签名必须长期稳定；
- keystore 与凭据属敏感资产，不入库。

### Consequence
- 证书 SHA-256 恒为 `450abf95…10b556`，是「同签名覆盖安装、数据保留」的判据；
- **`pipocket/releases/pipocket-release.keystore` 进入禁删清单**（丢失无法覆盖升级，→ [AGENTS.md](AGENTS.md) §5.6）；
- 因为 `rootProject.file()` 解析，**镜像目录构建必须先确认镜像根有 keystore**（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T1）；
- debug ↔ release 签名不同，互换需卸载。

（来源：根 `项目记忆.md:161-167`；commit `f0b710b`（phase-12）；
`pipocket/docs/acceptance.md:99`；[AGENTS.md](AGENTS.md) §5.6）

---

## 2026-09-20 — 引擎资产 `assetVersion` 版本号机制

### Decision
引擎资产（`pi.tgz` / `.so` 等）用**显式版本号** `assetVersion` 管理：
`engine_manifest.json` 内嵌期望值，设备侧 marker 写 JSON；**旧文本 marker 或解析失败一律判 `needsUpdate`**。

### Rejected
靠文件存在性判断「资产是否已安装」；靠时间戳/mtime 比较。

### Reason
- 存在性无法区分「装过旧版」与「装过新版」⇒ 老用户升级后会**继续跑旧 pi**；
- 时间戳在覆盖安装/多 flavor 场景下不可靠。

### Consequence
- **更新 `pi.tgz` / `.so` 必须 bump `assetVersion`**，否则升级不生效（→ [AGENTS.md](AGENTS.md) §5.2 相关纪律）；
- 历史实证值：**3 → 4 → 5 → 6**（`984c265` / `4cbd072` / `c59752a` / `6718864`）；
- 过期时冷启动引擎**起不来**，运行中改 marker 则提示条**不可达**（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T6）；
- 资产升级时必须回头核对所有「未做 / 待做」类记录（→ [FAILURES.md](FAILURES.md) F-019）。

（来源：commit `49fb2f4`（phase-31「引擎资产版本号——engine_manifest.json(assetVersion=2)+marker改JSON带版本」）；
根 `项目记忆.md:624-627`；`pipocket/docs/acceptance.md:101`；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T6）

---

## 2026-09-20 — 工作区用真实路径而非 SAF

### Decision
工作区（cwd）用**真实文件系统路径**：申请「所有文件访问」+ **自建目录浏览器**，直接 `Directory(path).listSync()`。

### Rejected
SAF（Storage Access Framework）URI 作为工作区。

### Reason
引擎对 cwd 做**裸 FS I/O**，SAF URI 不是合法 cwd ⇒ 引擎侧无法工作。
（实测：目标目录不存在报 `MissingSessionCwdError`，不崩。）

### Consequence
- 明确**不为 Play 上架改 SAF**（当前侧载分发，→ 本文件 D16）；
- 「SAF 单目录授权」降级为可选小项（→ `pipocket/docs/acceptance.md:216` O7）；
- 工作区切换链路固定为 `WorkspaceManager`（持久化 + 路径 + 权限桥）→ `EngineService.cwdOverride` →
  `SessionManager.enterWorkspace()`（→ [AGENTS.md](AGENTS.md) §5.1）。

（来源：`pipocket/issues/INDEX.md:64-77`；`.workbuddy/memory/MEMORY.md:56-63`；
commit `a93d51a`（phase-27）、`78eec28`（phase-28）；[AGENTS.md](AGENTS.md) §5.1）

---

## 2026-09-20 — 工作区入口「GUI 为主，两个都做」

### Decision
工作区切换同时提供**图形化按钮**与 **`/cd` 命令**两条入口，且**两条入口必须共用同一个 `enter(path)`**。

### Rejected
只做 `/cd`；或只做 GUI 按钮。

### Reason
- GUI 消灭「手打 Android 长路径」的痛点（这是主要场景）；
- `/cd` 保留键盘流用户的效率；
- **共用 `enter(path)`** 是关键 —— 否则两条入口的语义会漂移。

### Consequence
- `WorkspaceManager` → `EngineService.cwdOverride` → `SessionManager.enterWorkspace()` 链路不可漂移，
  **别再把 cwd 写死成 `support.path`**（→ [AGENTS.md](AGENTS.md) §5.1）；
- `enterWorkspace()` 的双机制设计（机制 1 切换失败 → 机制 2 重启引擎）成为既有意图，
  phase-86 让机制 1 能感知 `success:false` 属**修正而非回归**（→ [FAILURES.md](FAILURES.md) F-010）。

（来源：commit `38c0a9e`（phase-26「入口选型决策——/cd vs 图形化按钮（结论：GUI 为主，两个都做）」）；
`pipocket/issues/INDEX.md:68-72`；[AGENTS.md](AGENTS.md) §5.1）

---

## 2026-09-20 — 两条执行通道刻意分离

### Decision
引擎调用分两条**互不混用**的通道：
1. **常驻 `--mode rpc`**：JSONL 帧 + RPC 关联（由 `EngineService` 独占管理）；
2. **一次性 CLI**（`runCli` / `piVersion`）：纯文本、跑完即退。

### Rejected
用同一条通道同时承载 RPC 帧与 CLI 输出。

### Reason
CLI 的纯文本输出会**污染 JSONL 帧解析** —— 两种输出的形状不同，混在一起无法可靠区分。

### Consequence
- **引擎进程只由 `EngineService` 管**，别绕过它自己 `Process.start`（→ [AGENTS.md](AGENTS.md) §5.1）；
- 诊断帧机制（D15）只挂在 RPC 通道上；
- `EngineService.rpc()` 对**任何** `type == 'response'` 帧都直接 `complete(obj)`、不因 `success:false` 抛异常
  ⇒ 调用方必须自己校验成功位（这是 F-001/F-017/F-010 反复出现的根源，→ [FAILURES.md](FAILURES.md) F-017）。

（来源：`.workbuddy/memory/MEMORY.md:26-27`；根 `项目记忆.md:339-341`；[AGENTS.md](AGENTS.md) §5.1）

---

## 2026-09-20 — 安全约定：拒绝接收用户 API key

### Decision
**拒绝接收用户的 API key**：敏感凭证不进对话、不进日志、不进记忆。
排查供应商类问题用**假 key 本地 RPC 复现**。

### Rejected
让用户把 key 贴进对话以便直接复现；把 key 写进调试日志。

### Reason
- 对话/日志/记忆都是**长期留存**的载体，key 一旦进入就无法收回；
- 实测证明**假 key 足够定位**：错误路径与真 key 相同（phase-19 就是用假 key 一次定位到根因）。

### Consequence
- 诊断包必须**三层脱敏**（`sk-` token / `Bearer` / JSON 凭证字段），`auth` 段只列供应商 id
  （→ [AGENTS.md](AGENTS.md) §5.4；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T8）；
- 「构造缺 key」这类验证在设备上**不可做**（需删用户凭证）⇒ 只能用单测替代并如实标注
  （例：ISSUE-071 F2b **不可验证**）；
- 本地复现方法论成为固定套路（→ [LESSONS.md](LESSONS.md) L4）。

（来源：根 `项目记忆.md:478-481`、`:664-666`；`pipocket/docs/acceptance.md:75`；
`pipocket/issues/ISSUE-071.md:29-31`；[AGENTS.md](AGENTS.md) §5.4）

---

## 2026-09-20 — 镜像目录构建（不修 Gradle 锁，改构建位置）

### Decision
构建在**镜像目录** `F:\workspace\pipocket-rel-build\app` 进行，而不是在仓库内原地构建：
`robocopy` 同步 `app/` 子树（排除 `build` / `.dart_tool` / `.gradle*` / `key.properties` / `local.properties`），
**`robocopy` 与 `flutter build` 分成两条命令、都前台跑**。

### Rejected
① 原地构建并设法杀掉残留 Gradle daemon；② 修 Gradle 锁本身；③ 后台跑构建。

### Reason
- 构建成功后**残留的 Gradle daemon 会锁死项目 `.gradle` 目录**，且 java 进程**杀不掉**
  （`Stop-Process` 访问被拒绝、`gradlew --stop` 也认不出它）⇒ 后续构建必报 `executionHistory.lock`「拒绝访问」；
- 后台任务容器会干扰 JVM FileLock（kotlin-dsl accessors `.lock` 拒绝访问），且会被 **~2 分钟看门狗静默掐掉**；
- 换构建位置是**成本最低且可复现**的解法（一次通过 378.9s）。

### Consequence
- 每次构建前要**先确认镜像根有 keystore**（`robocopy` 只同步 `app/` 子树，永远不带过去）
  ⇒ 缺了 `validateSigningRelease` 失败、白跑 6 分钟（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T1）；
- 镜像目录用独立的 `GRADLE_USER_HOME`（`F:\workspace\.gradle-home-b`；私有副本构建另用 `.gradle-home-tb`）；
- 构建必须**前台**跑 + `timeout: 600000`；失败先直接重试一次（→ [AGENTS.md](AGENTS.md) §5.2）。

（来源：根 `项目记忆.md:131-146`、`:171-175`、`:594-597`；`.workbuddy/memory/MEMORY.md:77-96`；
`pipocket/docs/acceptance.md:99`）

---

## 2026-09-21 — 纯逻辑抽取 + 纯 dart 测试路线

### Decision
把**需要断言的逻辑抽成不 import flutter 的纯 dart 文件**（`app/test/logic/`），
用 `dart run` + `pipocket/tools/run-logic-tests.ps1` 统一跑，而不是与 `flutter test` 对抗。

### Rejected
① 修 `flutter test` 的本机环境问题；② 放弃单测、只靠真机截图验证。

### Reason
- `flutter test` 在本机**起不来**（`Unable to connect to flutter_tester process`，WebSocket upgrade 失败）——
  这是环境限制，不是测试写法问题；
- 「只靠真机截图」会让逻辑回归无法低成本覆盖（真机验证要装机、要点按、要人看）。

### Consequence
- `chat_reducer.dart`（ChatReducer / EventOutcome，状态变更与 UI 副作用的分界线）、`key_parse.dart`、
  `workspace_paths.dart` 三个无 flutter 依赖文件被抽出（`9fb0687`）；
- `app/test/logic/` 纯 dart 测试从 4 文件 75 断言成长为**当前基线 24/24**（→ `acceptance.md:99`）；
- `test/logic` 的相对导入与 `print` 在 `analysis_options` 里**显式豁免**（刻意设计）；
- 新增逻辑时先判断「能不能不依赖 flutter」（→ [AGENTS.md](AGENTS.md) §5.3）。

（来源：commit `9fb0687`（phase-32）；根 `项目记忆.md:658-663`、`:679-680`、`:426-427`；
`pipocket/issues/INDEX.md:136`；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T4）

---

## 2026-09-23 — 设备端安卓开发走 Termux 路线

### Decision
「让 AI 在设备内开发安卓 App」走 **Termux 桥**路线（PiPocket ↔ Termux），
按四档递进探针验证：Java + 框架 API → Kotlin → Gradle/AGP → Jetpack Compose。

### Rejected
在 App 内自带完整 Android 构建工具链（无 Termux）。

### Reason
- Termux 已提供可用的 JDK / Android SDK / Gradle 环境（用户侧既有资产）；
- 桥只做**启动与投递**，把构建留给设备端成熟工具链 ⇒ 实现面小。

### Consequence
- 四档探针**全部真机 PASS**（`2453926` → `72a6e44` / `9f20c8b` / `8446124` / `dbb2371`）；
- 产品化产物落在 `pipocket/ondevice-android/`（含 `template` / `template-kotlin` / `template-gradle` / `template-compose`）；
- **进 `pipocket/ondevice-android/` 前必读其 `AGENTS.md`**（→ [AGENTS.md](AGENTS.md) §5.6）；
- Termux 侧 `~/.gradle` / `~/android-sdk` / `~/bin` / `~/.android/debug.keystore` 进入**禁删清单**。

（来源：commit `2453926`（phase-50）→ `72a6e44`（phase-51）/ `9f20c8b`（phase-52）/ `8446124`（phase-53）/ `dbb2371`（phase-54）；
`pipocket/issues/INDEX.md:175-183`；[AGENTS.md](AGENTS.md) §5.6）

---

## 2026-09-24 — 第三方包引入口径放开

### Decision
**放开第三方 Flutter 包的引入**，前提是**不违反 PRD §0 总原则**：任何功能**零额外 token 消耗**。
平台通道类能力仍**优先自写 MethodChannel**。

### Rejected
① 完全禁止第三方包；② 无条件放开。

### Reason
- 完全禁止会让 UI/渲染类能力重复造轮子（成本高、质量低）；
- 无条件放开可能引入「暗中调用模型/联网」的依赖，违反零额外 token 原则。

### Consequence
- 渲染层引入 `flutter_mermaid` 等（phase-60）；失败路径回退代码块；
- 引入任何包前必须先核「它会不会产生额外 token / 联网行为」；
- 平台通道类仍自写（→ [AGENTS.md](AGENTS.md) §5.1）。

（来源：`pipocket/issues/INDEX.md:213-216`；commit `4cbd072`（phase-56 记 PRD §0 总原则）；
`pipocket/docs/acceptance.md:205`）

---

## 2026-09-29 — 内置 npm 接入资产（O8 / ISSUE-078）

### Decision
把 **npm 11.19.0 整棵目录**（含自带 `node_modules`）打进引擎资产 `app/assets/engine/npm.tgz`
（3,389,735 B，全程离线），`assetVersion` **5 → 6**；
并在**入口文件存在时**注入 `npmCommand = [<nativeLibraryDir>/libnode.so, <support>/npm/bin/npm-cli.js]`。

### Rejected
① 让 `pi install npm:` 永久不可用（如实告知用户）；② 在设备端联网安装 npm；
③ 用 PATH 垫片脚本暴露 npm（SELinux 会拒 exec 私有目录文件，见 D-前身 ISSUE-048 NO-GO）。

### Reason
- `spawn npm ENOENT` 的真因是资产不含 npm + 引擎沙盒 PATH 不含任何 App 目录；
- `libnode.so` 是**唯一确定可 exec** 的东西 ⇒ 用它当解释器跑 `npm-cli.js`；
- 内置 npm 满足 `engines.node = ^20.17.0 || >=22.9.0`（设备内嵌 node 为 v26.4.0）。

### Consequence
- APK 从 v1.1.8 `70,357,349 B` 增至 v1.1.10 `73,747,214 B`（**+3,389,865 B**），设备落盘 **+13.21 MB**；
- **解压失败不得连累 pi 安装**（降级退回 `spawn npm ENOENT`）——
  该降级已**结构性**移入 `extractNpm` 方法体，所有调用点自动继承；
- ⚠️ **该修正发生在 v1.1.10 构建之后** ⇒ 交付的 v1.1.10 APK 内仍是旧写法，**随下一版交付**
  （→ [FAILURES.md](FAILURES.md) F-022）；
- `bash` 里的**裸 `npm`/`npx`** 是否可用**未验证**（注入的是 pi 的 `npmCommand`，不是 PATH 垫片）；
- 设置页输入框 hint 恢复为「`npm:包名 或 ./local/path`」（→ `acceptance.md:116-119`）。

（来源：`pipocket/issues/INDEX.md:211`；`pipocket/docs/acceptance.md:99`、`:109`、`:116-119`、`:213`；
commit `6718864`（phase-86）+ `9539fde`）

---

## 2026-09-29 — ISSUE-073 F4：改验收口径、不改代码

### Decision
对 ISSUE-034 的「错误行落盘」验收项：**收窄验收口径**，**不扩展日志实现**。
ISSUE-034 的 PASS **只指**「引擎 start/exit + `[ext-ui]` 事件落盘且导出脱敏」；
「prompt 级错误行落盘」**另立新项**并如实标注「**实测未达成**」（**不写成 PASS**）。

### Rejected
**扩展日志实现**（让 prompt 级失败也落盘）—— 该分支**未拍板、未做**。

### Reason
- 实测证据一致（平板 + 手机两轮）：`RPC` 层 `success:false` 不落盘，包内日志末条仍是「引擎启动」；
- 脱敏目标**已经达成**（`sk-` / `Bearer` 0 命中，长 token 全为 UUID）⇒ 不该因为一个未达成的子项否定整项；
- 需要 prompt 级可观测时，已有更合适的机制（诊断帧，见 D15）。

### Consequence
- 验收记录必须把「脱敏」与「错误行」**分开写**，不得用一个 PASS 覆盖另一个
  （→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T8；[FAILURES.md](FAILURES.md) F-008）；
- 开放项登记到 [TODO.md](TODO.md)，不写成「已解决」；
- 「口径收窄」本身也要**显式拍板**，不能由执行者默默调整（→ [AGENTS.md](AGENTS.md) §5.3）。

（来源：`pipocket/issues/ISSUE-073.md:109-119`；`pipocket/issues/INDEX.md:206`；
`pipocket/docs/acceptance.md:75`、`:171-177`、`:226`；commit `6718864`（phase-86））

---

## 2026-09-29 — compact 诊断面只在私有副本，改动不进仓库

### Decision
compact 诊断面（`diagCompactFrames` 落 compact 请求/响应帧 + pi 侧 `compaction*` 生命周期帧）**默认关**；
真机验证时**只在私有副本** `F:\workspace\tb86-diag` 里**强制** `_diagFrames = true`，
同 `versionCode` 122 覆盖安装到平板；验证完成后**装回正式版**。**该改动不进仓库。**

### Rejected
① 把开关默认值直接改成 `true` 后交付；② 在设置页加 UI 写入入口；
③ 只改字段默认值就以为能打开（**不够**：`_diagFrames` 每次启动都被 `engine_args.json` 覆盖）。

### Reason
- 诊断帧会把**原始帧**落盘，属调试能力，默认开会让所有用户的日志体积与隐私面变大；
- `release` 无 `run-as`，走不了 `run-as cp files/engine_args.json` ⇒ 只能改源码重打包；
- 用**私有副本**而非主干，保证交付物与仓库状态一致。

### Consequence
- 诊断版与交付版**同 versionCode 122 但内容不同** ⇒ 版本归属必须写清（避免「同号不同内容」再现）；
- `diagCompactFrames` 全仓只出现在 `engine_service.dart` 的两处与契约测试里
  ⇒ **设置页没有任何 UI 写入入口**，打开它只能改源码重打包或 `run-as`（→ [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T7）；
- 诊断帧的 frame **先过 `redactLine()` 再落盘**（与常规日志「原文落盘、导出时脱敏」刻意不同）；
- `engine_log` 轮转出的 `.log.1` **不在导出范围内** ⇒ 调查须事发后尽快导出。

（来源：`pipocket/issues/ISSUE-061.md:148-198`；`pipocket/issues/INDEX.md:194`；
`pipocket/docs/acceptance.md:101`；commit `6718864`（phase-86））

---

## 2026-09-20 — 明令不做（四项）

### Decision
以下四项**明确不做**：① Flutter 层抠包体；② 为 Play 上架改 SAF；③ 多会话并行；④ 远程桥接（已随 D1 降级）。

### Rejected
「顺手做掉」这四项中的任何一项。

### Reason
- **抠包体**：收益 <1MB，而引擎资产占约 90% ⇒ 投入产出比极低；
- **改 SAF 上架**：当前是**侧载分发**，上架不是目标（且引擎需要真实路径，见 D5）；
- **多会话并行**：pi 是**单 runtime**，架构上不支持；
- **远程桥接**：已由 D1 否决。

### Consequence
- 这四项不进 [TODO.md](TODO.md) 的开放项（避免被当成待办）；
- 相关需求再次出现时，先引用本条决策，不要重新评估
  （→ `pipocket/docs/acceptance.md:231`、`pipocket/issues/INDEX.md:213-214`）。

（来源：`pipocket/issues/INDEX.md:213-214`；`pipocket/docs/acceptance.md:205`、`:231`；根 `项目记忆.md:830`）

---

## 规范依据（standards.txt）

本文件的模板与定位来自 `standards.txt` §3「`DECISIONS.md`：如果踩坑最终导致了架构决策」（原文 `:116-164`）：
标题格式 `## <日期> — <标题>` 与小节名 `### Decision / ### Rejected / ### Reason / ### Consequence`
**逐字取自该节示例**（原文 `:126-148`）。
该节明确要求：「这种不要只写 Lessons」（原文 `:122`）—— 即**由踩坑推动的长期决策必须单独成条**。
**三者关系树**（原文 `:150-164`）要求本文件对应「导致了什么长期决策？」分支，本文件在开头已复现该树。
文末职责表中本文件一行 = 「DECISIONS.md ｜ 为什么这么设计 ｜ 修改架构时」（原文 `:317`）。
踩坑生命周期（原文 `:219-248`）中，本文件承接「可复现问题」在 LESSONS 之后的**长期化**环节；
§4 的升级闭环（踩坑 → Lessons → 发现会重复发生 → 升级为规则 → [AGENTS.md](AGENTS.md)，原文 `:198-210`）
解释了为什么本文件与 [AGENTS.md](AGENTS.md) 必须分开：**决策是「为什么」，规则是「必须怎么做」**。
```

---

## 9. 阶段二落盘清单（收到 Lead「T1 就绪」后执行）

1. `team_task_get task-4` → `team_task_update action=claim`（带最新 revision）。
2. `read _scratch/standards-reorg/VERIFY-STALE.md`：把落在四份文档 scope 的每条过时/矛盾记录，
   按 §8 初稿对应条目**就地改写 + 加 `> 已更正（2026-10-06）：…` 标注**（格式见 00-SPEC.md §2.4）。
3. 依次 `write` 四份根文档（内容 = §8.1 / §8.2 / §8.3 / §8.4 的围栏正文，再叠加第 2 步的更正标注）。
4. 自检（逐条打勾）：模板小节名逐字一致 / 每份含 `## 规范依据（standards.txt）` / 每条事实带 `（来源：…）` /
   TROUBLESHOOTING 每条有 `### Verification` 且是可复现判据 / 各文档 ≤500 行 / 相对路径互链 /
   无编造 commit-issue-行号 / 口径红线（ISSUE-061「不可判定」、ISSUE-068/074「未修」、ISSUE-072「已修」、
   ISSUE-073 F4「口径已改、错误行实测未达成」、ISSUE-075/076「保留原归因→更正」轨迹）。
5. `team_task_update action=complete` → `send_message` 给 `lead` 报：路径 + 行数 + 条目数 + 遗留问题。
