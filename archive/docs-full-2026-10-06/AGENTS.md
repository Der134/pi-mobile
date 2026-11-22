# AGENTS.md

> **本文件 = 规则层**：记录「以后绝对不能再犯什么」，每次任务必读。
> 分工：经验教训 → [LESSONS.md](LESSONS.md)；故障排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)；
> AI 失败复盘 → [FAILURES.md](FAILURES.md)；架构决策 → [DECISIONS.md](DECISIONS.md)；
> 项目是什么 → [PROJECT.md](PROJECT.md)；长期知识 → [MEMORY.md](MEMORY.md)；下一步 → [TODO.md](TODO.md)；
> 外部研究 → [RESEARCH.md](RESEARCH.md)；做过哪些修改 → [CHANGELOG.md](CHANGELOG.md)。
> 规范来源：用户提供的 `standards.txt`（原件在工作区**外**：`C:\Users\12648\Desktop\standards.txt`）；
> 原文逐字归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
> ⚠️ 工作区根**没有** `standards.txt` 文件——引用规范原文请一律用上面的归档路径。
>
> **一句话**：LESSONS.md 是「我学到了什么」，AGENTS.md 是「以后绝对不能再犯什么」。
> 当某条教训被证明会重复发生时，必须把它从 LESSONS.md 升级成本文件的规则。

---

## 0. Before modifying existing code（MUST — 来自 standards.txt §4）

The agent MUST:

1. Read the relevant source files.
2. Identify existing architecture.
3. Search for existing implementations.
4. Explain the planned change.
5. Avoid unnecessary refactoring.
6. Run tests after modification.

**本项目落地解释**（每条怎么算做到）：

1. **先读**：改 `pipocket/app/lib/**` 前，先读该文件与 `MEMORY.md` 的「架构约定（改代码前必读）」节。
2. **先认架构**：`EngineService`（进程 + JSONL 帧 + RPC 关联）/ `SessionManager` / `SettingsManager` / `WorkspaceManager` 的边界见 [PROJECT.md](PROJECT.md) 组件表。
3. **先搜实现**：新增能力前先 grep 现有实现与 `pipocket/issues/`，避免重复造轮子或与既有机制打架。
4. **先说再改**：多步任务先给计划（`todo_write`），不要沉默地大改。
5. **外科手术式改动**：只碰必须碰的行；不顺手重构、不"美化"相邻代码（AGENTS.md §3）。
6. **改完必验**：`dart analyze` 零问题 + 逻辑测试（`pipocket/tools/run-logic-tests.ps1`）+ 真机证据；没有证据不得写 PASS。

---

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:

- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them — don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code. No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it. Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it — don't delete it.

When your changes create orphans:

- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:

1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

---

## 5. 本项目硬规则（PiPocket）

### 5.1 架构纪律（改代码前必读，细则见 [MEMORY.md](MEMORY.md)）

- **引擎进程只由 `EngineService` 管**：别绕过它自己 `Process.start`；它同时负责 JSONL 帧拆装与 RPC 关联。
- **配置写入必须走 `SettingsManager`**：`settings.json` / `auth.json` / `models.json` / `engine_args.json` 统一入口。
- **工作区链路不可漂移**：`WorkspaceManager`（持久化 + 路径 + 权限桥）→ `EngineService.cwdOverride` → `SessionManager.enterWorkspace()`；**别再把 cwd 写死成 `support.path`**；GUI 按钮与 `/cd` 必须共用同一个 `enter(path)`。
- **两条执行通道刻意分开**：① 常驻 `--mode rpc`（JSONL 帧）② 一次性 CLI（`runCli`/`piVersion`，纯文本、跑完即退）。混用会污染帧解析。
- **本地命令永不出网**：`/` 开头的输入永不发给模型（未命中也不发）；回显存 `_notices`，渲染时与 `_msgs` 拼接，别塞进 `_msgs`。
- **新增供应商只改 `lib/providers.dart`**；凭证录入 UI 在 `provider_card.dart`。

### 5.2 构建与交付纪律（细则见 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)）

- **构建必须前台跑**：后台任务会被 ~2 分钟看门狗静默掐掉（日志停在 tree-shaking 后、无报错）；失败先直接重试一次。
- **用镜像目录构建**：`robocopy` 同步到 `F:\workspace\pipocket-rel-build\app`（排除 `build/.dart_tool/.gradle*/key.properties/local.properties`），`robocopy` 与 `flutter build` 必须分成两条命令。
- **构建前确认镜像根有 keystore**：`F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore`（缺了 `validateSigningRelease` 失败，白跑 6 分钟）。
- **重打 APK 后必须覆盖 `releases/`**：否则交付物落后于代码（历史事故「release APK 落后代码 3 个 phase」，见 [FAILURES.md](FAILURES.md)）。`releases/` 下新命名先查 `.gitignore` 再 `git add -A`。
- **`dart analyze` 零问题**是提交门槛；单测走 `pipocket/tools/run-logic-tests.ps1`。

### 5.3 验证纪律（细则见 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)）

- **截图才是可靠 oracle**：`uiautomator` 对部分 Flutter Text 不给 `content-desc`；但**点按坐标一律从 uiautomator 取，且每次点击前重新 dump**（不要目测截图）。
- **`flutter test` 在本机起不来** → 需要断言的逻辑抽成**无 flutter 依赖**的纯 dart 文件 + 纯 dart 断言脚本。
- **没有证据不得写 PASS**：不可复现/不可达的如实写「未验证 / 不可判定」，并在 [TODO.md](TODO.md) 登记。
- **现象为真 ≠ 归因成立**：判据本身也可能是错的（ISSUE-075/076 教训），下结论前先验证判据。
- **转引的证据必须回源验证**：从笔记/汇总/旧文档里转抄的**行号、commit、数值**一律回原始文件复核——转引行号会随时点漂移（本任务实测：`_scratch/archify-facts.md` 转引的 `engine_service.dart` 行号全部对不上，见 [LESSONS.md](LESSONS.md) L22）。**结论可以转引，证据必须回源。**
- **归档/交付的完整性判据是逐字节哈希，不是「看着一样」**：经工具写入的文件会**静默**改行尾与末尾换行（本任务实测：归档副本 6024 B/LF vs 原件 6358 B/CRLF，正文逐字相同但哈希不符；见 [LESSONS.md](LESSONS.md) L23）。
- **无 shell 时的只读证据**：`pipocket/.git/logs/HEAD`（reflog）可读 commit 历史。

### 5.4 安全与隐私

- **拒绝接收用户 API key**（敏感凭证不进对话/日志/记忆）；用**假 key 本地 RPC 复现**通常就够定位。
- **诊断包必须三层脱敏**（`sk-` token / Bearer / JSON 凭证字段），key 不落日志。

### 5.5 文档维护纪律（standards.txt 职责表 + 踩坑生命周期）

| 文档 | 记录什么 | AI 什么时候读 |
|---|---|---|
| [AGENTS.md](AGENTS.md) | 必须遵守的规则 | 每次任务 |
| [PROJECT.md](PROJECT.md) | 项目是什么 | 每次进入项目 |
| [MEMORY.md](MEMORY.md) | 长期稳定知识 | 需要时 |
| [DECISIONS.md](DECISIONS.md) | 为什么这么设计 | 修改架构时 |
| [LESSONS.md](LESSONS.md) | 踩坑后得到的经验 | 相关任务时 |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | 具体问题怎么排查 | 出故障时 |
| [FAILURES.md](FAILURES.md) | AI 以前失败过什么 | Agent 复盘时 |
| [TODO.md](TODO.md) | 下一步做什么 | 开始任务时 |
| [RESEARCH.md](RESEARCH.md) | 外部研究资料 | Research 任务时 |
| [CHANGELOG.md](CHANGELOG.md) | 做过哪些修改 | 版本回顾 |

**踩坑生命周期（必须走完，别让经验停留在经验层）**：

```
Task → 执行 → 遇到问题
                 ├── 一次性问题 → 解决掉（记 CHANGELOG 即可）
                 └── 可复现问题 → TROUBLESHOOTING.md（怎么解决）
                                  → LESSONS.md（学到什么）
                                  → 会不会再次发生？
                                      ├── NO  → 完毕（登记 TODO 残余）
                                      └── YES → AGENTS.md（变成永久规则）
```

**每次任务收尾必须自问并执行**：

> "Review this task for reusable lessons. Identify failures, root causes, and rules that should be promoted into AGENTS.md."

- 不要把"踩坑"全塞进一个文档：按「这个坑以后应该怎么被利用」分类（怎么解决 → TROUBLESHOOTING；学到什么 → LESSONS；导致长期决策 → DECISIONS；该变成规则 → AGENTS）。
- 写文档时**不虚构** commit/issue/行号；每条事实带 `（来源：…）`。
- **单一权威源**：进度只写 [CHANGELOG.md](CHANGELOG.md)（+ `pipocket/docs/progress.md` 过程明细），不要在多处并行维护同一份进度（历史上双源漂移，见 [LESSONS.md](LESSONS.md)）。

### 5.6 子目录与禁删清单

- 进 `pipocket/ondevice-android/` 前必读 `pipocket/ondevice-android/AGENTS.md`（设备端安卓开发约定）。
- **禁删**：`pipocket/releases/pipocket-release.keystore`（丢失无法覆盖升级）、`F:\workspace\.gradle-home-b`（Gradle 依赖缓存）、Termux 侧 `~/.gradle` / `~/android-sdk` / `~/bin` / `~/.android/debug.keystore`。
- `_scratch/` 是一次性证据区，**只增不删**，纪律见 `_scratch/README.md`。

---

## 规范依据（standards.txt）

本文件的规则层结构来自 `standards.txt`：§4「AGENTS.md：如果这个坑应该变成『以后 AI 必须遵守的规则』」（MUST 6 条 + 「踩坑 → Lessons → 发现会重复发生 → 升级为规则 → AGENTS.md」的闭环）、§5「踩坑生命周期」、以及文末职责表中 `AGENTS.md = 必须遵守的规则 / 每次任务` 一行。
