# 规范整理 SPEC（standards.txt → 十文档体系）

> 生成：2026-10-06 ｜ 作者：Lead ｜ 状态：**冻结**（如需变更先告知 Lead）
> 依据原文：`C:\Users\12648\Desktop\standards.txt`（将归档为 `archive/standards-原文-2026-10-06.txt`）
> 用户拍板（2026-10-06）：① 落点 = **工作区根 `F:\workspace\pi-mobile`**；② 整理力度 = **文档整合 + 归档，不删代码资产**；③ 过时/矛盾记录 = **以最新事实改写 + 保留「已更正」标注**。

---

## 0. 交付物结构（冻结）

```
F:\workspace\pi-mobile\
├── AGENTS.md              ← 必须遵守的规则（Lead）
├── PROJECT.md             ← 项目是什么（scribe-core）
├── TODO.md                ← 下一步做什么（scribe-plan）
├── DECISIONS.md           ← 为什么这么设计（scribe-runbooks）
├── MEMORY.md              ← 长期稳定知识（scribe-core）
├── LESSONS.md             ← 踩坑得到的经验（scribe-runbooks）
├── TROUBLESHOOTING.md     ← 具体问题怎么排查（scribe-runbooks）
├── FAILURES.md            ← AI 以前失败过什么（scribe-runbooks）
├── RESEARCH.md            ← 外部研究资料（scribe-plan）
├── CHANGELOG.md           ← 做过哪些修改（scribe-core）
├── archive/               ← 归档（Lead）
│   ├── README.md          ← 来源 → 去向映射表
│   ├── standards-原文-2026-10-06.txt
│   ├── 项目记忆-2026-09-20_2026-09-29.md
│   ├── pi-安装与功能清单-2026-09-19.md
│   └── 提示词包-v2-2026-09-19.md
├── _scratch/              ← 不变（一次性证据），新增 README.md
├── .workbuddy/            ← 工具目录：只加 banner 指向新 MEMORY.md（不删不改内容主体）
└── pipocket/              ← 代码仓库：**零改动**
```

## 1. 十文档职责（standards.txt 职责表，逐字对齐）

| 文档 | 记录什么 | AI 什么时候读 | 本项目填充口径 |
|---|---|---|---|
| AGENTS.md | 必须遵守的规则 | 每次任务 | 通用 4 节 + standards 的 MUST 6 条 + 本项目硬规则（架构/构建/验证/文档维护） |
| PROJECT.md | 项目是什么 | 每次进入项目 | PiPocket 定位、B1 架构、目录与文档体系、技术栈、两个真机设备 |
| MEMORY.md | 长期稳定知识 | 需要时 | 协作习惯、架构约定、外部事实依据、构建流程、环境事实 |
| DECISIONS.md | 为什么这么设计 | 修改架构时 | ADR：Decision / Rejected / Reason / Consequence |
| LESSONS.md | 踩坑后得到的经验 | 相关任务时 | 问题 / 结果 / 原因 / Lesson / 以后 |
| TROUBLESHOOTING.md | 具体问题怎么排查 | 出故障时 | Symptoms / Diagnosis / Root Cause / Fix / Verification（Runbook） |
| FAILURES.md | AI 以前失败过什么 | Agent 复盘时 | F-001 式：Task / Agent / Attempt / Failure / Cause / Fix / Lesson / Preventive Rule |
| TODO.md | 下一步做什么 | 开始任务时 | 开放 issue、待拍板项、阻塞与验收标准 |
| RESEARCH.md | 外部研究资料 | Research 任务时 | pi 官方文档核实结论、RPC/能力探测、外部方案索引（带来源） |
| CHANGELOG.md | 做过哪些修改 | 版本回顾 | phase 时间线 + commit + 发布版本，按日期倒序或顺序均可（需标注） |

**踩坑生命周期（standards.txt §5）**：Task → 执行 → 遇到问题 → 一次性（解决掉）／可复现（TROUBLESHOOTING → LESSONS → 会不会再发生？→ 是则升级 AGENTS.md）。
每份文档都要有 `## 规范依据（standards.txt）` 小节，引用原文对应段落要点。

## 2. 硬约束（违反即返工）

1. **只写自己 scope 内的文件**；不碰 `pipocket/` 任何文件、不删任何文件、不动 `releases/`、不动 APK/资产。
2. 正文中文；沿用 standards 模板里的英文小节标题（Symptoms/Diagnosis/Root Cause/Fix/Verification 等）。
3. 每条事实性断言必须可追溯：`（来源：<file>:<line> / <issue> / <commit> / <命令输出>）`。
4. 过时记录改写格式（用户拍板 ③）：
   `> 已更正（2026-10-06）：原记录「…」→ 现「…」（依据：…）`
5. 矛盾记录：以**最新且可验证**的一方为准，另一方进「已更正」标注；无法判定的一律标 `[待核实]` 并登记到 `_scratch/standards-reorg/VERIFY-STALE.md`。
6. 单文档 ≤ 500 行；长清单给索引 + 指针（`详见 pipocket/issues/INDEX.md:NN`），不整篇复制。
7. 不写无法验证的断言；不虚构 commit/issue/行号。
8. 文档之间用相对路径互链（如 `[TROUBLESHOOTING.md](TROUBLESHOOTING.md)`）。

## 3. 源材料 → 文档映射

| 源 | 主要去哪 |
|---|---|
| `C:\Users\12648\Desktop\standards.txt` | 十文档的「规范依据」小节 + PROJECT.md 文档职责表 |
| 根 `项目记忆.md`（1526 行，2026-09-20~09-29 分段日志） | CHANGELOG（时间线）+ MEMORY（稳定事实）+ LESSONS/TROUBLESHOOTING/FAILURES/DECISIONS |
| `.workbuddy/memory/MEMORY.md`（134 行长期记忆） | MEMORY.md 主源；「验证陷阱」「构建流程」「供应商排查」→ TROUBLESHOOTING |
| `.workbuddy/memory/2026-09-20.md`、`2026-09-21.md` | CHANGELOG（当日日志） |
| 根 `AGENTS.md`（通用 4 节） | AGENTS.md 保留并升级 |
| `pipocket/README.md`、`pipocket/app/README.md`、`pipocket/docs/PRD.md` | PROJECT.md |
| `pipocket/docs/progress.md`（2419 行）+ `docs/acceptance.md` | CHANGELOG（phase 台账）+ TODO（未闭环） |
| `pipocket/issues/INDEX.md`（216 行）+ ISSUE-0NN 正文 | TODO（开放项）+ FAILURES + DECISIONS |
| `pipocket/docs/rpc-probe.md`、`docs/install.md`、`docs/app-improvement-plan-2026-09-21.md` | RESEARCH.md |
| `pipocket/ondevice-android/AGENTS.md` | AGENTS.md（子目录约定，引用而非复制） |
| `_scratch/**`（1865 个一次性证据） | 只作为证据出处的指针，不搬内容 |

## 4. 已知过时/矛盾（初判，auditor 负责复核 + 扩展）

| # | 位置 | 现记录 | 实际 | 处理 |
|---|---|---|---|---|
| S1 | `.workbuddy/memory/MEMORY.md:8` | 仓库 `F:\workspace\pi mobile glm53flash\pipocket` | `F:\workspace\pi-mobile\pipocket` | 改写 + 已更正标注 |
| S2 | `.workbuddy/memory/MEMORY.md:7,121` | 内嵌 pi **0.85.1** | **0.87.1**（phase-56 升级，assetVersion 6） | 改写 + 依据 commit `4cbd072` |
| S3 | 根 `项目记忆.md:111-112` | 「`.workbuddy\memory\项目记忆.md` 是同内容副本」 | 该文件不存在；实际是 `MEMORY.md` | 改写 |
| S4 | `pipocket/docs/progress.md:9` | 表头长期停 phase-68 / v1.0.6 | 实际 phase-86 / v1.1.10 | 以实际为准并保留该自述 |
| S5 | 根 `项目记忆.md` 多处 | 「待用户 key 回归 / 唯一外部阻塞」 | phase-39/64/76/81/84 已解除 | 改写 + 标注 |
| S6 | `pipocket/issues/INDEX.md:113-114` | ISSUE-024 真 key 回归「状态不明」 | 同文件 :46 记载 phase-84 已 PASS | 内部矛盾，以 phase-84 证据为准 |
| S7 | `pipocket/docs/progress.md:10` | phase-51~55 未登记 | 后续段有补记 | 核对后标注 |

> auditor 在 `VERIFY-STALE.md` 给出**完整清单**（≥15 条），每条含：位置、现记录、实际、判定依据、建议改写文本。writers 按该清单落实到对应文档。

## 5. 分工与写盘边界（写盘互不重叠）

| owner | task | 写盘路径（独占） | 依赖 |
|---|---|---|---|
| auditor | T1 | `_scratch/standards-reorg/VERIFY-STALE.md`、`notes-audit.md` | — |
| scribe-core | T2 | `PROJECT.md`、`MEMORY.md`、`CHANGELOG.md` | T1 |
| scribe-runbooks | T3 | `LESSONS.md`、`TROUBLESHOOTING.md`、`FAILURES.md`、`DECISIONS.md` | T1 |
| scribe-plan | T4 | `TODO.md`、`RESEARCH.md` | T1 |
| lead | T5 | `AGENTS.md`、`archive/**`、`_scratch/README.md`、`.workbuddy/memory/MEMORY.md`（仅 banner + S1/S2 更正） | — |
| auditor | T6 | `_scratch/standards-reorg/VERIFY-FINAL.md` | T2,T3,T4,T5 |

**阶段一（T1 未完成时）**：writers 只做**只读侦察**，把提取笔记写到各自 `_scratch/standards-reorg/notes-<owner>.md`，**不得**写根目录文档。

## 6. 验收标准（Lead 终检 + T6 独立复核）

1. 十份文档存在、非空、UTF-8。
2. 每份含「规范依据（standards.txt）」小节，standards.txt §1~§6 与职责表要点被完整覆盖（T6 逐条对照）。
3. T1 清单中每条过时/矛盾记录都在对应文档被改写或标注，**0 遗漏**。
4. 十文档互链可达；抽查 ≥10 条关键事实在十文档间一致（无相互矛盾）。
5. 旧文档已归档，`archive/README.md` 有来源 → 去向映射（无丢失）。
6. `pipocket/` 零改动（`git -C pipocket status --porcelain` 输出为空）。

---

## 7. ⚠️ 事后更正（2026-10-06，T1 审计发现；**本节为追加，不改上文，故上文行号引用仍有效**）

本 SPEC 冻结后被事实审计（[`VERIFY-STALE.md`](VERIFY-STALE.md)）查出 **2 处自身错误**，执行时以审计结论为准：

| # | 上文位置 | SPEC 原写 | 实测 | 依据 |
|---|---|---|---|---|
| 1 | §4 S4 行（`:87`） | `progress.md:9 表头长期停 phase-68 / v1.0.6` | `:9` 是 progress.md 的**自我更正注释**，**不是表头**；真表头 `:3-6` 写 phase-84 / v1.1.7，最新段 `:2235` 已到 phase-86 / v1.1.10 | `VERIFY-STALE.md` **A-00** |
| 2 | §3 映射表（`:78`） | `_scratch/**`（**1865** 个一次性证据） | 实测 **30,024** 个文件 / 42 个顶层子目录 | `VERIFY-STALE.md` **A-09**（Lead 阶段 0 shell 实测） |

另：§5 担心的「根 `AGENTS.md` 与 `pipocket/ondevice-android/AGENTS.md` 禁删清单冲突」**已证伪**（两层同构互补），见 [`VERIFY-STALE-ADDENDUM.md`](VERIFY-STALE-ADDENDUM.md) **A-19**。

**最终交付结论**见 [`VERIFY-FINAL.md`](VERIFY-FINAL.md)（T6 独立复核：✅ **可交付**，七维 PASS）。
