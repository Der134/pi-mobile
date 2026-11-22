# notes-audit — T1 审计方法与检索路径

> 审计人：auditor（task-1）｜日期：2026-10-06 ｜ 配套交付：[VERIFY-STALE.md](VERIFY-STALE.md)（v1 冻结）+ [VERIFY-STALE-ADDENDUM.md](VERIFY-STALE-ADDENDUM.md)
> 本文件回答两个问题：**结论是怎么查出来的**（可复现）、**哪些地方没查到**（诚实边界）。

---

## 1. 工具与纪律

| 项 | 实际做法 |
|---|---|
| 可用工具 | `read` / `glob` / `grep`（**全程无 shell**：本会话 `pwsh`/`bash` 到阶段 3 才解锁；阶段 0 实测 `bash` 返回 `ctx.shell.execute is not a function`） |
| 写盘范围 | 仅 `_scratch/standards-reorg/`（3 个文件：VERIFY-STALE.md、VERIFY-STALE-ADDENDUM.md、notes-audit.md） |
| 对 `pipocket/**` | **纯只读**：未调用任何写/删/移动操作；未执行 git 命令；未构建、未 adb |
| 不虚构 | 每条依据都落 `file:line`；无法亲验者标 `[待核实]` 或注明「由 Lead shell 实测」 |
| 大文件策略 | 不整篇读：先 `grep` 拿行号 → 再 `read` 带 `offset`/`limit` 取上下文（`progress.md` 2419 行、`项目记忆.md` 1549 行、`INDEX.md` 216 行、`acceptance.md` 310 行均按此法） |

## 2. 检索路径（按执行顺序）

### 第 1 步：读规范与任务（建立判定标准）
1. `read _scratch/standards-reorg/00-SPEC.md`（114 行，全文）→ 提取 §2 硬约束、§4 S1–S7 初判、§5 写盘边界、§6 验收标准。
2. `team_task_get task-1` → 逐条对齐验收标准（≥15 条、S1–S7 全判定、5 字段、建议改写可直接套用）。
3. `list_agents` → 确认三位写作者 `scribe-core` / `scribe-runbooks` / `scribe-plan` 均在跑（= 我被阻塞方，需尽早出 v1）。

### 第 2 步：S1–S7 逐条定案（**先做阻塞关键路径**）
| # | 检索动作 | 命中 |
|---|---|---|
| S1 | `grep "glm53flash\|pi mobile\|0\.85\.1\|0\.87\.1"`（全工作区 `*.md`） | 139 处命中 → 区分「当前事实」与「历史证据」 |
| S2 | `read pipocket/app/assets/engine/engine_manifest.json`（1 行） | `{"assetVersion": 6, "piVersion": "0.87.1"}` = 权威锚点 |
| S3 | `glob .workbuddy/**/*` | 恰 3 个文件 ⇒ 证伪「`项目记忆.md` 副本」存在 |
| S4/S7 | `grep "^#+ .*phase-8[0-9]\|…" pipocket/docs/progress.md` | 定位 phase-70~86 段行号（1027→2412）；`read :1-60` 拿表头原文 |
| S5 | `grep "待用户 key\|唯一外部阻塞\|待 key\|缺 key"` | 33 处 → 逐条判「已解除 / 仍有效」 |
| S6 | `read pipocket/issues/INDEX.md :40-59` | `:46` PASS 记录 vs `:113-114`「状态不明」 |

### 第 3 步：横向一致性抽查（找矛盾的主手段）
核心手法：**同一事实在多个文件里的写法比对**。本轮回合：

| 事实 | 检索式 | 命中文件 |
|---|---|---|
| 版本号 | `grep "versionName\|versionCode\|^version:"` | 256 处 → 收敛到 `pubspec.yaml:19` / `app_version.dart:11,14` / `main.dart:198` 三处源码 + `acceptance.md:99` 交付记录 |
| 资产版本 | `grep "assetVersion"`（md + json） | `engine_manifest.json:1`（6）vs `archify-facts.md:19`（5）vs `archify-out/*.json:128`（5）vs `ui-redesign/…详解.md:337`（5） |
| ISSUE 状态 | `grep "ISSUE-072"`（全 `pipocket/`） | 22 处 → INDEX.md:205「未修」 vs acceptance.md:225「已修 PASS」 vs progress.md:2057-2077「七条判据 PASS」 |
| 未修标记 | `grep "未修\|状态不明\|待拍板\|未复现\|未定性\|待用户" pipocket/issues/INDEX.md` | 19 处 → 系统扫描（结果见 ADDENDUM A-20） |
| phase-51~55 | `grep "phase-5[1-5]\b"`（`pipocket/**.md`） | 11 处 → acceptance.md §8~§11 + ISSUE-052~055 标题（证伪「仅 git log 有记录」） |
| 归档完整性 | `glob archive/**` | 恰 2 个文件（见 ADDENDUM A-16） |

### 第 4 步：扩展方向核对（SPEC 建议 + Lead 线索）
- 根 `AGENTS.md` ↔ `pipocket/ondevice-android/AGENTS.md`：`read` 全文比对 ⇒ **同构互补，非冲突**（ADDENDUM A-19）。
- `docs/ui-spec.md` ↔ `pipocket/pipocket-ui-redesign/`：`read ui-spec.md:1-14` ⇒ 顶部已有取代声明，**非重复文档**（v1 A-10）。
- `archify-out/`：`glob` 拿 4 个产物 + `grep` 产物内部常量 ⇒ 两处偏差（旧路径、assetVersion 5）（v1 A-11 + ADDENDUM A-15）。
- 根目录遗留文件：`glob *.md` + `项目记忆.md:104-106` ⇒ `ui-out.txt` 为用户确认保留的工具产物（v1 A-12）。
- `_scratch/` 文件数：**本次无 shell 无法计数** ⇒ 标 `[待核实]` → Lead 于阶段 0 实测 **30,024** ⇒ 升级为「已核实」（v1 A-09）。

## 3. 判定规则（怎么算「证实 / 证伪 / 待核实」）

| 判定 | 采用标准 |
|---|---|
| **证实** | 至少两个独立来源指向同一「最新事实」，且被判定方与其冲突 |
| **证伪** | 被怀疑方经直接证据核对**本身正确/不构成矛盾**（如 A-04 版本三处同步、A-10 两代规格已标注取代、A-19 两份 AGENTS 同构） |
| **部分证实** | 原记录的**部分**表述为真（如 S7：「未在本表登记」为真，但「仅 git log 与 issues 有记录」为假） |
| **待核实** | 需本次不可用的手段（shell / git）才能定案；**必须写明缺什么证据 + 谁在什么条件复核** |
| **时效规则** | 「最新且可验证」优先：phase 号大者 > 小者；`acceptance.md`（结论台账）与 ISSUE 正文 > `INDEX.md`（索引）；代码/manifest > 文档 |
| **历史值不判错** | 明确标注时点或已带「历史（保留）」段落的值（如 pi 0.85.1 在 phase-01~55 的记录、assetVersion 4/5）**不算过时**，但**必须标注时点**——这是 v1 反复强调的一条 |

## 4. 诚实边界（本次审计**没**做到的）

1. **无 shell** ⇒ 未亲验任何 commit 哈希（`4cbd072` / `6718864` / `cbfe9d8` / `db71e79` / `78eec28` 等）。这些哈希的**存在性**只能引用「多个文档一致」间接支持，**不能算已亲验**。已在 v1 §4 登记，由 Lead 在阶段 3 用 `git log --oneline -30` / `git show 4cbd072 --stat` 补验。
2. **未跑 `git status --porcelain`** ⇒ 「`pipocket/` 零改动」这一验收项**由 Lead 终检**；我只能声明「未执行任何写操作」（弱于 git 证据）。
3. **`_scratch/` 全量内容未逐文件审**（30,024 个文件，含 node_modules 等第三方树）⇒ 只审了与十文档写作直接相关的 `_scratch/standards-reorg/*`、`archify-facts.md`、`archify-verify.md`、`ph_*.md`、`tb_*.md` 等**文本证据**；第三方代码树（`_scratch/pi-apk/**`、`pi0871-apk/**`）未读。
4. **`.workbuddy/memory/2026-09-20.md` / `2026-09-21.md` 未逐行读** ⇒ 只确认其存在与「与根 `项目记忆.md` 日期重叠」这一结构性事实（v1 A-13）；具体条目级去重留给 CHANGELOG 写作者（scribe-core）。
5. **`pipocket/docs/progress.md` 未通读 2419 行** ⇒ 按 grep 命中的 40 余处行号定点读；未命中的段落可能存在未被发现的矛盾（**残余风险**）。
6. **未做跨语言/编码审计** ⇒ 仅发现 `_scratch/tablet-overview.md` 疑似编码损坏（grep 输出呈乱码），未定案、未登记（不属十文档源材料，仅备注）。

## 5. 复现指引（T6 复核者可直接照做）

```text
1. read _scratch/standards-reorg/VERIFY-STALE.md          # v1（冻结，23 条）
2. read _scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md # 新增 6 条（A-15~A-20）
3. 抽查任意一条的「判定依据」file:line —— 应能 read 到原文
4. 关键锚点（三处必查）：
   - pipocket/app/assets/engine/engine_manifest.json:1   → {"assetVersion": 6, "piVersion": "0.87.1"}
   - pipocket/app/pubspec.yaml:19                        → version: 1.1.10+122
   - pipocket/docs/progress.md:2235                      → ## phase-86（… v1.1.10/122）
5. 矛盾复核（A-01 三处对照）：
   - pipocket/issues/INDEX.md:205      → ⚠️ 未修      （旧）
   - pipocket/docs/acceptance.md:225   → ✅ 已修 PASS  （新，以此为准）
   - pipocket/docs/progress.md:1946 vs :2057/:2077      → 同文件内新旧冲突
6. 需 shell 的残留项（仅 1 条）：_scratch 计数（已由 Lead 实测 30,024 定案）
```
