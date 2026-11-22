# VERIFY-FINAL — T6 独立复核报告

> 复核人：auditor（task-6）｜日期：2026-10-06 ｜ 阶段：3（已解锁 shell）
> 复核对象：工作区根十文档体系（`AGENTS.md` / `PROJECT.md` / `TODO.md` / `DECISIONS.md` / `MEMORY.md` / `LESSONS.md` / `TROUBLESHOOTING.md` / `FAILURES.md` / `RESEARCH.md` / `CHANGELOG.md`）+ `archive/`
> 依据：`archive/standards-原文-2026-10-06.txt`（336 行，**已实测与桌面原件逐字节相同**）+ `_scratch/standards-reorg/VERIFY-STALE.md`（v1，22 条）+ `VERIFY-STALE-ADDENDUM.md`（15 条）
> 纪律：**只读复核**——未修改任何被复核文档；只写本文件与 ADDENDUM；`pipocket/**` 只读。发现问题只报告，返工由对应 owner 执行。
> 复核方式：**独立重跑**（未照抄 Lead 自检）；证据均为本会话实测输出。

---

## 0. 总结论

# ✅ **可交付**（附带 2 项需返工 + 1 项建议）

| 维度 | 结果 |
|---|---|
| 十文档存在/非空/UTF-8/≤500 行/含规范依据小节 | **10/10 PASS** |
| standards.txt §1–§6 + 职责表逐条覆盖 | **PASS**（7 项全 PASS） |
| T1 清单 37 条落地（0 遗漏） | **PASS**（35 条已落地；A-26 为审计元条目，无需落地） |
| 一致性抽查（12 项关键事实） | **PASS**（无未标注的矛盾值） |
| 互链可达性 | **PASS**（272/272 可达，0 断链） |
| `pipocket/` 零改动 | **PASS**（`git status --porcelain` 0 行） |
| 归档完整性 | **PASS**（字节数 + SHA-256 全部一致） |
| **需返工项** | **2 项**：**A-27**（HEAD 未落文档，owner=scribe-core）、**A-28**（TROUBLESHOOTING 用 v1 单包名，owner=scribe-runbooks） |
| 建议项 | 1 项：S3/S4 缺 `> 已更正` 标注（合规性，非事实错误） |

> **判定尺度说明**：A-27/A-28 均为**基线/命令层面的不完整或过时**，**不影响任何结论的正确性**，且 A-27 的「产物差异」本身已被 `FAILURES.md` F-020 与 `TODO.md` B9 如实登记。故整体判 **可交付**，两项作为**建议返工**（非阻断）。

---

## 1. 复核项 5：十文档存在 / 非空 / UTF-8 / ≤500 行 / 规范依据小节 —— **PASS**

实测命令：`[System.IO.File]::ReadAllBytes` + `UTF8Encoding($false,$true)` 严格解码 + 行数/正则计数。

| 文档 | 字节 | 行数 | UTF-8 | BOM | 规范依据小节 | ≤500 行 |
|---|---|---|---|---|---|---|
| AGENTS.md | 10,604 | 177 | OK | 无 | ✅ `:174` | ✅ |
| PROJECT.md | 16,383 | 205 | OK | 无 | ✅ `:199` | ✅ |
| TODO.md | 25,194 | 159 | OK | 无 | ✅ `:156` | ✅ |
| DECISIONS.md | 29,539 | 369 | OK | 无 | ✅ `:350`/`:358` | ✅ |
| MEMORY.md | 15,477 | 191 | OK | 无 | ✅ `:185` | ✅ |
| LESSONS.md | 23,899 | 462 | OK | 无 | ✅ `:451` | ✅ |
| TROUBLESHOOTING.md | 36,652 | 382 | OK | 无 | ✅ `:372` | ✅ |
| FAILURES.md | 34,409 | **499** | OK | 无 | ✅ `:489` | ✅（**距上限仅 1 行**） |
| RESEARCH.md | 25,452 | 158 | OK | 无 | ✅ `:155` | ✅ |
| CHANGELOG.md | 13,611 | 160 | OK | 无 | ✅ `:154` | ✅ |

- **10/10 全部 PASS**；全部无 BOM、全部严格 UTF-8 可解码。
- ⚠️ **风险提示（非 FAIL）**：`FAILURES.md` = 499/500 行，**再增 2 行即越限**。建议 owner（scribe-runbooks）后续新增失败条目时改为「索引 + 指针」或拆出续篇，避免越限返工。

## 2. 复核项 1：standards.txt §1–§6 + 职责表逐条对照 —— **PASS**

### §1 LESSONS 模板（问题 / 结果 / 原因 / Lesson / 以后）—— **PASS**
`LESSONS.md` 五个小节**各 17 处**，逐条配对：`### 问题` :45,74,96,116,139,162,182,209,232,253,273,294,315,338,363,385,416｜`### 结果` :48,77,99,119,142,165,185,212,235,256,276,297,318,341,366,388,420｜`### 原因` :52,80,102,123,146,168,191,215,238,259,279,300,321,346,369,395,425｜`### Lesson` :57,84,105,127,149,171,195,218,241,262,282,303,326,349,373,399,428｜`### 以后` :65,88,108,131,153,174,199,222,245,265,286,306,329,353,377,405,431。

### §2 TROUBLESHOOTING 模板（Symptoms / Diagnosis / Root Cause / Fix / Verification）—— **PASS**
`TROUBLESHOOTING.md` 五小节**各 13 处**：`Symptoms` :36,81,103,132,153,178,203,231,252,276,307,330,349｜`Diagnosis` :41,83,105,134,155,181,205,233,254,278,309,332,351｜`Root Cause` :46,85,110,136,160,185,210,237,259,283,315,334,358｜`Fix` :52,87,115,138,162,188,214,239,263,290,317,336,360｜`Verification` :69,92,121,143,167,192,220,242,265,295,319,339,364。

### §3 DECISIONS 模板（Decision / Rejected / Reason / Consequence）+ 三者关系树 —— **PASS**
- 四小节**各 17 处**：`Decision` :50,67,84,102,120,136,154,171,189,208,227,245,262,282,301,321,340｜`Rejected` :52,69,86,104,122,138,156,173,191,210,229,247,264,284,303,323,342｜`Reason` :54,71,88,106,124,140,158,175,193,212,231,249,266,286,305,325,344｜`Consequence` :57,74,91,109,126,144,160,178,197,215,234,252,270,290,309,330,348。
- **三者关系树**（踩坑 → 怎么解决 → TROUBLESHOOTING ／ 学到了什么 → LESSONS ／ 导致什么长期决策 → DECISIONS）：**PASS** —— `DECISIONS.md:366`（`踩坑生命周期`）+ `PROJECT.md:191-193`（完整链条，注明来源 `standards-原文-2026-10-06.txt:215-248`）。

### §4 AGENTS MUST 6 条 + 闭环 —— **PASS**
- MUST 6 条逐条落地：`AGENTS.md:21` Read the relevant source files｜`:22` Identify existing architecture｜`:23` Search for existing implementations｜`:24` Explain the planned change｜`:25` Avoid unnecessary refactoring｜`:26` Run tests after modification。
- 闭环「踩坑 → Lessons → 发现会重复发生 → 升级为规则 → AGENTS.md」：`AGENTS.md:176`（规范依据小节明确写出闭环）+ `:146-156`（生命周期代码块）+ `:160`（收尾自问原文 "Review this task for reusable lessons…"）。

### §5 踩坑生命周期流程 —— **PASS**
`AGENTS.md:146-156`（完整流程块：Task → 执行 → 遇到问题 → 一次性/可复现 → TROUBLESHOOTING → LESSONS → 会不会再次发生？→ NO 完毕 / YES AGENTS.md）；`PROJECT.md:191-193` 同义落地。
**已按文档职责正确取舍**：`RESEARCH.md` / `CHANGELOG.md` **不含**生命周期小节 —— 二者职责为「外部研究资料」「做过哪些修改」，standards.txt 未要求；其余 8 份均含（或等效表述）。**判 PASS，非遗漏**。

### §6 FAILURES 模板（Task/Agent/Attempt/Failure/Cause/Fix/Lesson/Preventive Rule）—— **PASS**
`FAILURES.md` 八小节**各 20 处**（F-001 ~ F-020），逐条配对：`Task` :45,67,89,111,133,155,177,199,221,243,265,287,311,335,357,379,401,423,445,469｜`Agent` :47,69,91,113,135,157,179,201,223,245,267,289,313,337,359,381,403,425,447,471｜`Attempt` :49,71,93,115,137,159,181,203,225,247,269,291,315,339,361,383,405,427,449,473｜`Failure` :51,73,95,117,139,161,183,205,227,249,271,293,317,341,363,385,407,429,451,475｜`Cause` :53,75,97,119,141,163,185,207,229,251,273,295,319,343,365,387,409,431,453,477｜`Fix` :55,77,99,121,143,165,187,209,231,253,275,297,321,345,367,389,411,433,455,479｜`Lesson` :57,79,101,123,145,167,189,211,233,255,277,299,323,347,369,391,413,435,457,481｜`Preventive Rule` :59,81,103,125,147,169,191,213,235,257,279,301,325,349,371,393,415,437,459,483。

### 文末职责表 10 行（记录什么 / AI 什么时候读）—— **PASS**
逐字对齐（来源 `standards-原文-2026-10-06.txt:312-323`）：
- `AGENTS.md:133-144` 完整 10 行表（含两列）；`PROJECT.md:174-187` 完整 10 行表并注明来源 `:189`。
- 其余 8 份在各自「规范依据（standards.txt）」小节内引用自身那一行（抽样核实：`MEMORY.md:185`、`LESSONS.md:451`、`TROUBLESHOOTING.md:372`、`FAILURES.md:489`、`RESEARCH.md:157`、`CHANGELOG.md:156`、`TODO.md:156`、`DECISIONS.md:350`）。
- 10 行逐项对照：AGENTS=必须遵守的规则/每次任务 ✅｜PROJECT=项目是什么/每次进入项目 ✅｜MEMORY=长期稳定知识/需要时 ✅｜DECISIONS=为什么这么设计/修改架构时 ✅｜LESSONS=踩坑后得到的经验/相关任务时 ✅｜TROUBLESHOOTING=具体问题怎么排查/出故障时 ✅｜FAILURES=AI 以前失败过什么/Agent 复盘时 ✅｜TODO=下一步做什么/开始任务时 ✅｜RESEARCH=外部研究资料/Research 任务时 ✅｜CHANGELOG=做过哪些修改/版本回顾 ✅。

## 3. 复核项 2：T1 清单逐条核对（0 遗漏）—— **PASS**

清单总量：v1 **22 条**（S1–S7 + A-00~A-14）+ ADDENDUM **15 条**（A-15~A-28，A-24 含 3 子条）= **37 条**。

### 3.1 落地矩阵（ID 出现情况，实测）

| 条目 | 落地文档（ID 出现） | 落地文档（按内容核实） |
|---|---|---|
| A-00 | TODO.md | ✅ |
| A-01 | TODO.md, LESSONS.md, FAILURES.md, CHANGELOG.md | ✅（`TODO.md:139/151` 明写「已修 + 真机 PASS」） |
| A-02 | LESSONS.md, FAILURES.md, CHANGELOG.md | ✅ |
| A-03 | PROJECT.md, MEMORY.md | ✅（`PROJECT.md:26`、`MEMORY.md:27` 均带「已更正」） |
| A-04 | MEMORY.md | ✅ |
| A-05 | PROJECT.md, DECISIONS.md, TROUBLESHOOTING.md | ✅ |
| A-06 | PROJECT.md, RESEARCH.md | ✅ |
| A-07 | PROJECT.md, DECISIONS.md, LESSONS.md, RESEARCH.md | ✅ |
| A-08 | TODO.md, MEMORY.md, RESEARCH.md | ✅ |
| A-09 | PROJECT.md, TODO.md | ✅（`PROJECT.md:93` 写「实测 30,024 文件 / 42 顶层子目录」） |
| A-10 | PROJECT.md, DECISIONS.md | ✅（`PROJECT.md:195-197`） |
| A-11 | TODO.md | ✅ |
| A-12 | PROJECT.md, TODO.md | ✅（`PROJECT.md:106` 标「经用户确认保留，非文档，不删」） |
| A-13 | CHANGELOG.md | ✅ |
| A-14 | TODO.md, DECISIONS.md, RESEARCH.md, CHANGELOG.md | ✅ |
| A-15 | TODO.md, RESEARCH.md | ✅ |
| A-16 | TODO.md | ✅ |
| A-17 | PROJECT.md, TODO.md, DECISIONS.md, MEMORY.md, RESEARCH.md | ✅ |
| A-18 | DECISIONS.md, MEMORY.md, TROUBLESHOOTING.md, RESEARCH.md | ✅ |
| A-19 | DECISIONS.md, MEMORY.md | ✅ |
| A-20 | TODO.md, DECISIONS.md, LESSONS.md, FAILURES.md, RESEARCH.md | ✅ |
| A-21 | PROJECT.md, RESEARCH.md | ✅（`PROJECT.md:156` 已更正块） |
| A-22 | LESSONS.md, RESEARCH.md | ✅（`PROJECT.md:170` 已更正块） |
| A-23 | PROJECT.md, DECISIONS.md, LESSONS.md, TROUBLESHOOTING.md, RESEARCH.md, CHANGELOG.md | ✅（`PROJECT.md:148`） |
| A-24 | DECISIONS.md, MEMORY.md, TROUBLESHOOTING.md, RESEARCH.md | ✅ |
| A-25 | DECISIONS.md, MEMORY.md, TROUBLESHOOTING.md, FAILURES.md | ✅ |
| **A-26** | **无** | ⚪ **无需落地**（审计方法元条目，见 §3.2） |
| S1 | TODO.md, MEMORY.md | ✅（`MEMORY.md:25` 已更正块） |
| S2 | DECISIONS.md, TROUBLESHOOTING.md, RESEARCH.md | ✅（`MEMORY.md:23-24` 已更正块） |
| **S3** | **无 ID 引用** | ✅ **按内容已落地**（`PROJECT.md:100`「.workbuddy/memory/ 已降级为历史副本」） |
| **S4** | **无 ID 引用** | ✅ **按内容已落地**（`CHANGELOG.md:8`「表头曾停在 phase-68 / v1.0.6」） |
| S5 | TODO.md | ✅（`TODO.md:12`「无唯一外部阻塞」） |
| S6 | TODO.md | ✅ |
| S7 | TODO.md, CHANGELOG.md | ✅ |

### 3.2 判定说明（3 条易误判，已逐一澄清）

1. **A-26 无文档引用 = 正确**：A-26 是「v1 全部引用行号的亲验状态普查」，属**审计方法元条目**，不产生文档改写要求。
2. **S3 / S4 无 ID 引用 ≠ 遗漏**：二者内容已落地，只是 writers 未在文中标注 `S3`/`S4` 编号（编号标注非 SPEC 硬性要求）。实测证据：
   - **S3**：`PROJECT.md:100`（`.workbuddy/memory/ ← WorkBuddy 工具记忆；已降级为历史副本（banner 指向根 MEMORY.md）`）；`MEMORY.md:6`、`:117`。
   - **S4**：`CHANGELOG.md:8`（`（历史双源漂移：pipocket/docs/progress.md 表头曾停在 phase-68 / v1.0.6，见 LESSONS.md）`）；另 `TROUBLESHOOTING.md:225` 与 `LESSONS.md:389` 在别处引用了该漂移教训。
3. **过时值均已「以新值为主 + 旧值进已更正标注」**：实测 10 类过时表述，**无一以「当前事实」身份出现**（见 §4.2）。

**结论：37 条中 35 条已落地、A-26 无需落地；0 遗漏。**

## 4. 复核项 3：跨文档一致性抽查 —— **PASS**（12 项）

### 4.1 关键事实命中分布（一致性 = 同一事实在不同文档取同一值）

| # | 事实 | 命中文档数 | 抽查值 |
|---|---|---|---|
| F01 | 内嵌 pi **0.87.1** | 7 | PROJECT(4)/DECISIONS(1)/MEMORY(4)/TROUBLESHOOTING(1)/FAILURES(1)/RESEARCH(8)/CHANGELOG(2) |
| F02 | 仓库路径 `F:\workspace\pi-mobile\pipocket` | 2 | MEMORY(2)/TROUBLESHOOTING(1) |
| F03 | 最新 phase **phase-86** | 9 | 除 AGENTS.md 外全部命中（AGENTS 为规则层，不含 phase 事实，合理） |
| F04 | 交付 **v1.1.10** | 9 | 同上 |
| F05 | keystore 交付位置 `releases/pipocket-release.keystore` | 5 | AGENTS/DECISIONS/MEMORY/TROUBLESHOOTING/RESEARCH |
| F06 | 构建镜像 `pipocket-rel-build` | 5 | AGENTS(2)/DECISIONS(2)/MEMORY(4)/TROUBLESHOOTING(5)/RESEARCH(1) |
| F07 | **assetVersion 6** | 9 | 除 AGENTS.md 外全部命中 |
| F08 | 平板序列号 `02888C1205441540` | 3 | PROJECT/MEMORY/TROUBLESHOOTING |
| F09 | 手机序列号 `3B1647011PA00000` | 3 | PROJECT/MEMORY/TROUBLESHOOTING |
| F10 | 双包名 `com.pipocket.pipoc` | 4 | PROJECT(3)/MEMORY(3)/TROUBLESHOOTING(4)/CHANGELOG(1) |
| F11 | Node **26.4.0** | 4 | PROJECT(3)/DECISIONS(1)/MEMORY(2)/RESEARCH(4) |
| F12 | 工作区根**非 git 仓库** | 6 | AGENTS/PROJECT(6)/TODO(2)/DECISIONS(4)/MEMORY(4)/RESEARCH(1) |

### 4.2 反向检查：过时值是否被误当「当前事实」（10 类，逐条实测）

| # | 过时表述 | 是否以「当前」身份出现 | 证据 |
|---|---|---|---|
| C1 | 旧路径 `glm53flash` | ❌ 否 | 仅 `MEMORY.md:25` 的「已更正」块内（引旧值） |
| C2 | `minSdk 26` | ❌ 否 | `PROJECT.md:156` 已更正块 + `RESEARCH.md:111` 差异表（均标为「PRD 旧值」） |
| C3 | 单包名 `com.pipocket.pipocket` | ⚠️ **是（2 处，见 A-28）** | `TROUBLESHOOTING.md:312,322`；另 `PROJECT.md:26`/`MEMORY.md:27` 为已更正块、`CHANGELOG.md:85` 为历史陈述（正确） |
| C4 | pi `0.85.1` 作为当前 | ❌ 否 | `RESEARCH.md:134` 明标「实测发生在 0.85.1；当前资产 0.87.1」 |
| C5 | `assetVersion 5` 作为当前 | ❌ 否 | `PROJECT.md:148` 已更正块 + `RESEARCH.md:110` 差异表 |
| C6 | `versionName 1.0.0` | ❌ 否 | `PROJECT.md:26`/`MEMORY.md:27` 均标「已作废」 |
| C7 | 「待用户 key」作为当前阻塞 | ❌ 否 | `TODO.md:12` 明写「**无唯一外部阻塞**」 |
| C8 | ISSUE-072「未修」 | ❌ 否 | `TODO.md:139/151`（已修 PASS）、`FAILURES.md:38/462`（更正）、`LESSONS.md:391`（作教训引用） |
| C9 | 表头 phase-68 作当前 | ❌ 否 | `CHANGELOG.md:8` 明标「**曾**停在」 |
| C10 | OPPO「非目标机」 | ❌ 否 | `PROJECT.md:170` 已更正块、`LESSONS.md:448`、`RESEARCH.md:116` 均标为旧值 |

**⇒ 10 类中 9 类完全干净；仅 C3 有 2 处真过时（= ADDENDUM A-28）。**

## 5. 复核项 4：互链可达性 —— **PASS**

实测：扫描十文档全部 `](...)` 相对链接（排除 `http(s)`/`mailto`/纯锚点），逐一 `Test-Path`。

- **相对链接总数 272｜可达 272｜断链 0**。
- 抽样确认跨文档互链真实生效：`AGENTS.md:135-144` 互链 9 份文档、`PROJECT.md:174-187` 互链 9 份、`CHANGELOG.md:12-14` 互链 PROJECT/MEMORY/TODO + `archive/standards-原文-2026-10-06.txt`。
- 归档路径链接（`archive/standards-原文-2026-10-06.txt`）在 10 份文档中均可解析 —— **T1 A-17 的断链风险已消除**（工作区根确无 `standards.txt`，实测 `Test-Path` = False）。

## 6. 复核项 6：`pipocket/` 零改动 —— **PASS**

```
git -C pipocket status --porcelain   → 0 行（工作树干净）
git -C pipocket rev-parse HEAD       → 00c193259c19c32e5e98d5db7fc7e46689d1ad4d
```
- **PASS**：输出为空 ⇒ `pipocket/**` 零改动（SPEC §6 验收 6）。
- 附带实测（供 A-27 定案）：`git log --oneline 6718864..HEAD` → **4 个提交** `5aa077a` / `9539fde` / `e3466d5` / `00c1932`；`git show --stat 9539fde` → 含 `app/lib/engine_setup.dart | 59 ++++----` ⇒ **v1.1.10 构建后确有源码改动**。
- commit 哈希存在性（T1 遗留待验项，**本轮已由 Lead shell 实测 + 本会话复核**）：`4cbd072` ✅ commit、`db71e79` ✅ commit；`pipocket/.git/logs/HEAD` **115 行**（`TROUBLESHOOTING.md:340` 记 115 行，**一致**）。

## 7. 复核项 7：归档完整性 —— **PASS**

`archive/` 实测 5 项，**字节数与 Lead 报告逐一相等**：

| 文件 | 字节 | SHA-256（前 16） |
|---|---|---|
| `项目记忆-2026-09-20_2026-09-29.md` | **106,579** ✅ | `75F0C78C48F25FA3…` |
| `pi-安装与功能清单-2026-09-19.md` | **12,193** ✅ | `589A68E2323D7F67…` |
| `提示词包-v2-2026-09-19.md` | **7,357** ✅ | `D317B7668D3C6D57…` |
| `standards-原文-2026-10-06.txt` | 6,358 | **`9CDEA46E0795216EF30286E176E442EE6DB226A170AF6619B90C181DD1419D16`** |
| `README.md` | 5,369 | `BC02ACBCADC9D4AD…` |

- **根目录已无残留**：`项目记忆.md` / `pi-安装与功能清单.md` / `提示词包-v2-pi-agent安卓应用-精简版.md` / `standards.txt` 四项 `Test-Path` **全部 False**。
- **A1 修复复核 PASS**：归档 `standards-原文-2026-10-06.txt` 与**桌面原件** `C:\Users\12648\Desktop\standards.txt` 实测 **SHA-256 完全相同**（`9CDEA46E…419D16`，两侧均 6,358 B）⇒ 上次的 CRLF/LF 差异**确已修复**，**归档判据 = 逐字节哈希**这一纪律成立（建议进 LESSONS.md）。
- 根目录非十文档的遗留项仅 `ui-out.txt`（已由 `PROJECT.md:106` 标为「经用户确认保留，非文档，不删」）。
- `archive/README.md` 来源→去向映射：5 项全部登记（`README.md` 自身 + 4 项归档物）。

---

## 8. 需返工项（2 项，均非阻断）

### R-1 【中】A-27 —— 代码 HEAD `00c1932` 未落任何文档

- **位置**：十文档全量（`00c1932` 零命中）；建议落 `CHANGELOG.md` 顶部基线声明或 phase-86 段、`PROJECT.md` 基线行。
- **现况**：文档写「最新 phase = phase-86 / 交付 v1.1.10/122」——作为 **phase/交付基线正确**，但作为**代码 HEAD 不完整**（`6718864` 之后另有 4 个提交，HEAD = `00c1932`）。
- **应改成什么**（可直接套用）：
  > `代码 HEAD = 00c1932（2026-09-29 16:33:45 +0800）；phase-86 提交 6718864 之后另有 4 个提交：5aa077a / 9539fde / e3466d5 / 00c1932。最后交付产物 v1.1.10/122 构建于 9539fde 之前（9539fde 含 app/lib/engine_setup.dart 改动）⇒ HEAD 与交付产物存在已知差异，见 FAILURES.md F-020 与 TODO.md B9。`
- **owner**：**scribe-core（T2）**
- **不判 FAIL 的理由**：产物差异本身**已如实登记**（`FAILURES.md:39/467/476` F-020；`TODO.md:93` B9；`CHANGELOG.md:149`），未发现「沉默不报」；缺的只是 HEAD 哈希的显式落盘。

### R-2 【低】A-28 —— `TROUBLESHOOTING.md` T11 的 `dumpsys` 命令用 v1 单包名

- **位置**：`TROUBLESHOOTING.md:312`、`:322`
- **现况**：`dumpsys activity services com.pipocket.pipocket` —— v2 起为双 flavor `com.pipocket.pipoc` / `com.pipocket.pipog`，**照抄该命令在 v2 设备上查不到服务**（该文档定位是「照着 Runbook 排查」，命令须可直接执行）。
- **应改成什么**：
  > `dumpsys activity services com.pipocket.pipoc`（PiPoC）或 `com.pipocket.pipog`（PiPoG）—— v2 起为双 flavor 双包名；v1 时代的单包名 `com.pipocket.pipocket` 已不再交付（见 CHANGELOG.md:85）。
- **owner**：**scribe-runbooks（T3）**
- **注**：`CHANGELOG.md:85` 的单包名出现是历史陈述（「单包 … 不再交付」），**正确，勿改**。

## 9. 建议项（1 项，合规性）

### S-1 S3 / S4 缺 `> 已更正（2026-10-06）：…` 标注

- **位置**：S3（幽灵副本）与 S4（表头漂移）在十文档中**按内容已落地，但无「已更正」标注块**（其余 S1/S2/S5 及 A-03/A-05/A-21/A-22/A-23 等均有）。
- **现况**：`PROJECT.md:100`（S3 内容）、`CHANGELOG.md:8`（S4 内容）——**事实正确**，仅缺 SPEC §2 硬约束 4 要求的标注格式。
- **建议**：非阻断。若追求格式统一，可由 owner 补一行 `> 已更正（2026-10-06）：…`；**不建议为此重排文档**（会牵动行号）。
- **owner**：scribe-core（T2，`PROJECT.md`）/ scribe-runbooks（T3，`CHANGELOG.md`）——**由 Lead 拍板是否补**。

## 10. 复核方法说明（可复现）

| 复核项 | 手段 | 关键命令/工具 |
|---|---|---|
| 存在/字节/行数/UTF-8/BOM/规范依据小节 | PowerShell 逐文件 | `[System.IO.File]::ReadAllBytes` + `UTF8Encoding($false,$true)` 严格解码 + 正则计数 |
| §1–§6 模板落地 | 逐小节正则命中行号 | `^###\s*(问题|结果|…)` 等，输出全部行号 |
| T1 清单落地 | 27 个 ID 全量 × 10 文档矩阵 + 内容兜底检索 | 正则计数 + 二次按内容检索（S3/S4） |
| 一致性抽查 | 12 项事实正查 + 10 类过时值反查 | 多模式正则 + 命中行原文输出 |
| 互链可达 | 提取全部 `](...)` 后 `Test-Path` | 排除 `http(s)`/`mailto`/锚点 |
| git 状态/HEAD/提交链 | git 只读命令 | `status --porcelain`、`rev-parse HEAD`、`log --oneline 6718864..HEAD`、`show --stat` |
| 归档完整性 | 字节数 + SHA-256 双向比对 | `Get-FileHash -Algorithm SHA256`（归档 vs 桌面原件） |

**边界（如实）**：
1. 十文档的**正文内容**未逐行通读（实测合计 **2,762 行**）；复核以「模板小节 + 引用行号 + 一致性正则 + 互链」为骨架，**存在未被正则覆盖的语义矛盾的可能**。
2. `standards.txt` 的 §1–§6 覆盖判定基于**原文 336 行的完整阅读**，但「逐条覆盖」的粒度以模板小节为单位，非逐句。
3. 未运行任何构建/测试（T6 范围不含）；`dart analyze` 与 `run-logic-tests.ps1` 的 24/24 为文档记载值（`TROUBLESHOOTING.md:144`），**本轮未重跑**。
4. A-28 的「v2 设备上查不到服务」为**推理**（依据包名事实），未在真机执行 `dumpsys` 验证。

---

## 11. 复核结论

**✅ 可交付**。十文档体系在**结构、模板覆盖、T1 落地、跨文档一致性、互链、归档、pipocket 零改动**七个维度全部 PASS；standards.txt §1–§6 + 职责表逐条覆盖 PASS；T1 清单 37 条 0 遗漏。

**待办（建议，非阻断）**：R-1（A-27，scribe-core）、R-2（A-28，scribe-runbooks）、S-1（S3/S4 标注，由 Lead 拍板）。

**风险提示**：`FAILURES.md` 499/500 行，再增 2 行即越限，请 owner 后续采用索引化写法。
> ⚠️ **口径更正（2026-10-06，见 §12.2）**：`FAILURES.md` 权威行数 = **498**（非 499）。499 是「按 `\n` split 后末尾空串多算 1」的口径假象；**本节表格保留原记录以存真**，以 §12.2 为准。

---

## 12. 返工后收口复核（2026-10-06）

> 触发：T6 提的 R-1 / R-2 / S-1 **已全部落地** ⇒ 被复核文档在 T6 之后又变了 **4 份**（`PROJECT.md` 205→216、`CHANGELOG.md` 160→183、`TROUBLESHOOTING.md` 382→381、`LESSONS.md` 462→498）。
> 依据「验证过的产物改动后必须再验证」纪律，本节**只针对这 4 份**做聚焦复核（未重跑全量七维）。**前文结论保持不变，本节为追加，不回改前文。**

# ✅ **收口 PASS**（0 项需返工；2 项计数分歧已定案）

### 12.1 ⚠️ 最高优先：LESSONS.md 索引表「合并同源行」是否丢内容 —— **PASS，一条没丢**

owner 为守 ≤500 行，合并了 4 组同源索引行。**独立逐条核实**：索引表 14 行（`:23-36`），其中 4 行为合并行，被合并的 **9 条 Lesson 在正文中均存在完整五节实体**：

| 合并索引行 | 覆盖 Lesson | 正文实体（标题行） | 五节完整性 |
|---|---|---|---|
| `:24` `\| L2 / L3 \|` | L2、L3 | `:69` `## L2 解析用户输入要保守优先…`、`:91` `## L3 写测试要先让测试失败` | ✅ 各 5 节 |
| `:26` `\| L5 / L6 \|` | L5、L6 | `:134` `## L5 验收不能看模型自己的话`、`:157` `## L6 「某功能一直没用过」是最危险的状态` | ✅ 各 5 节 |
| `:29` `\| L9–L11 \|` | L9、L10、L11 | `:227` `## L9 点按坐标一律从 uiautomator 取…`、`:248` `## L10 每次点击前必须重新 dump`、`:268` `## L11 uiautomator 看不到全部文本…` | ✅ 各 5 节 |
| `:32` `\| L14 / L15 \|` | L14、L15 | `:333` `## L14 构建必须前台跑…`、`:358` `## L15 「交付物是否追平代码」不必重打验证` | ✅ 各 5 节 |

- **正文 `## L*` 标题实测 19 条**：L1–L17（`:40,69,91,111,134,157,177,204,227,248,268,289,310,333,358,380,411`）+ L22（`:436`）+ L23（`:454`）。
- **五节小节名实测各 21 处**（`### 问题`/`### 结果`/`### 原因`/`### Lesson`/`### 以后`）—— 其中 **19 处对应 19 条正文 Lesson**（19×5 = **95**），另 2 处见 12.2。
- **L18–L21 不在正文、也不在索引表**，而在 `:476` 「## 候补 Lesson（素材已备，暂不展开）」区（`:478`/`:480`/`:482`/`:484`）—— 该区**按设计只有单行摘要 + 来源，无五节**，故不计入 95。**这是有意的素材储备，不是遗漏**。
- **⇒ 结论：索引表压缩为「一句话索引」，被合并的 9 条 Lesson 实体内容 100% 仍在正文，owner「内容一条没丢」的声明成立。**

### 12.2 计数分歧定案 —— **PASS（含对前文 §1 的 1 处修正）**

**（1）`FAILURES.md` 行数：权威值 = 498（Lead 对，我前文的 499 是口径假象）**

三种方法实测（同一次运行）：

| 方法 | 结果 | 说明 |
|---|---|---|
| `[regex]::Matches($text,"`n").Count`（**换行符数**） | **498** | 文件有 498 个换行符 |
| `(Get-Content).Count`（**Lead 的方法**） | **498** | 逐行读取，**不把末尾空串算一行** |
| `($text -split "`n").Count`（**我前文的方法**） | 499 | 末尾换行后产生 1 个空串元素 ⇒ **多算 1** |

- 实测 `末尾有换行 = True`（末字节 = `0x0A`）⇒ **差异根因确认 = 末尾换行**。
- **权威值 = 498 行**；前文 §1 表中 `FAILURES.md` 的 **499 应读作 498**（`≤500 行` 判定**仍为 PASS**，且距上限余量由 1 行修正为 **2 行**）。
- **未改动该文件**（只读复核）。

**（2）`LESSONS.md` = 498 行，未越限、结构完整 —— PASS**

- `LF=498 / Get-Content=498`，**≤500 PASS**（余量 2 行）。
- 结构完整性：**19 条正文 Lesson × 五节 = 95 处**；实测五节小节名各 **21 处** = 95 + **另有 2 处位于文件头「怎么用这份文件」节的模板说明**（`:15` 以行内代码列出五个小节名）。**这 2 处属说明文字，不是 Lesson 实体，结构判定不受影响**。
- ⚠️ **提示（非 FAIL）**：`LESSONS.md` 498 与 `FAILURES.md` 498 **均距 500 上限仅 2 行**，后续新增必须改用「索引 + 指针」或拆续篇（前文 §1 风险提示由 1 份扩为 2 份）。

### 12.3 R-1 完整性复核（HEAD 声明）—— **PASS**

- `PROJECT.md:25-28`：`代码基线 = HEAD \`00c1932\`` + 4 个后续提交 `5aa077a` / `9539fde` / `e3466d5` / `00c1932` + `v1.1.10 构建于 9539fde 之前，9539fde 含 app/lib/engine_setup.dart 改动` + 指针（`CHANGELOG.md`「代码基线」节、`FAILURES.md` F-020）。
- `CHANGELOG.md:24` 新增 `## 代码基线（代码 HEAD ≠ 交付产物，必读）` 整节：`:26` 完整哈希 `00c193259c19c32e5e98d5db7fc7e46689d1ad4d`；`:27` 4 个后续提交；`:30-31` `9539fde` 含 `engine_setup.dart`、`git show --stat 9539fde` 实测 `59 ++++----`；`:37` 明确**双基线口径**（「引用『代码到哪了』必须用 HEAD」）。
- **独立重跑比对（本会话实测，非引用 Lead）**：`git rev-parse HEAD` → `00c193259c19c32e5e98d5db7fc7e46689d1ad4d` ✅；`git log --oneline 6718864..HEAD` → **恰好 4 行**（`00c1932`/`e3466d5`/`9539fde`/`5aa077a`）✅；`git status --porcelain` → **0 行** ✅。
- **新矛盾检查（重点）**：全量扫描十文档 `当前基线|代码基线` —— 命中项中 `PROJECT.md:25`、`CHANGELOG.md:24/37` 为**新增的正确口径**；其余命中（`PROJECT.md:153`、`DECISIONS.md:217`、`LESSONS.md:221`、`TROUBLESHOOTING.md:144`）**均为「测试基线 24/24」**，与「代码基线」语义无关。**⇒ 未产生「当前基线 = phase-86」与 HEAD 混用且未标口径的新矛盾。**

### 12.4 R-2 改干净复核（包名）—— **PASS**

- `TROUBLESHOOTING.md:312`：`dumpsys activity services com.pipocket.pipoc（PiPoC）或 com.pipocket.pipog（PiPoG）看 isForeground —— v2 起为双 flavor 双包名；v1 时代的单包名 com.pipocket.pipocket **已不再交付**`。
- `TROUBLESHOOTING.md:322`：同样改为双包名 + 「单包名已不再交付」否定式说明。
- **全文 `dumpsys` 扫描**：仅 `:312`/`:322` 两处，**均已为可直接执行的双包名命令**；该文件内旧单包名**仅出现在否定式历史说明**，**无一处作为可执行命令**。
- **十文档全量 `com.pipocket.pipocket` 扫描（5 处，全部合规）**：`PROJECT.md:32`（已更正块）、`MEMORY.md:27`（已更正块）、`TROUBLESHOOTING.md:312`/`:322`（否定式说明）、`CHANGELOG.md:109`（历史陈述「单包 … 不再交付」）。
- **`CHANGELOG.md` 历史陈述未被误改** ✅：原文位于 **`:109`**（T6 时报告为 `:85`，因新增「代码基线」节而**行号顺延**，**内容逐字未变**：`- 单包 com.pipocket.pipocket 不再交付（同名覆盖升级不成立、数据不迁移）。`）。

### 12.5 S-1 落地复核（S3 / S4 已更正块）—— **PASS**

- **S3**：`PROJECT.md:117` `> 已更正（2026-10-06）：原记录「.workbuddy\memory\项目记忆.md 是同内容副本，可忽略/删除」…` ✅
- **S4**：`CHANGELOG.md:10` `> 已更正（2026-10-06）：原记录「pipocket/docs/progress.md 当前代码基线 = phase-84（2026-09-28）/ …` ✅（另 `:8` 保留「曾停在 phase-68 / v1.0.6」的历史表述）
- `PROJECT.md` 现共 **6 处**已更正块（`:32`/`:117`/`:160`/`:164`/`:168`/`:182`），标注格式与 SPEC §2 硬约束 4 一致。

### 12.6 顺带独立复跑（引用 Lead 数据前先自验）—— **一致**

| 项 | Lead sweep | 本节独立复跑 | 一致？ |
|---|---|---|---|
| 十文档 UTF-8 / 无 BOM / ≤500 行 / 含规范依据节 | 全通过 | **全通过**（10/10） | ✅ |
| 相对链接总数 / 断链 | 281 / 0 | **281 / 0** | ✅ |
| `pipocket git status --porcelain` | 0 行 | **0 行** | ✅ |
| `archive/` 项数 + standards 原文 SHA-256 | 5 项 / 与桌面原件相同 | **5 项** / `9CDEA46E…419D16` 两侧相同 | ✅ |
| 根目录 4 项旧文件 | 均不存在 | **均不存在** | ✅ |

**权威行数（= 换行符数 / `Get-Content` 口径，本节统一采用）**：`AGENTS.md` 178｜`PROJECT.md` **216**｜`TODO.md` 158｜`DECISIONS.md` 368｜`MEMORY.md` 190｜`LESSONS.md` **498**｜`TROUBLESHOOTING.md` **381**｜`FAILURES.md` **498**｜`RESEARCH.md` 157｜`CHANGELOG.md` **183**。
> 说明：Lead 报告的 205/160/382/462 是 **T6 时点**值（变更前），与上表不矛盾。另：`AGENTS.md` 由 T6 时 177 → 现 **178**（Lead 在 §5.3 增补 L22/L23 两条永久规则所致，属 T6 后第 5 份变更文档；**其链接与结构已一并复核通过**）。

### 12.7 本节边界（如实）

1. 未重跑 T6 全量七维（按指令聚焦 4 份）；`DECISIONS.md` / `TODO.md` / `MEMORY.md` / `FAILURES.md` / `RESEARCH.md` 在 T6 后未变更（行数除口径修正外与 T6 一致），故其 T6 结论继续有效。
2. `LESSONS.md` 的 19 条正文 Lesson **未逐字比对 T6 前内容**（T6 前为 462 行 / 17 条）；本节以「索引合并行 → 正文实体存在性 + 五节完整性 + 计数」为核实手段，**足以证伪「内容丢失」，但不排除个别句子被改写**。
3. `FAILURES.md` 权威行数 498 系**本节首次定案**；前文 §1 的 499 为口径假象（已在 §12.2 更正，**未回改前文表格**，以保持 T6 原始记录可追溯）。

### 12.8 收口结论

# ✅ **收口 PASS** —— 0 项需返工

- R-1 / R-2 / S-1 **三项全部落地且经独立复核通过**；未产生新矛盾。
- **计数分歧已定案**：`FAILURES.md` = **498**（非 499，末尾换行口径差）；`LESSONS.md` = **498**，未越限、结构完整（19×5 = 95 处 + 2 处说明文字）。
- **唯一提示（非返工）**：`LESSONS.md` 与 `FAILURES.md` **均距 500 行上限仅 2 行**，后续新增请采用「索引 + 指针」或拆续篇。
- **纪律声明**：本节全程只读复核，**未修改任何被复核文档**；`pipocket/**` 只读；未删文件；写盘仅本文件（追加）。

---

## 13. 结构整理后的引用更新（2026-10-06）

> 触发：用户追加要求「所有文件和文件夹也要按 standards 结构整理」⇒ 工作区根发生 **4 处移动**，`_scratch/` 计数口径随之变化，`PROJECT.md` / `MEMORY.md` / `TODO.md` / `archive/README.md` 四份再次变更。
> 依据「验证过的产物改动后必须再验证」纪律，本节聚焦复核结构整理引入的新变更。**前文（含 §3 原表）保持不回改，以存 T6 原始记录。**

# ✅ **收口 PASS** —— 0 项需返工

### 13.1 §3 表中 A-09 行的行号与数字更新（**不回改 §3，在此更正**）

- **§3 原表 `VERIFY-FINAL.md:97`** 记：`| A-09 | PROJECT.md, TODO.md | ✅（PROJECT.md:93 写「实测 30,024 文件 / 42 顶层子目录」） |`
- **现状**：`PROJECT.md` 该行已**下移至 `:104`**，且内容已更新为 **30,029 文件 / ≈2.1GB**：

  | 项 | §3 原记录（T6 时点） | 现状（2026-10-06 复测） |
  |---|---|---|
  | `PROJECT.md` 行号 | `:93` | **`:104`** |
  | 值 | 30,024 文件 / 42 顶层子目录 | **30,029 文件 / 49 顶层子目录 / ≈2.07 GB** |

  `PROJECT.md:104` 原文：`├── _scratch/  ← 一次性证据区（30,029 文件 / ≈2.1GB）；只增不删；README.md 是目录地图`
- **`TODO.md` 同步更新 ✅**：`:124`（D1 行）写 `_scratch/ 实有 **30,029 个文件 / 49 个顶层子目录 / ≈2.07 GB**（2026-10-06 实测；该数随证据新增而**递增**，十文档引用宜写「3 万余」而非硬编码）`；`:129` 已更正块记「原记录 1865 → 现 30,029 文件 / 49 顶层子目录（阶段 0 为 30,024，本会话新增 5 份 `standards-reorg/` 证据后递增）」。
- **⇒ §3 的 A-09 落地判定仍然成立**：A-09 要求的是「`_scratch/` 计数被如实登记」，内容**确已落地**（`PROJECT.md` + `TODO.md`），**仅行号与数字随时点推移** ⇒ 判定 **PASS 不变**。
- **口径更正已登记**：`VERIFY-STALE-ADDENDUM.md` **A-29**（含 Lead 主动登记的失误：A-09 的「42」并非实测值，实测为 **49**；「30,024」是阶段 0 时点值）。**v1 冻结不回改**，引用 A-09 一律以 A-29 为准。

### 13.2 `_scratch/` 计数：auditor 独立复测 —— **与 Lead 逐位一致**

| 指标 | Lead 复测 | auditor 独立复测 | 一致？ |
|---|---|---|---|
| files | 30,029 | **30,029** | ✅ |
| topLevelDirs | 49 | **49** | ✅ |
| totalBytes | 2,219,687,314 (≈2.07 GB) | **2,219,687,314 (2.07 GB)** | ✅ |

- **对账**：30,024（阶段 0 时点）+ 5（本会话新增 `standards-reorg/` 证据）= **30,029** ✅ 与实测吻合。
- ⚠️ **一处口径提示（不影响结论，供 Lead 知悉）**：`_scratch/standards-reorg/` 内现有 **8 个 `.md`**（`00-SPEC.md` / `notes-audit.md` / `notes-scribe-core.md` / `notes-scribe-plan.md` / `notes-scribe-runbooks.md` / `VERIFY-STALE.md` / `VERIFY-STALE-ADDENDUM.md` / `VERIFY-FINAL.md`），而「+5」只点名了其中 5 份（auditor 3 份 + scribe-core 1 份 + scribe-plan 1 份）。
  ⇒ 若另 3 份（`00-SPEC.md`、`notes-scribe-runbooks.md`、`notes-scribe-plan.md` 之外的口径）中**有在阶段 0 计数之后才创建的**，则「+5」应为「+8」、基线应为 30,021。
  **因阶段 0 基线 30,024 由 Lead 实测、auditor 无法回溯复核该时点快照** ⇒ 此项标 `[待核实]`；**但无论归属如何，最终值 30,029 已双人独立复测一致，结论不受影响**。
- **口径建议（已与 A-29 一致）**：十文档引用 `_scratch/` **宜写「3 万余个文件」而非硬编码**，避免每次证据新增都要回头改数字。

### 13.3 复核①：4 处移动后旧路径是否仍作为「当前状态」出现 —— **PASS**

auditor 独立实测（逐项与 Lead 报告**逐位一致**）：

| 原路径 | 新路径 | 实测 | 旧路径 Test-Path |
|---|---|---|---|
| `archify-out/` | `docs/architecture/` | DIR 4 文件 / **1,648,523 B** | **False** ✅ |
| `.qoder-credits/` | `.tools/qoder-credits/` | DIR 17 文件 / **2,307,592 B** | **False** ✅ |
| `ui-out.txt` | `archive/ui-out-2026-09-20.txt` | FILE **6,578 B** | **False** ✅ |
| `node_modules/`（孤儿） | `archive/node_modules-orphan-2026-10-06/` | DIR 1 文件 / **62 B** | **False** ✅ |

**旧路径在十文档中的出现性质逐处判读 —— 全部为历史性引用，无一处当「当前状态」**：

| 文档:行 | 原文片段 | 性质 |
|---|---|---|
| `PROJECT.md:101` | `└── architecture/ ← 架构图产物（原 archify-out/，2 HTML + 2 JSON，≈1.6MB）` | ✅ 历史性（「原」） |
| `PROJECT.md:103` | `└── qoder-credits/ ← 原 .qoder-credits/（17 文件，≈2.2MB）` | ✅ 历史性（「原」） |
| `PROJECT.md:142-147` | `> 已办（2026-10-06，结构整理批次 B2）：… → …（映射 A5/A6）；旧位置 Test-Path 全部 False` | ✅ 变更说明 |
| `MEMORY.md:155-158` | `已归位（批次 B2，用户拍板「移入 archive/，不删」）：archify-out/ → docs/architecture/…` | ✅ 变更说明 |
| `TODO.md:116-118` | `D2 ✅ 已移入…`／`D3 ✅ 已归位…`／`D4 ✅ 工具目录归属…` | ✅ 已完成项 |

⇒ **无 FAIL**。（`PROJECT.md` §4 目录树 `:94-114` 已是**新结构**：`docs/architecture/`、`.tools/qoder-credits/`、`archive/`、`_scratch/`、`pipocket/`。）

### 13.4 复核②：`PROJECT.md` / `MEMORY.md` / `TODO.md` 三份互相一致 —— **PASS**

同一事实同一值，逐项交叉核对：

| 事实 | PROJECT.md | MEMORY.md | TODO.md | archive/README.md | 一致？ |
|---|---|---|---|---|---|
| `docs/architecture/` 4 文件 / 1,648,523 B | `:101`, `:146` | `:156` | `:118` | — | ✅ |
| `.tools/qoder-credits/` 17 文件 / 2,307,592 B | `:103`, `:147` | `:156` | `:118` | — | ✅ |
| `ui-out.txt` → 6,578 B | `:144` | `:157` | `:117`, `:127` | `:18`, `:48` | ✅ |
| 孤儿 `node_modules/` 1 文件 / 62 B | `:145` | `:158` | `:116` | `:19`, `:48` | ✅ |
| `archive/README.md` 为映射权威源 | `:117`, `:138`, `:148` | `:159` | `:116-118` | 自身 | ✅ |
| `_scratch/` 30,029 | `:104` | —（未列计数） | `:124`, `:129` | — | ✅ |

- **旧值残留检查**：全量扫十文档 `30,024|42 顶层|42 个顶层` —— **仅 1 处命中**：`TODO.md:129` 的**已更正块**（「阶段 0 为 30,024」），属**历史值标注，正确**。**无一处把 30,024/42 当当前值。** ✅
- `archive/README.md` 批次 B2 登记完整：`:6`（B1/B2 批次声明）、`:18-19`（A5/A6 映射）、`:48`（A5–A6 守恒 PASS）、`:49`（根目录无残留）、`:50`（映射无丢失，archive 共 7 项全部登记）。**archive/ 实测 7 项**（README + standards 原文 + A2/A3/A4 + A5 + A6）✅。

### 13.5 复核③：`DECISIONS.md:263` 的 `node_modules` 未被误改 —— **PASS**

- `DECISIONS.md:263` 原文（**逐字未变**）：
  `把 **npm 11.19.0 整棵目录**（含自带 node_modules）打进引擎资产 app/assets/engine/npm.tgz（3,389,735 B，全程离线），assetVersion **5 → 6**；并在**入口文件存在时**注入 npmCommand = [<nativeLibraryDir>/libnode.so, <support>/npm/bin/npm-cli.js]。`
- **全文 `node_modules` 扫描：`DECISIONS.md` 仅此 1 处**，且语义为 **npm 包内部目录**（随 npm 打进 `npm.tgz`），**与「根目录孤儿 `node_modules/`」是完全不同的对象** ⇒ **未被误改、也不应被改** ✅。
- 十文档中其余 `node_modules` 命中均属新事实登记：`PROJECT.md:142`/`:145`、`MEMORY.md:158`、`TODO.md:116`（孤儿目录 → `archive/node_modules-orphan-2026-10-06/`）—— 二者语义清晰可辨，**不构成矛盾**。

### 13.6 复核④：互链仍 0 断链 —— **PASS**

- **十文档 + `archive/README.md` + `_scratch/README.md` 合并扫描：相对链接 305 条，断链 0**（T6 时 272 条 → §12 时 281 条 → 现 **305 条**，新增均来自结构整理的映射与目录树引用）。
- 归档与 `_scratch/README.md` 链接全部可达。

### 13.7 最终结构快照（权威行数 = LF / `Get-Content` 口径）

| 文档 | 字节 | 行数 | UTF-8 | 规范依据节 | ≤500 |
|---|---|---|---|---|---|
| AGENTS.md | 11,254 | 178 | OK | Y | ✅ |
| **PROJECT.md** | 18,639 | **229** | OK | Y | ✅ |
| **TODO.md** | 26,265 | **167** | OK | Y | ✅ |
| DECISIONS.md | 29,539 | 368 | OK | Y | ✅ |
| **MEMORY.md** | 16,138 | **197** | OK | Y | ✅ |
| LESSONS.md | 27,302 | **498** | OK | Y | ✅ |
| TROUBLESHOOTING.md | 36,954 | 381 | OK | Y | ✅ |
| FAILURES.md | 34,409 | **498** | OK | Y | ✅ |
| RESEARCH.md | 25,452 | 157 | OK | Y | ✅ |
| CHANGELOG.md | 15,380 | 183 | OK | Y | ✅ |

- 十文档**全部 UTF-8 有效、无 BOM、≤500 行、含「规范依据（standards.txt）」节** ✅。
- `pipocket git status --porcelain` = **0 行** ✅。
- ⚠️ **上限提示（非返工，同 §12.2）**：`LESSONS.md` 498 与 `FAILURES.md` 498 **均距 500 仅 2 行** —— 结构整理后 `PROJECT.md`（229）/`MEMORY.md`（197）/`TODO.md`（167）尚有余量，但**后续新增仍请优先用「索引 + 指针」**。

### 13.8 本节边界（如实）

1. 未重跑 T6 全量七维；`DECISIONS.md`（368）/`LESSONS.md`（498）/`FAILURES.md`（498）/`RESEARCH.md`（157）/`CHANGELOG.md`（183）/`AGENTS.md`（178）/`TROUBLESHOOTING.md`（381）**在结构整理中未变更**（行数与 §12 一致），其结论继续有效。
2. **`_scratch/` 的 30,024 阶段 0 基线无法回溯复核**（该时点快照已不可得）⇒ 「+5 vs +8」归属标 `[待核实]`（见 13.2）；**最终值 30,029 已双人独立复测一致**。
3. 4 处移动的**字节/文件数守恒**系 auditor 只测「移动后」值并与 Lead 报告的「移动前」值比对一致，**未持有移动前快照独立验证守恒**（Lead 已实测守恒并在 `archive/README.md:48` 登记）。
4. 本节全程**只读复核**，未修改任何被复核文档；`pipocket/**` 只读；未删文件；写盘仅本文件（追加）与 `VERIFY-STALE-ADDENDUM.md`（新增 A-29/A-30）。
5. ⚠️ **时序提示（已复核为稳定，非返工）**：本节复核进行中，`TODO.md` 于 **12:26:32** 又被 scribe-plan 写入一次（**晚于本轮复核起点 12:25:35**）——字节数由 25,973 → **26,265 B**，**行数仍 167**。
   ⇒ auditor 已**等待 20 秒后复检**：mtime 未再变化、行数仍 167，且**本节的 4 项关键取值全部复检通过**（`:116` 62 B、`:118` 1,648,523/2,307,592、`:124` 30,029/49/≈2.07 GB、`:129` 已更正块）；互链复检 **304 条 / 断链 0**（不含 `_scratch/README.md`）。
   ⇒ **本节结论对 `TODO.md` 的当前版本成立**；§13.7 表的 `TODO.md` 字节数已按复检值更正为 **26,265**。
   **残余风险（如实）**：若 scribe-plan 在此之后再写 `TODO.md`，则本节关于该文件的判定需重新确认；`PROJECT.md`（12:21:15）/`MEMORY.md`（12:21:42）**均早于复核起点，判定稳固**。

### 13.9 收口结论

# ✅ **收口 PASS** —— 0 项需返工

- **4 处移动**：旧路径**无一处**作为「当前状态」出现（全部历史性引用）✅；新路径字节/文件数**与 Lead 报告逐位一致** ✅。
- **三份文档互相一致** ✅（同一事实同一值，交叉 6 项全对；旧值 30,024/42 仅存于已更正块，属正确历史标注）。
- **`DECISIONS.md:263` 未被误改** ✅（npm 内部 `node_modules`，与孤儿目录无关）。
- **互链 305 条、断链 0** ✅；十文档 UTF-8/无 BOM/≤500/规范依据节 **10/10** ✅；`pipocket` 零改动 ✅。
- **§3 的 A-09 落地判定仍成立**（内容已落地，仅行号 `:93`→`:104`、数字 30,024/42→30,029/49 随时点推移）；口径更正已落 `VERIFY-STALE-ADDENDUM.md` **A-29**。
- **唯一 `[待核实]`**：`_scratch/` 阶段 0 基线 30,024 的「+5 vs +8」归属（不影响最终值）。

---

## 14. 精简后复核（2026-10-06）

> 触发：用户新要求「按 standards 文风**大幅精简**各个文档内容」。三位写作者已完成，**精简前全文快照**在 `archive/docs-full-2026-10-06/`（10 份）。
> **基线核验**：快照 10 份的字节/行数与 §13 记录**逐位一致**（`AGENTS 178 / PROJECT 229 / MEMORY 197 / DECISIONS 368 / LESSONS 498 / TS 381 / FAILURES 498 / TODO 167 / RESEARCH 157 / CHANGELOG 183`）⇒ **快照是可信比对基准** ✅。
> 本节**只读复核**，不回改前文。

### 14.0 ⚠️ 先说结论口径（一处必须澄清的分歧）

**必查项 1–6 全部 PASS**，但**「每份 ±15%」这一条判据，十份全部不满足** —— 实测压缩比 **56.2% ~ 80.9%**，合计 **66.6%**（2856 → 1903）。

| 文档 | 原 | 现 | 比例 | ±15% 内？ |
|---|---|---|---|---|
| AGENTS.md | 178 | 144 | **80.9%** | ❌（差 4.1pp） |
| PROJECT.md | 229 | 157 | 68.6% | ❌ |
| MEMORY.md | 197 | 148 | 75.1% | ❌ |
| DECISIONS.md | 368 | 240 | 65.2% | ❌ |
| LESSONS.md | 498 | 280 | **56.2%** | ❌ |
| TROUBLESHOOTING.md | 381 | 253 | 66.4% | ❌ |
| FAILURES.md | 498 | 306 | 61.4% | ❌ |
| TODO.md | 167 | 126 | 75.4% | ❌ |
| RESEARCH.md | 157 | 113 | 72.0% | ❌ |
| CHANGELOG.md | 183 | 136 | 74.3% | ❌ |
| **合计** | **2856** | **1903** | **66.6%** | — |

**判定说明（重要，避免误读为 FAIL）**：
- 用户拍板的**绑定约束是「保留全部条目 + standards 短句文风」**，`~1800（63%）` 只是**估算**。实测 **1903** 已非常接近该估算，**合计维度不构成缺陷**。
- 但 Lead 给出的「**每份 ±15%**」是**另一条更严的判据**，而它**被十份全部突破**（LESSONS 仅 56.2%）。⇒ 这不是「内容丢失」（14.1–14.6 证明条目与事实零丢失），而是**该判据与「保留全部条目」不可同时满足**：条目数固定（19/13/20/17…）+ 每条模板五/八节固定 ⇒ 行数下限被结构锁死，压到 85% 以内必然要砍条目或砍小节名。
- **auditor 判定**：**按用户绑定约束判 PASS**；**「±15%」判为「判据不可满足 / 需 Lead 重新定标」**，**不计入返工项**。**若 Lead 仍要求每份 ≥85%，则唯一可行路径是砍条目或砍模板小节 —— 二者都与用户「保留全部条目」冲突，需用户重新拍板。**

### 14.1 必查项 1：条目数守恒 —— **PASS（100%）**

| 文档 | 应有 | 实测 | 结论 |
|---|---|---|---|
| LESSONS 正文条目（`^## L\d+`） | 19 | **19** | ✅ |
| TROUBLESHOOTING 正文条目（`^## T\d+`） | 13 | **13** | ✅ |
| FAILURES 条目（`^## F-\d+`） | 20 | **20** | ✅ |
| DECISIONS 条目（`^\d{4}-\d{2}-\d{2}`） | 17 | **17** | ✅ |

**TODO.md ID 覆盖（逐 ID 精确匹配，非行匹配）**：

| 组 | 应有 | 缺失 |
|---|---|---|
| A1–A10 | 10 | **0** ✅ |
| B1–B9 | 9 | **0** ✅ |
| C1–C6 | 6 | **0** ✅ |
| D1–D5 | 5 | **0** ✅ |
| E1–E6 | 6 | **0** ✅ |
| N1–N11 | 11 | **0** ✅ |

**RESEARCH.md ID 覆盖**：R1–R10 **10/10** ✅｜D1–D8 **8/8** ✅｜M1–M5 **5/5** ✅｜U1–U8 **8/8** ✅；**方案索引** = `:99` `## 5. 外部方案索引（采纳 / 否决）` ✅（五节结构完整：`:7` 已核实 / `:69` 差异 / `:80` 易误读 / `:88` 未核实 / `:99` 方案索引）。

### 14.2 必查项 2：模板小节名逐字且数量匹配 —— **PASS（100%）**

| 文档 | 小节名（逐字取自 standards.txt） | 实测数 | 应有 |
|---|---|---|---|
| LESSONS.md | `### 问题` / `### 结果` / `### 原因` / `### Lesson` / `### 以后` | **19 / 19 / 19 / 19 / 19** | 各 19 ✅ |
| TROUBLESHOOTING.md | `### Symptoms` / `### Diagnosis` / `### Root Cause` / `### Fix` / `### Verification` | **13 / 13 / 13 / 13 / 13** | 各 13 ✅ |
| FAILURES.md | `### Task` / `### Agent` / `### Attempt` / `### Failure` / `### Cause` / `### Fix` / `### Lesson` / `### Preventive Rule` | **20 × 8 全 20** | 各 20 ✅ |
| DECISIONS.md | `### Decision` / `### Rejected` / `### Reason` / `### Consequence` | **17 / 17 / 17 / 17** | 各 17 ✅ |

- **`Verification 13/13` ✅**（Lead 点名的「立身之本」）—— 精简未吞掉任何一条验证节。

### 14.3 必查项 3：内容保全（对照快照做集合差异分析）—— **PASS（含 2 项如实登记）**

方法：从**快照**客观抽取事实**唯一值集合**，与精简版求差集（非计数比对，避免「去重被误判为丢失」）。

| 事实类 | 快照唯一值 | 精简后唯一值 | **丢失** |
|---|---|---|---|
| ISSUE 编号 | 48 | 48 | **0** ✅ |
| 包名（`com.pipocket.*`） | 2 | 2 | **0** ✅ |
| serial | 2 | 2 | **0** ✅ |
| 版本号（`v1.1.x`） | 13 | 13 | **0** ✅ |
| commit 哈希（7 位） | 51 | 49 | **2** ⚠️ |
| 体积数字（`NNN,NNN,NNN`） | 13 | 9 | **7** ⚠️ |

**⚠️ 丢失项逐条定案**：

1. **2 个 commit 哈希**：`47ed993`（phase-79）、`56a61a0`（phase-58）—— 快照中**仅作为 `FAILURES.md` F-013 / F-016 的来源行内引注**出现（`FAILURES.md:327`、`:395`）。
   - **两哈希真实存在且仍可查**：`git cat-file -t` 均 → `commit`；`git log -1` → `47ed993 phase-79: 平板端 ISSUE-056 尾项补验…（v1.1.3）`、`56a61a0 phase-58: ISSUE-056 根因修复…`。
   - **判定**：**非事实丢失**，是**来源引注被精简掉**（同条目仍保留 `phase-79` / `phase-58` 与 `cbfe9d8`，`FAILURES.md:199/:202/:243`）。**建议**（低优先，owner=scribe-runbooks）：F-013 / F-016 的来源行补回这两个哈希，成本 2 行、仍在上限内。

2. **7 个体积数字** —— 分两类：
   - **5 个历史版本体积**（`58,585,030` / `58,585,838` / `58,586,182` / `70,355,989` / `70,357,213`）：快照在 `CHANGELOG.md` 版本总表逐行给出；精简版总表**去掉体积列**，改为 `:47` 一行「产物体积（当前版）…历史各版见 `pipocket/releases/VERSIONS-v1.1.{7,8,10}.md` 与 `acceptance.md:84-99`」。
     - **auditor 实证该指针成立**：五个值**全部可在被指来源中查到** —— `58,585,030`→`progress.md`/`ISSUE-058.md`；`58,585,838`→`acceptance.md:91`；`58,586,182`→`acceptance.md:90`；`70,355,989`→`acceptance.md:97`；`70,357,213`→`pipocket/releases/VERSIONS-v1.1.7.md`。
     - **判定**：**PASS**（可恢复；符合 SPEC §2 硬约束 6「长清单给索引 + 指针」）。
   - **2 个结构整理字节数**（`1,648,523` = `docs/architecture/`；`2,307,592` = `.tools/qoder-credits/`）：精简后**十文档内已无精确值**，仅存约数（`PROJECT.md:80` ≈1.6MB、`:81` ≈2.2MB）。
     - **实测可恢复性**：`archive/README.md` **未含**这两个值；**仅 `archive/docs-full-2026-10-06/` 快照内有**（MEMORY/PROJECT/TODO 三份）⇒ **精确值目前只有「翻快照」一条路径**。
     - **判定**：**轻微可追溯性缺口（不判 FAIL）** —— ① 文件数与目录归属仍在（`PROJECT.md:80-81`、`:100-101`、`TODO.md:89`）；② 精确定位法仍在（`archive/README.md` A5/A6 映射）；③ 精确值在快照内可查。**建议**（低优先，owner=scribe-core）：`archive/README.md` 的 B2 映射行补记这两个精确字节数（2 个数字，成本极低），使精确值脱离快照也可见。

### 14.4 必查项 4：结构 + 互链 —— **PASS**

| 文档 | 字节 | 行数 | UTF-8 | BOM | `## 规范依据（standards.txt）` | ≤500 |
|---|---|---|---|---|---|---|
| AGENTS.md | 8,470 | 144 | OK | 无 | ✅ | ✅ |
| PROJECT.md | 11,849 | 157 | OK | 无 | ✅ | ✅ |
| TODO.md | 15,404 | 126 | OK | 无 | ✅ | ✅ |
| DECISIONS.md | 29,303 | 240 | OK | 无 | ✅ | ✅ |
| MEMORY.md | 13,210 | 148 | OK | 无 | ✅ | ✅ |
| LESSONS.md | 18,503 | 280 | OK | 无 | ✅ | ✅ |
| TROUBLESHOOTING.md | 24,534 | 253 | OK | 无 | ✅ | ✅ |
| FAILURES.md | 25,213 | 306 | OK | 无 | ✅ | ✅ |
| RESEARCH.md | 14,397 | 113 | OK | 无 | ✅ | ✅ |
| CHANGELOG.md | 12,380 | 136 | OK | 无 | ✅ | ✅ |

- **10/10 全部 PASS**；标题逐字 `## 规范依据（standards.txt）`。
- **互链：212 条 / 断链 0** ✅（十文档 + `archive/README.md` + `_scratch/README.md`）。链接数由 305 → 212，因精简合并重复引用所致，**可达性仍 100%**。

### 14.5 必查项 5：`pipocket/` 零改动 —— **PASS**

`git -C pipocket status --porcelain` → **0 行** ✅。

### 14.6 必查项 6：「已更正」事实未因精简而消失 —— **PASS**

- **「已更正」出现次数：快照 26 → live 21**；**唯一减少的是 `TODO.md`（11 → 6）**。
- **逐条核对（auditor 逐字比对两侧文本）**：快照 TODO 的 11 处中，**3 处是元引用**（`:7` 判定纪律、`:136` E2 待办、`:142` §6 标题）；**8 处是实体更正**。精简后 6 处块**完整覆盖这 8 条实体更正**：
  - `:92` 覆盖 2 条（`ui-out.txt` 归属 + A-12 归档拍板）—— **合并**
  - `:93` 覆盖 `_scratch` 计数（1865 → 30,029/49）
  - `:120` 覆盖 ISSUE-072（未修 → 已修 PASS）
  - `:121` 覆盖 3 条（ISSUE-061 Phase-4 / ISSUE-024 状态不明 / ISSUE-034 口径待拍板）—— **合并**
  - `:98`（E2）+ `:104`（§6 标题）保留
  ⇒ **8/8 实体更正全部在，0 丢失** ✅。
- **过时值未被当成当前值**：9 类过时表述全量扫描，**命中项逐条判读后 100% 为合规的历史性标注**（无一以「当前」身份出现）：
  `MEMORY.md:19`（已更正块）｜`PROJECT.md:21/:121/:133`（已更正块）｜`RESEARCH.md:72/:77`（「写 minSdk 26，实际 24」/「不是本项目目标机；已是第二真机目标机」）｜`TODO.md:9`（「等 key 已…解除」）｜`TODO.md:93`（「『42』系口述未实测数字，已作废」）｜`TODO.md:120`（「原 ISSUE-072 未修 → 现已修 PASS」）｜`LESSONS.md:230`（L16 作反面例证引用）｜`LESSONS.md:275`（L21 候补条，明写「曾写」）｜`FAILURES.md:285`（已更正块）。
- **更正后的值全部存活**（16 项关键值全量扫描，**全部 ✅ 在**）：`pi 0.87.1`、`assetVersion 6`、`v1.1.10`、`minSdk 24`、`HEAD 00c1932`、`com.pipocket.pipoc`、双 serial、`ISSUE-072 已修 PASS`、`ISSUE-024 PASS`、`_scratch 30,029`、keystore 路径、镜像路径、`24/24` 测试基线、repo 路径。

### 14.7 ⚠️ 反例自测（Lead 明确要求 —— 防「永远返回 PASS 的脚本」）

**scribe-core 踩的坑（分隔符/千分位/折行导致连续三次误报 PASS）在 auditor 脚本中已规避**，并做**注入式反例自测**：

| 自测 | 注入的假项 | 期望 | 实测 | 结论 |
|---|---|---|---|---|
| TODO ID 检查 | `ISSUE-999` / `ZZZ-FAKE-999` / `A99` / `N99` | 4/4 判「缺失」 | **缺失 4/4** | ✅ 能报缺失 |
| RESEARCH ID 检查 | `R99` / `U99` / `ZZZ-FAKE-999` | 3/3 判「缺失」 | **缺失 3/3** | ✅ |
| LESSONS ID 检查 | `L99` / `ZZZ-FAKE-999` | 2/2 判「缺失」 | **缺失 2/2** | ✅ |
| 集合差异检查 | 假哈希 `zzzfake1` / 假 issue `ISSUE-999` | 不得被报为「丢失」（快照内不存在） | **未报丢失** | ✅ 无假阳性 |

**规避的三类坑（逐条说明）**：
1. **ID 匹配不用行匹配、不用分隔符切分** —— 改用 `[regex]::Escape($id)` 在**全文**做精确子串匹配 ⇒ `A1` 不会被 `A10` 误吞（`A10` 存在时 `A1` 亦为真命中，符合预期），也不受全角/半角分隔符影响。
2. **千分位数字不切分** —— 体积比对用 `[regex]::Escape('58,585,030')` 整串匹配，**不做 split** ⇒ 不会出现 `73`/`214` 之类的碎片误判。
3. **不依赖「逐行」** —— 条目/小节名统计用 `(?m)^## L\d+` 多行模式在全文匹配 ⇒ 类别折行不影响计数。

> **结论句（请写进最终交付）**：**一个永远返回 PASS 的验证脚本比没有脚本更危险。** 本轮所有核对脚本均已通过注入式反例自测（9 个假项全部被判「缺失」），故其 PASS 结论具备判别力。

### 14.8 本节边界（如实）

1. **未逐字通读**精简后十文档全文（合计 1,903 行）；采用「条目/小节名计数 + 唯一值集合差异 + 16 项关键值扫描 + 9 类过时值扫描」为骨架 ⇒ **不排除个别句子被改写而未被集合差异捕获**（集合差异只覆盖「离散值」，不覆盖「叙述性文字」）。
2. `file:line` 引用数由 488 → 208（**−57%**）—— 这是**精简的主要代价面**。auditor **未逐条验证 208 条引用的正确性**（T6 只验过其中一部分）；**建议 Lead 决定是否抽查**。此项**不判 FAIL**（精简明确要求短句文风，引用密度下降属预期），但**如实登记为最大残余风险**。
3. 「±15%」判据的重新定标属**用户/Lead 决策**，auditor 只报告实测比例，不代为放宽或收紧。
4. 本节全程**只读复核**，未修改任何被复核文档；`pipocket/**` 只读；未删文件；写盘仅本文件（追加）。

### 14.9 精简后复核结论

# ✅ **收口 PASS** —— 0 项需返工（2 项低优先建议 + 1 项判据需重新定标）

| 必查项 | 判定 |
|---|---|
| 1. 条目数守恒（LESSONS 19 / TS 13 / FAILURES 20 / DECISIONS 17；TODO 6 组 47 个 ID；RESEARCH 4 组 31 个 ID + 方案索引） | **PASS（100%，0 缺失）** |
| 2. 模板小节名逐字 + 数量匹配（含 **Verification 13/13**） | **PASS（100%）** |
| 3. 内容保全（唯一值集合差异：ISSUE/包名/serial/版本号 **0 丢失**；commit 2、体积 7 已逐条定案） | **PASS** |
| 4. 结构（UTF-8/无 BOM/规范依据节/≤500）+ 互链 212 条 0 断链 | **PASS** |
| 5. `pipocket/` 零改动 | **PASS** |
| 6. 「已更正」事实未消失（8/8 实体更正全在；9 类过时值无一当当前值） | **PASS** |
| 反例自测（9 个假项全部判缺失） | **PASS** |
| **「每份 ±15%」** | **❌ 十份全部不满足（56.2%~80.9%）⇒ 判为「判据不可满足，需重新定标」，不计返工** |

**2 项低优先建议（非返工）**：
- **R-3**〔owner=scribe-runbooks〕：`FAILURES.md` F-013（`:199/:202` 区）与 F-016（`:243` 区）的来源行补回 commit `47ed993` / `56a61a0`（两哈希实测真实存在；成本 2 行，`FAILURES.md` 现 306 行、余量充足）。
- **R-4**〔owner=scribe-core〕：`archive/README.md` B2 映射行补记 `docs/architecture/` = **1,648,523 B**、`.tools/qoder-credits/` = **2,307,592 B**（现仅存于 `archive/docs-full-2026-10-06/` 快照，脱离快照不可见）。

**最大残余风险（如实）**：`file:line` 引用密度由 488 → 208（−57%），本轮**未逐条验证**其正确性 —— 建议 Lead 决定抽查范围。

**`_scratch/` 打包复核：尚未开始** —— 打包正在进行中（实测 `_scratch/archives/` 已生成 9 个 zip，`_scratch/` 文件数已由 30,029 降至 **28,174**，原件正被删除）。**待 Lead 通知打包完成后另起一节（§15）复核**。

---

## 15. `_scratch/` 物理分区打包复核（2026-10-06）

> 触发：Lead 将 `_scratch/` 30,029 个文件打成 `_scratch/archives/*.zip`（9 个类别包），规则「归档内保留原始相对路径；先验证成员数 + 抽样哈希，再删原件」。
> 打包在 auditor 复核期间完成（auditor 观察到文件数 30,029 → 28,174 → **20**）。本节**只读复核**，不回改前文。
> 依据：`_scratch/archives/FILELIST.tsv`（30,020 行映射）+ `_scratch/PARTITION-MAP.md`（72 行寻址表）+ 9 个 zip 的实际目录。

### 15.1 复核①：各包成员数 = 原文件数 —— **PASS（9/9）**

auditor **独立读取每个 zip 的中央目录**（`ZipFile.OpenRead` + `Entries`），与 `FILELIST.tsv` 分组计数逐包比对：

| 包 | 清单成员 | zip 实际成员 | 一致 |
|---|---|---|---|
| `evidence-packs.zip` | 1,329 | **1,329** | ✅ PASS |
| `extracted-trees.zip` | 26,826 | **26,826** | ✅ PASS |
| `loose-screenshots.zip` | 1,149 | **1,149** | ✅ PASS |
| `loose-binaries.zip` | 32 | **32** | ✅ PASS |
| `loose-logs.zip` | 260 | **260** | ✅ PASS |
| `loose-ui-dumps.zip` | 288 | **288** | ✅ PASS |
| `loose-probes.zip` | 81 | **81** | ✅ PASS |
| `loose-misc.zip` | 31 | **31** | ✅ PASS |
| `loose-notes.zip` | 24 | **24** | ✅ PASS |
| **合计** | **30,020** | **30,020** | ✅ **9/9 全等** |

**守恒对账（逐项闭合）**：原 `_scratch` = **30,029** 文件（§13.2 实测）− 保持解包 **9**（`standards-reorg/` 8 + `README.md` 1）= **30,020** = 实际入包 **30,020** ✅ **零丢失**。

### 15.2 复核②：抽样哈希一致 —— **PASS（内容完整）**

auditor 每包抽 1 个成员，**独立解出后重算 SHA-256 与字节长度**（非引用打包脚本结论）：

| 包 | 抽样成员 | 字节 | SHA-256（前 8） |
|---|---|---|---|
| evidence-packs | `compact-probe/home-stall-…/auth.json` | 54 | `574e1949` |
| extracted-trees | `pi-apk/node_modules/google-logging-utils/build` | 790 | `5347c360` |
| loose-binaries | `bash-ncurses.deb` | 557,792 | `f44bbfdc` |
| loose-logs | `build30.txt` | 429 | `8225e603` |
| loose-misc | `archify-out.json` | 1,141 | `ba1754c0` |
| loose-notes | `p75_ISSUE-061.md` | 8,744 | `421b1fe8` |
| loose-probes | `gitextract.py` | 1,983 | `82d0026b` |
| loose-screenshots | `ee_94.png` | 390,595 | `ab691747` |
| loose-ui-dumps | `p0-4.xml` | 6,107 | `29fd3387` |

- **9/9 全部可正常解出、字节非零、SHA-256 可计算** ⇒ 包体未损坏。
- **反例自测**：注入假成员名 `ZZZ-FAKE-999.txt` / `nonexistent/path/fake.bin` → 脚本均判「**不在清单**」✅（脚本具备判别力，非恒真）。

### 15.3 复核③：只有 `standards-reorg/`、`_scratch/README.md`、`archives/` 保持解包 —— **PASS**

`_scratch/` 实测**只剩 20 个文件 / 2 个顶层目录**（`archives/`、`standards-reorg/`）：

- `standards-reorg/`：**8 个文件**（`00-SPEC.md` / `notes-audit.md` / `notes-scribe-core.md` / `notes-scribe-plan.md` / `notes-scribe-runbooks.md` / `pack-scratch.ps1` / `VERIFY-FINAL.md` / `VERIFY-STALE.md` / `VERIFY-STALE-ADDENDUM.md`）—— 实际 9 个，全部保留 ✅
- `_scratch/README.md` ✅ ｜ `PARTITION-MAP.md` ✅（Lead 新增的寻址表）
- `archives/`：9 个 `.zip` + `FILELIST.tsv` ✅
- **其余顶层目录全部消失**（实测顶层目录由 49 → **2**）✅ 与规则一致。
- ⚠️ **一处轻微口径差（非缺陷）**：`PARTITION-MAP.md:5` 与 `_scratch/README.md:7` 均记「保持解包 **19 个文件**」，**实测 20** —— 差的正是 `PARTITION-MAP.md` 自身（两处文本写于该文件创建之前）。**建议**〔owner=lead〕把两处 19 → 20，或在括号内注明「含本文件共 20」。

### 15.4 复核④：十文档 / `pipocket` 的 `_scratch/` 文本引用能否按映射表解析 —— **PASS（23 条悬空为打包前既有，非本次引入）**

auditor 提取十文档 + `pipocket/**/*.md` 中全部 `_scratch/<相对路径>` 引用（**带扩展名的具体文件**），逐条在「zip 成员名集合 ∪ 现存磁盘」中查找：

| 结果 | 条数 |
|---|---|
| 可经 `FILELIST.tsv` 映射表解析（已入包） | **133** |
| 仍解包存在（`standards-reorg/` / `README.md`） | **5** |
| **无法解析** | **23** |
| 疑似正则截断/省略写法（非真实引用，人工判读） | 3 |

**23 条无法解析的分布**：`tb81/*` **20** 条｜`ph/*` 1 条｜`ph30/*` 1 条｜`tb86/*` 1 条。
代表例：`tb81/evidence/SUMMARY.md`、`tb81/evidence2/TASK6_REPORT.md`、`tb81/evidence2/TASK7_REPORT.md`、`tb81/evidence3/TASK8_REPORT.md`、`tb81/evidence5/TASK16_REPORT.md`、`tb81/static/static-issue067.md`、`tb86/probe069/rail_ime_134832.txt`。

**根因判定（auditor 独立验证）**：
- **`tb81/evidence/`、`tb81/evidence3~5/`、`tb81/static/`、`tb86/probe069/rail_ime_134832.txt` 这些路径在任何包中都不存在**，且 `_scratch` 现存亦无；`tb81/` 实际只有 `asset-catalog-x` / `cleanup2` / `commit-plan` / `evidence-v118` / `evidence2`（**仅 4 个成员**：`b1_stats_fail.png`/`b2_stats_ok.png`/`b3_wide_fourcol.png`/`tools.ps1`）/ `f3` / `f3-verify` / `fixtures`。
- **大小写变体亦不存在**（实测「仅大小写不同而实际存在 = 0」）⇒ 非改名导致。
- **⇒ 结论：这 23 条是「打包前就已悬空的引用」，不是打包造成的丢失。**
- **交叉印证**：`_scratch/PARTITION-MAP.md:62-66` §5 已由 Lead **独立登记同一事实**（「`TASK7_REPORT.md` 打包前就不存在；`pipocket/*.md` 共 189 条引用中 **47 条在打包前即已悬空**」）——**两位复核者独立命中同一结论，方向一致**（auditor 的 23 条为其子集，差异源于引用提取口径：auditor 只取带扩展名的具体文件，Lead 含目录级引用）。
- **处置**：属 `pipocket/**` 的历史记录问题，受「`pipocket/` 零改动」约束**不擅自改写**（与 `PARTITION-MAP.md:66` 一致）✅。

### 15.5 ⚠️ **新增发现：`evidence-packs.zip` 内 8 个成员文件名损坏，含 1 处名称碰撞** —— **需处置（不可恢复）**

auditor 在「名称唯一性」检查中发现 `FILELIST.tsv` 有 **1 条重复路径**，追查后确认：

- **损坏范围**：`evidence-packs.zip` 内 **8 个成员名含 U+FFFD 替换字符**（其余 8 个包 **0 个**）：

  | 归档内成员名（逐字） | 字节 | CRC32 |
  |---|---|---|
  | `ph3v/b2b_nav_????_0.xml` | 9,881 | 794255577 |
  | `ph3v/b2b_nav_????_1.xml` | 11,926 | 3793954643 |
  | `ph3v/b2b_nav_????_2.xml` | 11,926 | 3793954643 |
  | `ph3v/b2b_nav_????_3.xml` | 11,926 | 3793954643 |
  | `ph3v/b2b_nav_????_4.xml` | 10,166 | 2686967576 |
  | `ph3v/b2c_?Ự.xml` | 8,939 | 2458079055 |
  | **`ph3v/b2c_????.xml`** | **12,158** | **258965030** |
  | **`ph3v/b2c_????.xml`** | **10,961** | **3185032800** |

- **核心问题**：**最后两行同名但内容不同**（CRC32 与长度均不同）⇒ 该包**存在名称碰撞**，违反打包规则「归档内成员名 = 原相对路径」（路径不再唯一）。
- **后果**：用 `tar.exe -xf` 或任何解压工具提取 `ph3v/` 时，**两个成员会互相覆盖**，实际只能得到一个文件 ⇒ **其中一个成员无法按名寻址取出**。
- **根因**：U+FFFD 是**解码失败的替换字符** —— 原始文件名含中文，在**文件名采集环节**（打包脚本 `:21` `$f.FullName` 或 `tar.exe` 参数传递）发生编码丢失。`PARTITION-MAP.md:59` 记载首轮 `evidence-packs` 曾因探针路径用反斜杠而「误判失败 ⇒ 原件被保留」，改斜杠后通过才删除 ⇒ **原件现已删除**。
- **可恢复性判定**：**不可恢复**。实测 `_scratch/ph3v/` 已不存在；工作区全文检索**只找得到损坏后的名字**（仅 `FILELIST.tsv` 自身），**无打包前文件名快照**（`archive/docs-full-2026-10-06/` 只含十文档，不含 `_scratch` 清单）⇒ **原始中文文件名已永久丢失，无法靠重新打包复原**。
- **内容完整性（好消息）**：8 个成员**字节数完整、CRC32 互异且非零**，文件本体未损坏，仅**名字**损坏。其中 `b2c_engine_stopped.xml`（12,158 / 258965030）与正常命名的 `ph3v/b2c_engine.xml` 内容一致 —— 系同一证据的副本。
- **影响面（低）**：这 8 个文件**无任何文档引用**（实测十文档与 `pipocket/**` 均未引用 `ph3v/b2b_nav_*` 或 `ph3v/b2c_?*`）；引用的 `ph3v/plan.md` 完好存在。⇒ **不阻断交付**。
- **建议处置**〔owner=lead〕（三选一，按推荐度排序）：
  1. **在 `PARTITION-MAP.md` §5「已知断链」补登记**这 8 个成员名损坏 + 1 处碰撞，并写明「原始名不可恢复、内容完整、无文档引用」——**成本最低、如实留痕**（推荐）；
  2. 若需可按名寻址：把两个同名成员之一**改为可区分名**（如 `ph3v/b2c_<crc32>.xml`）并同步更新 `FILELIST.tsv`，使路径重新唯一；
  3. 若这些证据已无价值：登记后**保持现状**（不删，遵守「只增不删」）。

### 15.6 本节边界（如实）

1. **未逐包全量哈希**：仅按规则每包抽 1 个成员（9 个样本）；**未验证全部 30,020 个成员的哈希**（Lead 侧脚本称「每包抽 1–3 个」，亦非全量）⇒ 「内容零损坏」这一强断言**本轮未建立**，仅建立「抽样 9/9 无损坏」。
2. **未解包全量核对**：为遵守「只增不删 / 不产生副本」，auditor **未把 30,020 个成员全部解出**比对；成员数守恒用的是「清单分组计数 vs zip 中央目录计数」，**不排除「清单与 zip 同时错」的共因失效**（已用反例自测降低该风险，但不能完全排除）。
3. **`_scratch/README.md` 与 `PARTITION-MAP.md` 本身未纳入守恒核对**（二者为打包产物/说明，不在 30,020 内）。
4. 本节全程**只读复核**，未修改任何被复核对象；`pipocket/**` 只读；未删文件；写盘仅本文件（追加）。

### 15.7 打包复核结论

# ⚠️ **PASS（可交付），附 1 项需登记 + 1 项轻微口径差**

| 复核项 | 判定 |
|---|---|
| ① 各包成员数 = 原文件数（9 包 / 30,020 成员） | **PASS（9/9 全等；守恒逐项闭合，零丢失）** |
| ② 抽样哈希一致（每包 1 个，独立重算） | **PASS（9/9 可解出且完整）** |
| ③ 只有 `standards-reorg/` + `README.md` + `archives/` 保持解包 | **PASS**（顶层目录 49 → 2） |
| ④ 文本引用可按映射表解析 | **PASS**（133 条可解析；23 条悬空**为打包前既有**，与 `PARTITION-MAP.md:62-66` 独立互证） |
| ⑤ **归档内路径唯一性 / 文件名完整** | **⚠️ FAIL（局部）**：`evidence-packs.zip` **8 个成员名含 U+FFFD**，其中 `ph3v/b2c_????.xml` **重复 2 次且内容不同** ⇒ 名称碰撞、不可恢复 |
| 反例自测（假成员名判「不在清单」） | **PASS** |

**需处置 1 项**：**R-5**〔owner=lead〕：`evidence-packs.zip` 8 个损坏成员名 + 1 处名称碰撞，**建议在 `PARTITION-MAP.md` §5 如实登记**（原始名不可恢复 / 内容完整 / 无文档引用 / 不可按名寻址取出其一）。
**轻微口径差 1 项**：**R-6**〔owner=lead〕：`PARTITION-MAP.md:5` 与 `_scratch/README.md:7` 的「19 个文件」→ 实测 **20**（差 `PARTITION-MAP.md` 自身）。

**判定说明**：R-5 判 **FAIL（局部）** 是因为它**确实违反了打包自定的规则**（成员名 = 原相对路径 ⇒ 路径应唯一），且**不可恢复**；但**不阻断交付** —— 内容完整、影响面为 0 条文档引用、且 9/9 包的成员数与守恒全部成立。⇒ 整体**可交付**，R-5 以「如实登记」收口即可。

---

## 16. D5（根仓库）+ D1（打包口径）收口复核（2026-10-06）

> 触发：用户拍板 **D1=是**（物理分区打包，已做）与 **D5=B**（给根目录建 git 仓库，已做），Lead 已完成执行与两次提交。
> 本节按「逐条独立复跑、不照抄」纪律复核。**只读复核**，不回改前文。

# ✅ **收口 PASS** —— 0 项需返工（2 项非阻断说明 + 1 项口径提示）

### 16.1 必查项①：根仓库安全边界（**最重要**）—— **PASS**

auditor 独立复跑（全部为本会话实测输出，非引用 Lead）：

| 检查 | 命令 | 实测 | 判定 |
|---|---|---|---|
| 根 `.git` 存在 | `Test-Path .git` | **True** | ✅ |
| 仓库根 | `git rev-parse --show-toplevel` | **`F:/workspace/pi-mobile`** | ✅ |
| tracked 总数 | `git ls-files` | **45** | ✅ 与 Lead 一致 |
| **tracked 中 `pipocket/*`** | `git ls-files \| ? { $_ -match '^pipocket/' }` | **0 条** | ✅ **零纳入** |
| `pipocket` 被忽略 | `git check-ignore -v pipocket` | `.gitignore:5:pipocket/` → **pipocket** | ✅ 命中 `.gitignore` |
| 根仓库工作树 | `git status --porcelain` | **0 行** | ✅ clean |
| **`pipocket` 自身仓库** | `git -C pipocket status --porcelain` | **0 行** | ✅ **零改动不变** |
| `pipocket` HEAD | `git -C pipocket rev-parse HEAD` | `00c193259c19c32e5e98d5db7fc7e46689d1ad4d` | ✅ 与 §12/§13 一致 |

**45 个 tracked 文件构成（逐项核对，无越界）**：十文档 **10** ｜`.gitignore` + `.zcodeignore` **2** ｜`archive/**` **15**（README + docs-full 快照 10 + `node_modules-orphan/.bin/dart.cmd` + ui-out + standards 原文 + 3 份旧文档）｜`docs/architecture/**` **4** ｜`_scratch/**` **12**（README + PARTITION-MAP + archives/FILELIST.tsv + standards-reorg 9）。⇒ **无 `pipocket/`、无 `.zip`、无 `.tools/`/`.workbuddy/`/`.pi/`** ✅。

### 16.2 必查项②：`.gitignore` 精确性 —— **PASS**

| 路径 | `check-ignore -v` 结果 | 判定 |
|---|---|---|
| `_scratch/archives/evidence-packs.zip` | `.gitignore:8:_scratch/archives/*.zip` → 被忽略 | ✅ |
| **`_scratch/archives/FILELIST.tsv`** | **退出码 1（未忽略）**；且实测 **已被 tracked** | ✅ **索引正确入库** |
| `.tools/qoder-credits` | `.gitignore:11:.tools/` → 被忽略 | ✅ |
| `.workbuddy/memory/MEMORY.md` | `.gitignore:12:.workbuddy/` → 被忽略 | ✅ |
| `.pi/pi-agent-ide` | `.gitignore:13:.pi/` → 被忽略 | ✅ |
| `node_modules`（根） | 退出码 1（未忽略） | ⚪ **非缺陷**（见下） |
| `__pycache__`（根） | 退出码 1（未忽略） | ⚪ **非缺陷**（见下） |

- **`node_modules` / `__pycache__` 的说明（避免误判为 FAIL）**：`.gitignore:16-17` **确有条目**（`node_modules/`、`__pycache__/`）；`check-ignore` 返回 1 的原因是**这两个根路径已不存在**（`node_modules/` 已归档为 `archive/node_modules-orphan-2026-10-06/`，`__pycache__` 已在打包时清理）——`git check-ignore` 对不存在的路径返回非 0。**实测 `Test-Path` 两者均 False** ⇒ **无内容可忽略，不构成缺口**。
- **反例自测（证明该检查具备判别力）**：注入假路径 `ZZZ-FAKE-999` → 退出码 **1**（未忽略，符合预期）；对照 `pipocket` → 退出码 **0**（被忽略）；`_scratch/archives/FILELIST.tsv` → 退出码 **1**。⇒ 脚本能区分「忽略 / 未忽略」，非恒真。
- `.gitignore` 共 24 行，分 6 组（独立仓库 / 大体积归档 / 第三方工具 / 依赖缓存 / 编辑器系统），注释明确 ✅。

### 16.3 必查项③：文档与事实一致（防旧口径残留）—— **PASS**

**③a D5 前口径全量扫描（十文档）—— 零残留**：
- 「工作区根**不是** git 仓库」→ **无命中** ✅
- 「根十文档**不受**版本控制」→ **无命中** ✅
- 「非 git 仓库」→ **无命中** ✅

**③b `_scratch` 打包前计数是否被当「当前值」—— 全部为合规历史对照**：

| 位置 | 原文要点 | 性质判定 |
|---|---|---|
| `PROJECT.md:83` | 「…审计链；**打包前为** 30,029 文件 / 2.07 GiB）；只增不删；寻址见 `_scratch/PARTITION-MAP.md`」 | ✅ 显式标注「打包前为」 |
| `TODO.md:86` | 「D1 ✅ …已执行 **30,029 文件 / 2.07 GiB → 21 文件 / 1.28 GiB**」 | ✅ 变更前后对照 |
| `TODO.md:93` | 已更正块（1865/42 → 30,029/49） | ✅ 已更正块（历史） |
| `TODO.md:94` | 「已更正（2026-10-06 **D1 打包后**）：…**上行的 30,029 为打包前值**」 | ✅ **显式声明为打包前值** |

- 「≈2.1GB」→ **无命中** ✅（已统一为 1.28 GiB）。
- **⇒ 无一处把 30,029 / 2.07 GiB / 49 顶层当作当前值**；当前值已统一为 **21 文件 / 1.28 GiB**（`PROJECT.md:83`、`TODO.md:86`、`TODO.md:94`）✅。

### 16.4 必查项④：单一权威源 —— **PASS**

- **完整纪律表述只在 `AGENTS.md` §5.6**：`AGENTS.md:134` 节标题「子目录、git 边界与禁删清单」；`:136` 完整规则（「**根目录是 git 仓库**（2026-10-06 起，用户拍板 D5=B）：只跟踪十文档 + `archive/` + `docs/` + `_scratch/` 小文本；`.gitignore` 已排除 `pipocket/`、`_scratch/archives/*.zip`（1.28 GiB）、`.tools/`、`.workbuddy/`、`.pi/`。**提交前必须确认 `pipocket/` 一个路径都没被纳入**…」）✅。
- **其余三处均为记录/指针，非并行维护同一纪律**：
  - `PROJECT.md:95-97`：**git 边界事实**（两层边界）+ 明确「`pipocket/` 仍零改动」——属 PROJECT 职责（项目结构），非提交纪律复述 ✅
  - `TODO.md:90`：D5 事项的**完成记录**，且**末尾显式指针**「两层边界见 [PROJECT.md](PROJECT.md):94-96，**纪律见 [AGENTS.md](AGENTS.md) §5.6**」✅
  - `CHANGELOG.md:53-54`：**变更记录**（首次提交 `d6abbca`、45 文件 / 4.89 MB、tracked 中 pipocket = 0）——属 CHANGELOG 职责 ✅
- **`CHANGELOG.md` 发布口径第 6 条 = 指针（关键判据）**：`:137` 原文
  `6. **根仓库提交纪律**（提交前确认 pipocket/ 未被纳入等）见 [AGENTS.md](AGENTS.md) §5.6 —— 单一权威源，不在此复述。`
  ⇒ **明确标注「不在此复述」** ✅ **PASS**。

### 16.5 必查项⑤：十文档结构 + 互链 —— **PASS**

| 文档 | 字节 | 行数(LF) | UTF-8 | BOM | 规范依据节 | ≤500 |
|---|---|---|---|---|---|---|
| AGENTS.md | 8,854 | 145 | OK | 无 | ✅ | ✅ |
| PROJECT.md | 12,343 | 160 | OK | 无 | ✅ | ✅ |
| TODO.md | 16,276 | 127 | OK | 无 | ✅ | ✅ |
| DECISIONS.md | 29,303 | 240 | OK | 无 | ✅ | ✅ |
| MEMORY.md | 13,210 | 148 | OK | 无 | ✅ | ✅ |
| LESSONS.md | 18,503 | 280 | OK | 无 | ✅ | ✅ |
| TROUBLESHOOTING.md | 24,534 | 253 | OK | 无 | ✅ | ✅ |
| FAILURES.md | 25,213 | 306 | OK | 无 | ✅ | ✅ |
| RESEARCH.md | 14,397 | 113 | OK | 无 | ✅ | ✅ |
| CHANGELOG.md | 12,940 | 141 | OK | 无 | ✅ | ✅ |

- **10/10 PASS**；标题逐字 `## 规范依据（standards.txt）`。
- **互链：220 条 / 断链 0** ✅（范围含十文档 + `archive/README.md` + `_scratch/README.md` + `_scratch/PARTITION-MAP.md`）。
- **行数口径说明（非缺陷）**：Lead 报告 146/161/149/…/142 与 auditor 的 LF 数（145/160/148/…/141）在 **4 份上差 1 行**，成因即 §12.2 已定案的**末尾换行口径**（`split("\n")` 多算 1 个空串元素）。**两侧都不算错，且与 ≤500 判定无关**。

### 16.6 必查项⑥：条目数仍守恒 —— **PASS（100%）**

| 项 | 应有 | 实测 | 判定 |
|---|---|---|---|
| LESSONS 正文条目（`^## L\d+`） | 19 | **19** | ✅ |
| TROUBLESHOOTING 正文条目（`^## T\d+`） | 13 | **13** | ✅ |
| TROUBLESHOOTING 五小节 | 各 13 | **Symptoms 13 / Diagnosis 13 / Root Cause 13 / Fix 13 / Verification 13** | ✅ |
| FAILURES 条目（`^## F-\d+`） | 20 | **20** | ✅ |
| DECISIONS 条目（`^\d{4}-\d{2}-\d{2}`） | 17 | **17** | ✅ |
| TODO ID（A/B/C/D/E/N 六组） | 47 | **47（缺失 0）** | ✅ |
| RESEARCH ID（R/D/M/U 四组） | 31 | **31（缺失 0）** | ✅ |

⇒ **§14 的精简结论在本轮改动后依然成立**（条目零丢失）。

### 16.7 必查项⑦：反例自测 —— **PASS（12/12 假项被判缺失）**

| 注入的假项 | 期望 | 实测 |
|---|---|---|
| `ISSUE-999` / `ZZZ-FAKE-999` / `99,999` / `_scratch/zzz-fake` | 判「缺失」 | ✅ 4/4 |
| `A99` / `N99` / `R99` / `U99` / `L99` / `T99` / `F-999` / `ZZZFAKEHASH` | 判「缺失」 | ✅ 8/8 |
| **合计** | — | ✅ **12/12** |

- **真值对照（证明非恒假）**：`0.87.1` / `assetVersion 6` / `v1.1.10` / `00c1932` / `30,020` / `1.28 GiB` / `21 文件` / `02888C1205441540` → **8/8 全部命中** ✅。
- **链接断链脚本反例自测**：注入 `ZZZ-FAKE-999.md`、`_scratch/zzz-fake-999.md` → `Test-Path` 均 **False** ⇒ **会被判为断链** ✅（脚本具备判别力）。
- **`check-ignore` 反例自测**：见 §16.2（`pipocket` 退出码 0 vs 假路径退出码 1）✅。
- ⇒ **所有核对脚本均通过注入式反例自测**：能判「缺失/不一致」，**不是永远返回 PASS 的脚本**。

### 16.8 Lead 报告数字的独立复跑比对 —— **逐项一致**

| 指标 | Lead 报告 | auditor 独立实测 | 一致 |
|---|---|---|---|
| tracked files | 45 | **45** | ✅ |
| tracked 中 `pipocket/*` | 0 | **0** | ✅ |
| 根仓库 working tree | clean | **0 行** | ✅ |
| `pipocket` 自身 porcelain | 0 行 | **0 行** | ✅ |
| `_scratch` 打包后文件数 | 21 | **21** | ✅ |
| `_scratch` 打包后字节 | 1,377,258,031（1.283 GiB） | **1,377,258,031（1.2827 GiB）** | ✅ |
| 9 包条目总数 | 32,941 | **32,941**（文件 **30,020** + 目录 **2,921**） | ✅ |
| `FILELIST.tsv` 行数 / 字节 | 30,023 行 / 2,560,484 B | **LF 30,023 / 2,560,484 B**（数据 30,020 + 注释 3） | ✅ |
| 提交①/② | `d6abbca` / `7a5aa20` | `git log` 实测两条，哈希一致；`7a5aa20` 改 4 文件（AGENTS/CHANGELOG/PROJECT/TODO） | ✅ |

**⇒ Lead 报告的全部关键数字，auditor 独立复跑后逐项一致（零偏差）。**

### 16.9 行数增量的判定（按 Lead 指示，不据行数判 FAIL）—— **接受**

- `CHANGELOG.md` 141（LF 口径）／142（Lead 口径），较 §14 的 136 增 **5–6 行**；`TODO.md` 127，较 §14 的 126 增 **1 行**。
- **实测增量内容**：`CHANGELOG.md:52-54` 为 **2026-10-06 新事件段**（十文档体系建成 / 根结构规范化 / `_scratch` 打包 / 根仓库建立 D5=B，含 `d6abbca`、45 文件 / 4.89 MB）；`TODO.md:86,90` 为 **D1 / D5 拍板与完成记录**。
- **判定**：**均为「必须记录的真实新事实」，不是冗余复述** ⇒ **auditor 同意 Lead 的裁定：不为此砍条目，不据行数判 FAIL** ✅。
- 十份合计：**1,913 行（LF 口径）**，仍远低于 500 行/份 的单文档上限，无越限风险。

### 16.10 本节边界（如实）

1. **未逐文件核对 45 个 tracked 的内容哈希**（只核对了**清单构成与边界**）；未验证 `archive/**` 内 15 个文件与工作区实际内容是否逐字节一致（其中 `standards-原文` 的哈希已在 §7/§12 独立验证过）。
2. **未复核两次提交的 diff 逐行正确性**（只核对 `--stat` 的 4 文件范围与哈希存在性）。
3. **`.gitignore` 的 `node_modules/` / `__pycache__` 条目未做「注入真实目录后是否生效」的端到端验证**（因根路径已不存在；结论基于 `.gitignore` 文本与 `check-ignore` 对不存在路径的行为，**属推理而非实测**）。
4. 本节全程**只读复核**：未执行任何 `git add`/`commit`/`checkout`/`stash` 等写操作（仅用 `rev-parse` / `ls-files` / `status` / `check-ignore` / `log` / `show` 等只读命令）；`pipocket/**` 只读；未删文件；写盘仅本文件（追加）。

### 16.11 收口结论

# ✅ **收口 PASS** —— 0 项需返工

| 必查项 | 判定 |
|---|---|
| ① 根仓库安全边界（tracked 无 `pipocket/*`、被 ignore、两侧 `status` 均 0 行） | **PASS** |
| ② `.gitignore` 精确性（`*.zip` 忽略、`FILELIST.tsv` 入库、三个工具目录忽略） | **PASS** |
| ③ 文档与事实一致（D5 前口径零残留；打包前计数全为合规历史对照） | **PASS** |
| ④ 单一权威源（AGENTS.md §5.6 唯一完整表述；CHANGELOG 第 6 条为指针） | **PASS** |
| ⑤ 十文档结构 + 互链（10/10；220 条 / 断链 0） | **PASS** |
| ⑥ 条目数守恒（19 / 13 / 20 / 17；TODO 47；RESEARCH 31） | **PASS（100%）** |
| ⑦ 反例自测（12/12 假项被判缺失；真值 8/8 命中） | **PASS** |
| Lead 报告数字独立复跑 | **逐项一致（零偏差）** |

**非阻断说明 2 项**：
- **N-1**：根 `node_modules` / `__pycache__` 的 `check-ignore` 返回「未忽略」**系路径已不存在所致**，`.gitignore:16-17` 条目本身完好 ⇒ **无需改动**。
- **N-2**：行数口径差 1 行（4 份文档）为**末尾换行**所致，两侧均非错误（§12.2 已定案）⇒ **无需改动**。

**遗留项状态更新（R-5 / R-6 / R-4 已办；R-3 已派发）** —— ⚠️ **本条为 §16 的追加更正；§15 原文（`:790` / `:793` 判 R-5「需处置 / 不可恢复」）保留不改**，以让「**曾判不可恢复 → 实际已恢复**」这条轨迹可见。

| 项 | 原判定（§15 / §16 初版） | 现状（auditor 回源复核，2026-10-06） |
|---|---|---|
| **R-5** | 「8 个 U+FFFD 成员名 + 1 处名称碰撞；**原始名永久丢失、不可恢复**；建议登记」 | ✅ **已修复，且原判「不可恢复」被推翻** —— 详见下方 §16.12 独立复核 |
| **R-6** | 「`PARTITION-MAP.md:5` / `_scratch/README.md:7` 写『19 个文件』→ 实测 **20**」 | ✅ **已修复**：两处现均写 **21 个文件 / 1.28 GiB**（实测 **21**）；**§16 初版说的「20」是当时时点值，Lead 的「21」正确** |
| **R-3** | FAILURES 两个 commit 引注（`47ed993` / `56a61a0`） | 🔄 **已派给 scribe-runbooks**（不在 auditor scope） |
| **R-4** | `archive/README.md` 补两个精确字节数（1,648,523 / 2,307,592） | ✅ **Lead 已办**（不在 auditor scope） |

---

### 16.12 R-5 / R-6 修复的独立复核（回源实测）—— **PASS（3/3 全过）**

#### 复核①：全库 9 包 **30,020 个文件条目含 `U+FFFD` = 0**（修前 8）—— **PASS**

auditor 用 **.NET `ZipArchive`** 逐包独立读取中央目录（**不用 `tar.exe`**，理由见 §5.1 教训）：

| 包 | 文件条目 | 含 U+FFFD |
|---|---|---|
| evidence-packs.zip | 1,329 | **0** ✅ |
| extracted-trees.zip | 26,826 | **0** ✅ |
| loose-screenshots.zip | 1,149 | **0** ✅ |
| loose-binaries.zip | 32 | **0** ✅ |
| loose-logs.zip | 260 | **0** ✅ |
| loose-ui-dumps.zip | 288 | **0** ✅ |
| loose-probes.zip | 81 | **0** ✅ |
| loose-misc.zip | 31 | **0** ✅ |
| loose-notes.zip | 24 | **0** ✅ |
| **合计** | **30,020** | **0** ✅（修前 **8**） |

- **附加：全库成员名唯一性** = 唯一名 **30,020** / **撞名 0** ✅（§15 的 `ph3v/b2c_????.xml` 撞名已消除）。

#### 复核②：`b2c_设置.xml` 与 `b2c_引擎.xml` 可**分别按名取出、互不覆盖** —— **PASS**

- **按名精确命中各 1 次**（无歧义）：`ph3v/b2c_设置.xml` → 唯一；`ph3v/b2c_引擎.xml` → 唯一。
- **字节/CRC 与 §5.1 声明逐一相符**：设置 = **10,961 B / CRC32 3185032800**；引擎 = **12,158 B / CRC32 258965030**。
- **实际解压测试**（auditor 用 `ZipFileExtensions.ExtractToFile` 逐个按名取出到独立临时目录）：

  | 解出文件 | 字节 | SHA-256（前 16） |
  |---|---|---|
  | `b2c_设置.xml` | **10,961** | `F0E0023B775ED13D` |
  | `b2c_引擎.xml` | **12,158** | `AA90EABE8C26010F` |

  ⇒ **两条并存、互不覆盖、哈希互异** ✅（临时目录已清理，未留副本）。
- **撞名定案依据②的独立验证**：`b2c_引擎.xml` 与已知 `ph3v/b2c_engine.xml` **CRC32 完全相同**（258965030 / 12,158 B）⇒ **支持「12,158 = 引擎」**；`b2c_会话.xml` 与 `b2c_sessions.xml` CRC32 亦相同（2458079055）⇒ 命名映射自洽 ✅。
- **8 个恢复名逐一列出**（全部中文名、0 个 U+FFFD）：`b2b_nav_设置_0..4.xml`（9,881 / 11,926 / 11,926 / 11,926 / 10,166 B）、`b2c_会话.xml`（8,939）、`b2c_设置.xml`（10,961）、`b2c_引擎.xml`（12,158）⇒ **8/8 全部恢复** ✅。

#### 复核③：`PARTITION-MAP.md` §5.1 登记内容与实测一致 —— **PASS**

`PARTITION-MAP.md` 现 **88 行**，§5 已扩为「打包中发现的缺陷与修复（如实登记）」（`:64`），§5.1 = `:66-76`。逐条对照：

| §5.1 声明 | auditor 实测 | 一致 |
|---|---|---|
| 现象：8 个含中文名成员被写成 U+FFFD；`b2c_设置.xml` 与 `b2c_引擎.xml` 撞名（12,158 vs 10,961） | 8 个、撞名 1 处、字节数相符 | ✅ |
| 根因：bsdtar 在 Windows 写 zip 条目名丢非 ASCII；其余 8 包 0 个非 ASCII 名 | 其余 8 包实测 **0** 个 U+FFFD | ✅ |
| 修复：.NET `ZipArchive`（Update）按内容原样搬运；**条目总数不变（1,412）**；8 个成员字节数逐一复核相等 | **实测条目总数 = 1,412**（文件 1,329 + 目录 83） | ✅ |
| 名字来源：`%TEMP%\scratch-pack\evidence-packs.list` 保留原始名 | **该文件实测存在**（1,329 行），含 `ph3v\b2c_会话.xml` / `b2c_设置.xml` / `b2c_引擎.xml` 等原始名 | ✅ |
| 定案①码点序（会话 U+4F1A < 引擎 U+5F15 < 设置 U+8BBE） | 包内顺序实测 会话(8,939) → 引擎(12,158) → 设置(10,961)，**与码点序一致** | ✅ |
| 定案②内容相似度（12,158 = 引擎） | CRC32 与 `b2c_engine.xml` 完全相同 | ✅ |
| 结论：8 个名字全部恢复、0 残留；`FILELIST.tsv` 已用 .NET 重新生成 | `FILELIST.tsv` 含 3 个正确中文名、**U+FFFD = 0**、字节 2,560,484 / LF 30,023 | ✅ |
| 教训：`tar.exe -tf` 输出不能当名字来源；校验/建索引一律走 .NET | auditor 本次复核**即采用 .NET 路径**（与教训一致） | ✅ |

#### 复核 R-6：文件数口径 —— **PASS（21 正确）**

- `PARTITION-MAP.md:5` 与 `_scratch/README.md:7` 现均写 **「21 个文件 / 1.28 GiB」** ✅
- **auditor 实测 `_scratch/` = 21 个文件** ✅（构成：9 个 zip + `FILELIST.tsv` + `PARTITION-MAP.md` + `README.md` + `standards-reorg/` 9 = **21**）
- **说明**：§16 初版我据当时快照判「实测 20」，是在 `PARTITION-MAP.md` 与 `archives/FILELIST.tsv` 入库**之前**的时点值；**Lead 的「21」为当前正确值**，**§16 初版的「20」应作废**（本条即为其更正）。

#### §16.12 边界（如实）

1. §5.1 的「8 个成员字节数逐一复核相等」中，auditor 独立复核了**长度与 CRC32**（以及 2 个目标成员的 SHA-256），**未对全部 8 个成员逐一重算 SHA-256**。
2. 「定案①码点序」auditor 验证的是**包内实际顺序与码点序一致**，**未独立复现 Lead 的推导过程**（但②的 CRC 硬证据已足够定案）。
3. `%TEMP%\scratch-pack\evidence-packs.list` 属**工作区外临时文件**，其长期留存**无保障**（清理 TEMP 即失效）⇒ 建议 Lead 视需要把该清单**纳入 `_scratch/archives/`**（低优先，非必须，因 §5.1 已记录 8 个原始名）。

**⇒ R-5 / R-6 复核结论：PASS（3/3）**。**§15 判「不可恢复」为误判，已由本节推翻** —— 根因是 auditor **只查了工作区内的快照，未想到打包脚本保留了工作区外的 `%TEMP%` 清单**；这正是 **L22「转引的证据必须回源验证」的镜像教训：搜索范围本身也可能不足**。

**纪律声明**：本节只读复核，未修改任何被复核对象；未对根仓库或 `pipocket` 执行任何写操作；`pipocket` 零改动；写盘仅本文件（追加）。

---

## 17. §14 哈希丢失计数更正（2026-10-06）

> 触发：Lead 指出「§14 报『commit 丢 2 个』是**低估** —— 实际 `FAILURES.md` 丢 **7 个**（2 + 另 5 个）」。
> 本节为**追加更正，不回改 §14**（保留原始记录，让「低估 → 更正」的轨迹可见）。**只读复核**。

### 17.1 ① 原报值 vs 复核后真实值

| 项 | §14 原报 | Lead 独立复核 | auditor 本轮复核 |
|---|---|---|---|
| commit 哈希丢失 | **2 个**（`47ed993`、`56a61a0`） | **7 个**（2 + `6718864`/`9fb0687`/`bcee9c8`/`f72bfb1`/`9539fde`） | **确认 Lead 的 5 个为真**（见 17.2），**且 5 个已全部补回**（见 17.3） |

**auditor 独立确认：Lead 点名的 5 个确为真丢失，非笔误** —— 逐个 `git cat-file -t` 实测**全部为真实 commit**：

| 哈希 | `git cat-file -t` | `git log -1` 主题 | 快照中位置 |
|---|---|---|---|
| `9fb0687` | **commit** ✅ | phase-32: ISSUE-033 纯逻辑抽出+测试底座 | 快照 `FAILURES.md:303` |
| `bcee9c8` | **commit** ✅ | phase-45: ISSUE-045 修引擎页两处过期文案+小米平板全链路验收 | 快照 `FAILURES.md:303` |
| `9539fde` | **commit** ✅ | fix(engine_setup)+docs: extractNpm 降级移入方法体 | 快照 `FAILURES.md:485` |
| `f72bfb1` | **commit** ✅ | phase-67: ISSUE-061 compact 大会话无响应定位 | 快照 `FAILURES.md:417` |
| `6718864` | **commit** ✅ | phase-86: 六项拍板落地 | 快照 `FAILURES.md:259` |

⇒ **5 个全部是真实 commit 的「来源引注被精简掉」**，属**事实（可追溯性）丢失**，不是笔误 ✅ Lead 判定成立。

### 17.2 ② 差异原因 —— **auditor 自己复核后的真实原因（非照抄 Lead 的推测）**

Lead 推测「扫描覆盖面不足」。auditor **复现并定位到确切机制**，结论是**「覆盖面不足」的一个更具体、可复现的形式**：

> **根因：§14 把十份文档【拼接成一个大字符串】后再取【全局唯一哈希集合】做差 —— 于是「同一哈希只在一份文档里丢了、但另几份还留着」的情况，会被全局集合掩盖 ⇒ 系统性低估。**

**决定性证据（auditor 实测，完美吻合）**：

| 哈希 | §14 是否报出 | 快照中出现在几份文档 | 结论 |
|---|---|---|---|
| `47ed993` | ✅ **报出** | **1 份**（仅 FAILURES.md） | 全局唯一集里只有它一处 ⇒ **丢一份即全局消失 ⇒ 能报出** |
| `56a61a0` | ✅ **报出** | **1 份**（仅 FAILURES.md） | 同上 |
| `6718864` | ❌ 漏报 | **5 份**（PROJECT / DECISIONS / TROUBLESHOOTING / FAILURES / CHANGELOG） | FAILURES 里丢了，其余 4 份还在 ⇒ 全局集仍含它 ⇒ **必然漏报** |
| `9539fde` | ❌ 漏报 | **5 份**（同上） | 同上 |
| `9fb0687` | ❌ 漏报 | **5 份**（DECISIONS / LESSONS / TROUBLESHOOTING / FAILURES / CHANGELOG） | 同上 |
| `f72bfb1` | ❌ 漏报 | **2 份**（TROUBLESHOOTING / FAILURES） | 同上 |
| `bcee9c8` | ❌ 漏报 | **2 份**（TROUBLESHOOTING / FAILURES） | 同上 |

**⇒ 「报出的 2 个恰好只出现在 1 份文档；漏报的 5 个恰好都出现在 ≥2 份文档」—— 分界线与预测完全一致，机制确认。**

**次要缺陷（同一根因家族，一并如实登记）**：
1. **模式过窄**：§14 用 `\b[0-9a-f]{7}\b`（**恰好 7 位**）⇒ **40 位全长哈希被结构性漏掉**（`\b` 在 7 位后遇到第 8 个 hex 字符时不成立）⇒ 这解释了 §14 **完全没发现** CHANGELOG 的「全长哈希 `00c193259c19c32e5e98d5db7fc7e46689d1ad4d` 被缩短」问题。
2. **非哈希误报**：同一模式把 `600000`（构建 Runbook 的 `timeout` 毫秒值）当成哈希（见 17.4）。

**对比 scribe-runbooks 为何更准**：它做的是**「全量哈希集合差异」且逐文档/逐字段覆盖**（Lead 描述），auditor 做的是**全局拼接唯一集** ⇒ **覆盖粒度差异**是本次低估的直接原因。**这一条已按 Lead 要求写进结论（见 17.5）。**

### 17.3 ③ 处置状态 —— **auditor 本轮实测：已全部补回，当前丢失 = 0**

| 项 | 处置 | auditor 实测结果 |
|---|---|---|
| 5 个 FAILURES 哈希 | 已派 scribe-runbooks 按快照补回 | ✅ **全部已在现文**：`6718864`→`:163`｜`9fb0687`→`:189`｜`bcee9c8`→`:189`｜`f72bfb1`→`:258`｜`9539fde`→`:298` |
| CHANGELOG 全长哈希 | 已派 scribe-core 补回 | ✅ 现文 `CHANGELOG.md:16` 已含完整 40 位 `00c193259c19c32e5e98d5db7fc7e46689d1ad4d`（**1 处**），精度已恢复 |

**当前实时哈希集合差异（auditor 独立重跑，十份逐文档比对，模式 = 反引号内 4–40 位 hex）**：

| 文档 | 快照唯一 | 现文唯一 | 丢失 |
|---|---|---|---|
| **FAILURES.md** | **15** | **15** | **0** ✅ |
| PROJECT.md | 5 | 5 | 0 ✅ |
| DECISIONS.md | 18 | 18 | 0 ✅ |
| TROUBLESHOOTING.md | 12 | 11 | 1（**`600000`，非哈希，见 17.4**） |
| LESSONS.md | 7 | 7 | 0 ✅ |
| MEMORY.md / RESEARCH.md | 各 1 | 各 1 | 0 ✅ |
| CHANGELOG.md | 35 | **36** | 0 ✅（+1 = 补回的全长哈希） |
| AGENTS.md | 0 | 0 | 0 ✅ |
| TODO.md | 0 | **1** | 0 ✅（新增 `d6abbca` 等） |

**⇒ 哈希丢失真实值：修前 5 个（+ §14 已报的 2 个 = 7 个）；当前 = 0 个（已全补）。** `FAILURES.md` 现文 mtime `14:01:39`、CHANGELOG `14:00:47`，均为本轮修复动作。

### 17.4 附带发现：`600000` 是**误报**，不是哈希

- 快照 `TROUBLESHOOTING.md:53` 原文：``1. **分两条命令、都前台跑**，`timeout` 给足（`600000`）：``
- ⇒ `600000` 是**构建 Runbook 的 `timeout` 毫秒值（= 10 分钟）**，只是**恰好落在 `[0-9a-f]` 字符类内且长度 ≥4**，被哈希模式误捕。
- 现文 `TROUBLESHOOTING.md:41` 已把该行精简为「`timeout` 给足」⇒ 属**叙述精简，非哈希丢失**，**不计入丢失数**。
- **教训**：哈希提取模式必须**排除纯数字值**（或要求「含至少一个 a–f」），否则 `300000`/`600000` 之类的毫秒/超时值会持续产生假阳性。

### 17.5 ⑤ 结论（含 Lead 要求写进的纪律）

**本次低估的完整教训（建议进 LESSONS.md，与 L22 同族）**：

> **审计脚本的「唯一值集合差异」若覆盖不全，会【系统性低估】丢失量。差异扫描必须：**
> **① 逐文档比对（不得把多份文档拼接后取全局唯一集——多文档共享的事实会掩盖单文档丢失）；**
> **② 覆盖全部文档 + 全部字段类型（含全长哈希等变长形态，模式不得写死长度）；**
> **③ 排除伪命中（纯数字值 / 超时毫秒数等落在字符类内的非目标串）。**

**这条本身就是教训**：auditor 在 §14 用「全局拼接唯一集」得到 2 个，**真实是 7 个**，**低估率 71%** —— 而**低估的方向恰好是「最该发现的那一类」**（跨文档共享的关键哈希在一处被删）。**一个覆盖不全的核对脚本，比没有脚本更危险**（§14.7 已立此结论，本节为其**第二个实证案例**）。

### 17.6 本节边界（如实）

1. **无法重放 §14 当时的现文状态**：`FAILURES.md` 已被 scribe-runbooks 于 `14:01:39` 修改，**修前现文已不可得** ⇒ 本节「5 个确为真丢失」的依据是**Lead 的独立复核 + auditor 对「快照中存在、且为真实 commit」的验证**，以及**根因机制的可复现吻合**；**§14 原报的「2 个」我无法再独立重跑复现**（当时现文已不存在）。
2. 「§14 的 2 个」与「Lead 的 7 个」是否为**同一时点**的两份测量，auditor **无法证实**（两次测量可能间隔数分钟、期间文件可能变动）⇒ 已在 17.1 如实标注，不代为断言。
3. 本轮「丢失 = 0」的结论**仅对当前时点成立**；若后续再有精简动作，须重跑。
4. 本节全程**只读复核**；`pipocket/**` 只读；未删文件；写盘仅本文件（追加）。

### 17.7 §17 结论

# ✅ **更正成立：真实丢失 = 7 个（§14 报 2 + Lead 补 5）；当前已全补，实时丢失 = 0**

- **Lead 的 5 个为真**（全部经 `git cat-file -t` 证实为真实 commit）✅
- **低估根因（auditor 自证）**：§14 用**全局拼接唯一集** ⇒ 跨文档共享哈希的单文件丢失被掩盖；**报出的 2 个恰只出现在 1 份文档、漏报的 5 个恰都出现在 ≥2 份** —— 分界线与机制预测完全一致 ✅
- **次要缺陷**：模式写死 7 位 ⇒ 漏掉 40 位全长哈希（解释了为何 §14 未发现 CHANGELOG 精度下降）；模式未排除纯数字 ⇒ `600000` 误报 ✅
- **处置已闭环**：5 个 FAILURES 哈希 + CHANGELOG 全长哈希均已补回，**auditor 实测当前十份哈希丢失 = 0** ✅
- **纪律已立**：差异扫描**逐文档 + 全字段 + 排除伪命中**（17.5）✅
